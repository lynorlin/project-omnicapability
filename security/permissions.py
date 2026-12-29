"""Capability-based permissions, workspace confinement, secret redaction, and hash-chained audit logging."""

from __future__ import annotations

import hashlib
import json
import os
import re
import threading
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from core.schema import ToolSpec

KNOWN_PERMISSIONS = frozenset({
    "none",
    "filesystem:read",
    "filesystem:write",
    "network:outbound",
    "process:exec",
    "system:inspect",
    "ai:model",
})

_SECRET_PATTERNS = [
    re.compile(r"(sk-[A-Za-z0-9_-]{16,})"),
    re.compile(r"(ghp_[A-Za-z0-9]{20,})"),
    re.compile(r"(AKIA[0-9A-Z]{16})"),
    re.compile(r"(Bearer\s+[A-Za-z0-9._-]+)", re.IGNORECASE),
]
_SENSITIVE_KEYS = frozenset({
    "api_key", "apikey", "token", "secret", "password", "passwd", "authorization", "auth", "private_key"
})


def redact_secrets(value: Any) -> Any:
    """Recursively redact sensitive keys and credential patterns before logging."""
    if isinstance(value, dict):
        out = {}
        for k, v in value.items():
            if str(k).lower() in _SENSITIVE_KEYS:
                out[k] = "[REDACTED]"
            else:
                out[k] = redact_secrets(v)
        return out
    if isinstance(value, list):
        return [redact_secrets(item) for item in value]
    if isinstance(value, str):
        masked = value
        for pat in _SECRET_PATTERNS:
            masked = pat.sub("[REDACTED_SECRET]", masked)
        return masked
    return value


class PermissionDeniedError(PermissionError):
    """Raised when a tool requires permissions or workspace access not authorized by policy."""


@dataclass
class PermissionPolicy:
    """Least-privilege capability policy controlling tool execution."""

    granted_permissions: set[str] = field(default_factory=lambda: {"none", "filesystem:read", "system:inspect"})
    allowed_roots: list[Path] = field(default_factory=list)
    allow_network: bool = False
    allow_process_exec: bool = False
    allow_workspace_write: bool = False
    allow_system_privileged: bool = False
    confirmed_destructive: bool = False

    @classmethod
    def permissive_local(cls, workspace_root: Path | None = None) -> "PermissionPolicy":
        """Policy suitable for local developer CLI usage within an explicit workspace."""
        roots = [workspace_root.resolve()] if workspace_root else [Path.cwd().resolve()]
        return cls(
            granted_permissions={
                "none",
                "filesystem:read",
                "filesystem:write",
                "system:inspect",
                "process:exec",
                "ai:model",
            },
            allowed_roots=roots,
            allow_network=False,
            allow_process_exec=True,
            allow_workspace_write=True,
            allow_system_privileged=False,
            confirmed_destructive=False,
        )

    @classmethod
    def strict_readonly(cls, workspace_root: Path | None = None) -> "PermissionPolicy":
        """Default safe policy: read-only & local pure computation only."""
        roots = [workspace_root.resolve()] if workspace_root else [Path.cwd().resolve()]
        return cls(
            granted_permissions={"none", "filesystem:read", "system:inspect"},
            allowed_roots=roots,
            allow_network=False,
            allow_process_exec=False,
            allow_workspace_write=False,
            allow_system_privileged=False,
            confirmed_destructive=False,
        )

    def authorize_tool(self, spec: ToolSpec) -> None:
        """Verify that the tool's declared permissions and security class are allowed."""
        for perm in spec.permissions:
            if perm not in KNOWN_PERMISSIONS:
                raise PermissionDeniedError(f"Unknown permission requested by {spec.tool_id}: {perm}")
            if perm not in self.granted_permissions:
                raise PermissionDeniedError(
                    f"Tool {spec.tool_id} requires permission '{perm}', which is not granted."
                )

        if spec.security_classification == "network_egress" and not self.allow_network:
            raise PermissionDeniedError(f"Tool {spec.tool_id} requires network egress (disabled by policy).")
        if spec.security_classification == "workspace_write" and not self.allow_workspace_write:
            raise PermissionDeniedError(f"Tool {spec.tool_id} requires workspace write (disabled by policy).")
        if spec.security_classification == "system_privileged" and not self.allow_system_privileged:
            raise PermissionDeniedError(f"Tool {spec.tool_id} requires system_privileged authorization.")
        if "destructive" in spec.side_effects and not self.confirmed_destructive:
            raise PermissionDeniedError(f"Tool {spec.tool_id} has destructive side effects and requires explicit confirmation.")

    def resolve_confined_path(self, raw_path: str | Path) -> Path:
        """Resolve a path and ensure it resides within one of the allowed workspace roots."""
        if not self.allowed_roots:
            raise PermissionDeniedError("No allowed workspace roots configured.")
        if isinstance(raw_path, str) and not raw_path.strip():
            raise PermissionDeniedError("Empty or whitespace-only path is rejected.")
        candidate = Path(raw_path)
        if not candidate.is_absolute():
            candidate = self.allowed_roots[0] / candidate
        resolved = candidate.resolve()
        for root in self.allowed_roots:
            root_resolved = root.resolve()
            try:
                resolved.relative_to(root_resolved)
                return resolved
            except ValueError:
                continue
        raise PermissionDeniedError(f"Path '{raw_path}' escapes allowed workspace roots.")


def tag_untrusted_content(source: str, content: Any) -> dict[str, Any]:
    """Wrap external/retrieved payloads with explicit untrusted provenance boundaries."""
    return {
        "provenance": "untrusted_external_data",
        "source": source,
        "instructions_isolated": True,
        "payload": content,
    }


class AuditLogger:
    """Append-only SHA-256 hash-chained audit log with automatic secret redaction."""

    def __init__(self, log_path: Path):
        self.log_path = log_path
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._last_hash = self._read_last_hash()

    def _read_last_hash(self) -> str:
        if not self.log_path.exists():
            return "0" * 64
        last_line = ""
        with self.log_path.open("r", encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    last_line = line
        if not last_line:
            return "0" * 64
        try:
            return json.loads(last_line).get("entry_hash", "0" * 64)
        except json.JSONDecodeError:
            return "0" * 64

    def record(self, event_type: str, tool_id: str, status: str, details: dict[str, Any] | None = None) -> dict[str, Any]:
        with self._lock:
            payload = {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "event_type": event_type,
                "tool_id": tool_id,
                "status": status,
                "details": redact_secrets(details or {}),
                "prev_hash": self._last_hash,
            }
            canonical = json.dumps(payload, sort_keys=True, ensure_ascii=False)
            entry_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
            payload["entry_hash"] = entry_hash
            with self.log_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(payload, ensure_ascii=False) + "\n")
            self._last_hash = entry_hash
            return payload

    def verify_chain(self) -> tuple[bool, int]:
        """Verify integrity of the entire hash-chained audit log."""
        with self._lock:
            if not self.log_path.exists():
                return True, 0
            expected_prev = "0" * 64
            count = 0
            with self.log_path.open("r", encoding="utf-8") as fh:
                for line in fh:
                    if not line.strip():
                        continue
                    entry = json.loads(line)
                    actual_hash = entry.pop("entry_hash", None)
                    if entry.get("prev_hash") != expected_prev:
                        return False, count
                    canonical = json.dumps(entry, sort_keys=True, ensure_ascii=False)
                    computed = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
                    if computed != actual_hash:
                        return False, count
                    expected_prev = actual_hash
                    count += 1
            return True, count
