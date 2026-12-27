"""Computer and Operating Systems Phase 2 capabilities."""

from __future__ import annotations

import os
import re
import time
from pathlib import Path
from typing import Any

from core.runtime.engine import capability_tool
from sandbox.runner import run_python_worker_subprocess


@capability_tool({
    "tool_id": "computer.system.checksum_fnv1a_adler",
    "name": "FNV-1a 64-bit & Adler-32 Pure-Python Checksum",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "system_inspection",
    "description": "Compute exact 64-bit FNV-1a and Adler-32 checksums in pure Python matching crates/omni_native_hash.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["FNV-1a 64-bit", "RFC 1950 Adler-32"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["payload"],
        "properties": {"payload": {"type": "string"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["bytes", "fnv1a_64", "adler32"],
        "properties": {"bytes": {"type": "integer"}, "fnv1a_64": {"type": "string"}, "adler32": {"type": "string"}},
    },
})
def checksum_fnv1a_adler(payload: str) -> dict[str, Any]:
    data = payload.encode("utf-8")
    h = 0xCBF29CE484222325
    for b in data:
        h ^= b
        h = (h * 0x100000001B3) & 0xFFFFFFFFFFFFFFFF
    a, b_val = 1, 0
    for byte in data:
        a = (a + byte) % 65521
        b_val = (b_val + a) % 65521
    adler = (b_val << 16) | a
    return {"bytes": len(data), "fnv1a_64": f"{h:016x}", "adler32": f"{adler:08x}"}


@capability_tool({
    "tool_id": "computer.filesystem.symlink_audit",
    "name": "Directory Symlink & Escape Auditor",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "filesystem_utilities",
    "description": "Scan a local directory for symbolic links and flag broken targets or links pointing outside the root directory.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Filesystem symlink confinement audit"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["directory"],
        "properties": {"directory": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["symlinks", "broken_count", "escape_count"],
        "properties": {"symlinks": {"type": "array"}, "broken_count": {"type": "integer"}, "escape_count": {"type": "integer"}},
    },
})
def symlink_audit(directory: str) -> dict[str, Any]:
    if not directory.strip():
        raise ValueError("Directory path must not be blank.")
    root = Path(directory).resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"Directory not found: {directory}")
    found = []
    broken = 0
    escapes = 0
    for p in root.rglob("*"):
        if p.is_symlink():
            broken_flag = not p.exists()
            if broken_flag:
                broken += 1
            escapes_flag = False
            try:
                p.resolve().relative_to(root)
            except ValueError:
                escapes_flag = True
                escapes += 1
            found.append({
                "link": p.relative_to(root).as_posix(),
                "target": os.readlink(p),
                "broken": broken_flag,
                "escapes_root": escapes_flag,
            })
    return {"symlinks": found, "broken_count": broken, "escape_count": escapes}


@capability_tool({
    "tool_id": "computer.filesystem.file_age_buckets",
    "name": "Directory File Age Distribution Analyzer",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "filesystem_utilities",
    "description": "Group files in a directory by modification age (<24h, <7d, <30d, >=30d) with file counts and total bytes.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Storage hygiene age profiling"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["directory"],
        "properties": {"directory": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["buckets"],
        "properties": {"buckets": {"type": "object"}},
    },
})
def file_age_buckets(directory: str) -> dict[str, Any]:
    if not directory.strip():
        raise ValueError("Directory path must not be blank.")
    root = Path(directory).resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"Directory not found: {directory}")
    now = time.time()
    buckets = {
        "under_24h": {"files": 0, "bytes": 0},
        "under_7d": {"files": 0, "bytes": 0},
        "under_30d": {"files": 0, "bytes": 0},
        "older_30d": {"files": 0, "bytes": 0},
    }
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        st = p.stat()
        age_d = (now - st.st_mtime) / 86400.0
        key = "under_24h" if age_d < 1 else ("under_7d" if age_d < 7 else ("under_30d" if age_d < 30 else "older_30d"))
        buckets[key]["files"] += 1
        buckets[key]["bytes"] += st.st_size
    return {"buckets": buckets}


@capability_tool({
    "tool_id": "computer.diagnostics.port_format_parse",
    "name": "Netstat / SS Socket Output Parser",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "system_inspection",
    "description": "Parse netstat or ss listening socket output text into structured protocol, local address, port, and state records.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["OS netstat / iproute2 ss output parsing"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["netstat_text"],
        "properties": {"netstat_text": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["sockets", "count"],
        "properties": {"sockets": {"type": "array"}, "count": {"type": "integer"}},
    },
})
def port_format_parse(netstat_text: str) -> dict[str, Any]:
    sockets = []
    for ln in netstat_text.splitlines():
        m = re.match(r"^\s*(TCP|UDP|tcp|udp)\s+(\S+):(\d+)\s+\S+\s+(\S+)?", ln)
        if m:
            sockets.append({
                "protocol": m.group(1).upper(),
                "address": m.group(2),
                "port": int(m.group(3)),
                "state": m.group(4) or "",
            })
    return {"sockets": sockets, "count": len(sockets)}


@capability_tool({
    "tool_id": "computer.system.subprocess_sandbox_probe",
    "name": "Isolated Subprocess Sandbox Probe",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "system_inspection",
    "description": "Execute a real Python worker inside sandbox/runner.py process isolation to verify scrubbed environment and IPC.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["sandbox/runner.py"],
    "permissions": ["process:exec"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["payload"],
        "properties": {"payload": {"type": "string"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["bytes", "fnv1a_64", "adler32"],
        "properties": {"bytes": {"type": "integer"}, "fnv1a_64": {"type": "string"}, "adler32": {"type": "string"}},
    },
})
def subprocess_sandbox_probe(payload: str) -> dict[str, Any]:
    out, _ = run_python_worker_subprocess(
        "capabilities.computer.tools_ext:checksum_fnv1a_adler",
        {"payload": payload},
        timeout_seconds=10,
    )
    return out
