"""Sandboxed computation runners for Python callables and native CLI binaries."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

SAFE_ENV_KEYS = (
    "PATH",
    "SYSTEMROOT",
    "WINDIR",
    "COMSPEC",
    "TEMP",
    "TMP",
    "HOME",
    "USERPROFILE",
    "APPDATA",
    "LOCALAPPDATA",
    "LANG",
    "LC_ALL",
)


class SandboxTimeoutError(TimeoutError):
    """Raised when a tool exceeds its configured execution timeout."""


@dataclass
class SandboxSubprocessResult:
    returncode: int
    stdout: str
    stderr: str
    duration_ms: float
    truncated: bool = False


_SECRET_ENV_SUBSTRINGS = ("API_KEY", "SECRET", "TOKEN", "PASSWORD", "PASSWD", "PRIVATE_KEY", "AUTHORIZATION")


def build_scrubbed_env(extra_env: dict[str, str] | None = None) -> dict[str, str]:
    """Construct a minimal environment dictionary excluding host API keys and tokens."""
    env = {k: os.environ[k] for k in SAFE_ENV_KEYS if k in os.environ}
    if extra_env:
        for k, v in extra_env.items():
            key_str = str(k)
            upper = key_str.upper()
            if any(marker in upper for marker in _SECRET_ENV_SUBSTRINGS):
                raise PermissionError(f"Refusing to inject credential-like environment key '{key_str}' into sandbox.")
            env[key_str] = str(v)
    return env


def _truncate_utf8(text: str, max_bytes: int) -> tuple[str, bool]:
    raw = text.encode("utf-8", errors="replace")
    if len(raw) <= max_bytes:
        return text, False
    return raw[:max_bytes].decode("utf-8", errors="ignore"), True


def run_sandboxed_subprocess(
    command: list[str],
    cwd: Path | None = None,
    timeout_seconds: int = 30,
    stdin_data: str | None = None,
    max_output_bytes: int = 1_048_576,
    extra_env: dict[str, str] | None = None,
) -> SandboxSubprocessResult:
    """Execute a native binary or CLI tool with scrubbed environment, timeout, and output caps."""
    if not command or not str(command[0]).strip():
        raise ValueError("Subprocess command must be a non-empty list.")
    if timeout_seconds <= 0:
        raise ValueError(f"timeout_seconds must be positive, got {timeout_seconds}")
    start = time.perf_counter()
    env = build_scrubbed_env(extra_env)
    work_dir = str(cwd) if cwd else None
    try:
        proc = subprocess.run(
            command,
            cwd=work_dir,
            env=env,
            input=stdin_data,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            shell=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise SandboxTimeoutError(f"Subprocess {command[0]!r} timed out after {timeout_seconds}s") from exc

    duration_ms = (time.perf_counter() - start) * 1000.0
    stdout, trunc_out = _truncate_utf8(proc.stdout or "", max_output_bytes)
    stderr, trunc_err = _truncate_utf8(proc.stderr or "", max_output_bytes)
    truncated = trunc_out or trunc_err

    return SandboxSubprocessResult(
        returncode=proc.returncode,
        stdout=stdout,
        stderr=stderr,
        duration_ms=round(duration_ms, 3),
        truncated=truncated,
    )


def run_callable_with_timeout(
    fn: Callable[..., Any],
    kwargs: dict[str, Any],
    timeout_seconds: int = 30,
) -> tuple[Any, float]:
    """Execute a Python tool callable with explicit non-blocking timeout enforcement and timing."""
    start = time.perf_counter()
    if timeout_seconds <= 0:
        raise SandboxTimeoutError(f"Tool callable timed out after {timeout_seconds}s")
    done = threading.Event()
    box: list[Any] = []
    err: list[BaseException] = []

    def _target() -> None:
        try:
            box.append(fn(**kwargs))
        except BaseException as exc:
            err.append(exc)
        finally:
            done.set()

    worker = threading.Thread(target=_target, daemon=True)
    worker.start()
    if not done.wait(timeout=timeout_seconds):
        raise SandboxTimeoutError(f"Tool callable timed out after {timeout_seconds}s")
    if err:
        raise err[0]
    duration_ms = round((time.perf_counter() - start) * 1000.0, 3)
    return box[0], duration_ms


def run_python_worker_subprocess(
    implementation_path: str,
    kwargs: dict[str, Any],
    timeout_seconds: int = 30,
    cwd: Path | None = None,
) -> tuple[dict[str, Any], float]:
    """Execute a 'module:callable' tool inside an isolated child Python process with scrubbed env and OS timeout kill."""
    if not re.match(r"^[A-Za-z_][A-Za-z0-9_.]*:[A-Za-z_][A-Za-z0-9_]*$", implementation_path):
        raise ValueError(f"Invalid implementation_path: {implementation_path!r}")
    mod_name, attr_name = implementation_path.split(":", 1)
    runner_code = (
        "import importlib, json, sys\n"
        "payload = json.loads(sys.stdin.read() or '{}')\n"
        "mod = importlib.import_module(payload['module'])\n"
        "fn = getattr(mod, payload['attr'])\n"
        "res = fn(**payload['kwargs'])\n"
        "sys.stdout.write(json.dumps(res, ensure_ascii=False))\n"
    )
    stdin_json = json.dumps({"module": mod_name, "attr": attr_name, "kwargs": kwargs}, ensure_ascii=False)
    py_path = os.pathsep.join(p for p in sys.path if p)
    res = run_sandboxed_subprocess(
        [sys.executable, "-c", runner_code],
        cwd=cwd,
        timeout_seconds=timeout_seconds,
        stdin_data=stdin_json,
        extra_env={"PYTHONPATH": py_path},
    )
    if res.returncode != 0:
        raise RuntimeError(f"Worker subprocess failed (rc={res.returncode}): {res.stderr.strip()}")
    if res.truncated:
        raise RuntimeError("Worker subprocess output exceeded max_output_bytes limit.")
    parsed = json.loads(res.stdout)
    if not isinstance(parsed, dict):
        raise TypeError("Worker subprocess output must be a JSON object.")
    return parsed, res.duration_ms
