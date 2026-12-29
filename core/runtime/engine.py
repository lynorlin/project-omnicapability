"""Universal Tool Runtime: validation, permission enforcement, sandboxing, caching, retries, and audit."""

from __future__ import annotations

import hashlib
import importlib
import json
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from core.schema import SchemaValidationError, ToolSpec, assert_valid_schema
from observability.telemetry import TelemetryStore
from registry.store import CapabilityRegistry
from sandbox.runner import run_callable_with_timeout, run_python_worker_subprocess
from security.permissions import AuditLogger, PermissionDeniedError, PermissionPolicy


@dataclass
class ExecutionResult:
    tool_id: str
    status: str  # "success" | "error" | "denied"
    output: dict[str, Any] | None = None
    error: str | None = None
    duration_ms: float = 0.0
    cache_hit: bool = False
    cost_classification: str = "local_free"
    trace_id: str = ""
    attempts: int = 1


class ToolHandlerRegistry:
    """In-process registry mapping tool_id -> Python callable implementation."""

    def __init__(self) -> None:
        self._handlers: dict[str, Callable[..., dict[str, Any]]] = {}
        self._specs: dict[str, ToolSpec] = {}
        self._lock = threading.Lock()

    def register(self, spec: ToolSpec, fn: Callable[..., dict[str, Any]]) -> Callable[..., dict[str, Any]]:
        with self._lock:
            prev = self._specs.get(spec.tool_id)
            if prev is not None and prev.implementation_path != spec.implementation_path:
                raise ValueError(
                    f"Duplicate tool_id '{spec.tool_id}' defined in both '{prev.implementation_path}' and '{spec.implementation_path}'."
                )
            self._specs[spec.tool_id] = spec
            self._handlers[spec.tool_id] = fn
            return fn

    def get_handler(self, tool_id: str) -> Callable[..., dict[str, Any]] | None:
        with self._lock:
            return self._handlers.get(tool_id)

    def all_specs(self) -> list[ToolSpec]:
        with self._lock:
            return list(self._specs.values())


GLOBAL_TOOL_HANDLERS = ToolHandlerRegistry()


_RAW_WHITESPACE_EXEMPT_TOOLS = frozenset({
    "computer.system.checksum_fnv1a_adler",
    "cybersecurity.crypto.hmac_sign_verify",
    "cybersecurity.web.sri_hash_generate",
    "automation.triggers.webhook_hmac_verify",
    "documents.archives_hashing.crc32_adler32_file_hash",
})

_FS_SINGLE_PATH_KEYS = frozenset({
    "root_path", "directory", "source_dir", "backup_dir", "file_path", "output_path",
    "image_path", "input_path", "baseline_path", "candidate_path", "font_path",
    "archive_path", "base_dir", "pptx_path", "xlsx_path", "baseline_dir",
    "current_dir", "cache_dir", "wav_path", "input_wav", "output_wav",
    "image_a", "image_b",
})
_FS_LIST_PATH_KEYS = frozenset({"source_paths", "image_paths"})


def _confine_filesystem_args(spec: ToolSpec, args: dict[str, Any], policy: PermissionPolicy) -> dict[str, Any]:
    """Resolve and confine filesystem path arguments within active_policy.allowed_roots."""
    perms = set(spec.permissions or ())
    if "filesystem:read" not in perms and "filesystem:write" not in perms:
        return args
    req = set((spec.input_schema or {}).get("required") or [])
    confined = dict(args)
    for key, val in args.items():
        is_single = key in _FS_SINGLE_PATH_KEYS or key.endswith(("_path", "_dir", "_wav"))
        is_list = key in _FS_LIST_PATH_KEYS or key.endswith("_paths")
        if is_single and isinstance(val, str):
            if val == "" and key not in req:
                continue
            confined[key] = str(policy.resolve_confined_path(val))
        elif is_list and isinstance(val, list):
            confined[key] = [
                str(policy.resolve_confined_path(item)) if isinstance(item, str) else item
                for item in val
            ]
    return confined


def _harden_input_schema(tool_id: str, schema: dict[str, Any]) -> dict[str, Any]:
    """Ensure required string inputs (except raw byte/digest tools) reject blank/whitespace strings."""
    if not isinstance(schema, dict):
        return schema
    props = schema.get("properties")
    req = set(schema.get("required") or [])
    if not isinstance(props, dict) or not req:
        return schema
    out = dict(schema)
    new_props: dict[str, Any] = {}
    exempt = tool_id in _RAW_WHITESPACE_EXEMPT_TOOLS
    for key, pdef in props.items():
        if (
            not exempt
            and key in req
            and isinstance(pdef, dict)
            and pdef.get("type") == "string"
            and "enum" not in pdef
            and not pdef.get("allow_whitespace_only", False)
        ):
            updated = dict(pdef)
            if updated.get("minLength", 0) < 1:
                updated["minLength"] = 1
            if "pattern" not in updated:
                updated["pattern"] = r"\S"
            new_props[key] = updated
        else:
            new_props[key] = pdef
    out["properties"] = new_props
    return out


def capability_tool(spec_data: dict[str, Any]) -> Callable[[Callable[..., dict[str, Any]]], Callable[..., dict[str, Any]]]:
    """Decorator to bind a ToolSpec directly to its executable Python implementation."""

    def decorator(fn: Callable[..., dict[str, Any]]) -> Callable[..., dict[str, Any]]:
        spec_payload = dict(spec_data)
        if not spec_payload.get("implementation_path"):
            spec_payload["implementation_path"] = f"{fn.__module__}:{fn.__name__}"
        if "input_schema" in spec_payload:
            spec_payload["input_schema"] = _harden_input_schema(
                str(spec_payload.get("tool_id", "")),
                spec_payload["input_schema"],
            )
        spec = ToolSpec(**spec_payload)
        GLOBAL_TOOL_HANDLERS.register(spec, fn)
        return fn

    return decorator


def load_handler_from_path(implementation_path: str) -> Callable[..., dict[str, Any]]:
    """Dynamically import a callable from 'module.sub:func_name'."""
    if ":" not in implementation_path:
        raise ValueError(f"Invalid implementation_path (expected module:callable): {implementation_path!r}")
    mod_name, attr_name = implementation_path.split(":", 1)
    mod = importlib.import_module(mod_name)
    fn = getattr(mod, attr_name)
    if not callable(fn):
        raise TypeError(f"Target {implementation_path!r} is not callable.")
    return fn


class ToolRuntime:
    """Standardized execution runtime handling validation, permissions, caching, retries, and auditing."""

    def __init__(
        self,
        registry: CapabilityRegistry,
        *,
        policy: PermissionPolicy | None = None,
        telemetry: TelemetryStore | None = None,
        audit_logger: AuditLogger | None = None,
        handler_registry: ToolHandlerRegistry | None = None,
    ):
        self.registry = registry
        self.policy = policy or PermissionPolicy.permissive_local(Path.cwd())
        self.telemetry = telemetry
        self.audit_logger = audit_logger
        self.handlers = handler_registry or GLOBAL_TOOL_HANDLERS
        self._cache: dict[str, tuple[float, dict[str, Any]]] = {}
        self._cache_lock = threading.Lock()
        self._max_cache_entries = 2048

    def _cache_key(self, tool_id: str, args: dict[str, Any], idempotency_key: str | None) -> str:
        canonical = json.dumps({"tool_id": tool_id, "args": args, "idem": idempotency_key}, sort_keys=True)
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    def execute(
        self,
        tool_id: str,
        arguments: dict[str, Any] | None = None,
        *,
        policy_override: PermissionPolicy | None = None,
        idempotency_key: str | None = None,
        force_subprocess: bool = False,
    ) -> ExecutionResult:
        args = dict(arguments or {})
        active_policy = policy_override or self.policy
        spec = self.registry.get(tool_id)
        if spec is None:
            return ExecutionResult(tool_id=tool_id, status="error", error=f"Tool not found in registry: {tool_id}")

        # 1. Permission check (independent of model)
        try:
            active_policy.authorize_tool(spec)
        except PermissionDeniedError as exc:
            if self.audit_logger:
                self.audit_logger.record("tool_execute", tool_id, "denied", {"reason": str(exc)})
            if self.telemetry:
                self.telemetry.record_execution(tool_id, 0.0, "denied", error_message=str(exc))
            return ExecutionResult(
                tool_id=tool_id,
                status="denied",
                error=str(exc),
                cost_classification=spec.cost_classification,
            )

        # 2. Input schema validation
        try:
            assert_valid_schema(args, spec.input_schema, label="input")
        except SchemaValidationError as exc:
            if self.audit_logger:
                self.audit_logger.record("tool_execute", tool_id, "validation_error", {"errors": exc.errors})
            return ExecutionResult(
                tool_id=tool_id,
                status="error",
                error=f"Input validation failed: {exc}",
                cost_classification=spec.cost_classification,
            )

        # 2b. Workspace path confinement for all filesystem:read / filesystem:write tools
        try:
            args = _confine_filesystem_args(spec, args, active_policy)
        except PermissionDeniedError as exc:
            if self.audit_logger:
                self.audit_logger.record("tool_execute", tool_id, "denied", {"reason": str(exc)})
            if self.telemetry:
                self.telemetry.record_execution(tool_id, 0.0, "denied", error_message=str(exc))
            return ExecutionResult(
                tool_id=tool_id,
                status="denied",
                error=str(exc),
                cost_classification=spec.cost_classification,
            )

        # 3. Cache / idempotency check
        cacheable = bool(spec.cache_policy.get("cacheable", False))
        ttl = float(spec.cache_policy.get("ttl_seconds", 0))
        c_key = self._cache_key(tool_id, args, idempotency_key)
        if cacheable or idempotency_key:
            with self._cache_lock:
                cached = self._cache.get(c_key)
            if cached is not None:
                cached_at, cached_output = cached
                if idempotency_key or (ttl > 0 and (time.time() - cached_at) <= ttl):
                    trace_id = (
                        self.telemetry.record_execution(tool_id, 0.0, "success", cache_hit=True)
                        if self.telemetry
                        else ""
                    )
                    return ExecutionResult(
                        tool_id=tool_id,
                        status="success",
                        output=cached_output,
                        duration_ms=0.0,
                        cache_hit=True,
                        cost_classification=spec.cost_classification,
                        trace_id=trace_id,
                    )

        # 4. Resolve callable
        fn = self.handlers.get_handler(tool_id)
        if fn is None:
            try:
                fn = load_handler_from_path(spec.implementation_path)
                self.handlers.register(spec, fn)
            except Exception as exc:
                return ExecutionResult(
                    tool_id=tool_id,
                    status="error",
                    error=f"Failed to load implementation '{spec.implementation_path}': {exc}",
                    cost_classification=spec.cost_classification,
                )

        # 5. Execute with timeout & retries
        max_retries = int(spec.retry_policy.get("max_retries", 0))
        backoff = float(spec.retry_policy.get("backoff_seconds", 0.2))
        call_args = dict(args)
        if spec.capability_type == "connector":
            call_args["_spec"] = spec
        last_err: str | None = None
        attempts = 0
        for attempt in range(max_retries + 1):
            attempts = attempt + 1
            try:
                use_subprocess = (force_subprocess or spec.execution_mode == "subprocess") and spec.capability_type == "native"
                if use_subprocess:
                    work_dir = active_policy.allowed_roots[0] if active_policy.allowed_roots else None
                    output, duration_ms = run_python_worker_subprocess(
                        spec.implementation_path,
                        call_args,
                        timeout_seconds=spec.timeout_seconds,
                        cwd=work_dir,
                    )
                else:
                    output, duration_ms = run_callable_with_timeout(fn, call_args, timeout_seconds=spec.timeout_seconds)
                if not isinstance(output, dict):
                    raise TypeError(f"Tool '{tool_id}' returned {type(output).__name__}, expected dict.")
                assert_valid_schema(output, spec.output_schema, label="output")
                if cacheable or idempotency_key:
                    with self._cache_lock:
                        if len(self._cache) >= self._max_cache_entries and c_key not in self._cache:
                            oldest = next(iter(self._cache))
                            self._cache.pop(oldest, None)
                        self._cache[c_key] = (time.time(), output)
                trace_id = (
                    self.telemetry.record_execution(tool_id, duration_ms, "success", metadata={"attempts": attempts})
                    if self.telemetry
                    else ""
                )
                if self.audit_logger:
                    self.audit_logger.record(
                        "tool_execute",
                        tool_id,
                        "success",
                        {"duration_ms": duration_ms, "args": args, "attempts": attempts},
                    )
                return ExecutionResult(
                    tool_id=tool_id,
                    status="success",
                    output=output,
                    duration_ms=duration_ms,
                    cost_classification=spec.cost_classification,
                    trace_id=trace_id,
                    attempts=attempts,
                )
            except Exception as exc:
                last_err = f"{type(exc).__name__}: {exc}"
                if attempt < max_retries:
                    time.sleep(backoff * (2 ** attempt))

        trace_id = (
            self.telemetry.record_execution(tool_id, 0.0, "error", error_message=last_err or "")
            if self.telemetry
            else ""
        )
        if self.audit_logger:
            self.audit_logger.record("tool_execute", tool_id, "error", {"error": last_err, "args": args})
        return ExecutionResult(
            tool_id=tool_id,
            status="error",
            error=last_err,
            cost_classification=spec.cost_classification,
            trace_id=trace_id,
            attempts=attempts,
        )
