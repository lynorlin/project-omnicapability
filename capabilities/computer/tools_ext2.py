"""Phase 3 extended verified capabilities for the Computer & Operating Systems department."""

from __future__ import annotations

import hashlib
import importlib.metadata
import locale
import os
import re
import socket
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "computer.files.find_duplicate_hashes",
    "name": "Content-Hashed Exact Duplicate File Finder",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "files_storage",
    "description": "Scan a workspace directory using file-size prefiltering + streaming SHA-256 to locate byte-identical duplicate files cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Size-Bucketed Streaming SHA-256 Deduplication"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["root_path"],
        "properties": {"root_path": {"type": "string", "minLength": 1}, "max_files": {"type": "integer", "minimum": 1, "maximum": 5000}},
    },
    "output_schema": {
        "type": "object",
        "required": ["scanned_files", "duplicate_groups", "reclaimable_bytes"],
        "properties": {"scanned_files": {"type": "integer"}, "duplicate_groups": {"type": "array"}, "reclaimable_bytes": {"type": "integer"}},
    },
})
def find_duplicate_hashes(root_path: str, max_files: int = 1000) -> dict[str, Any]:
    """Identify exact duplicate files safely without modifying disk."""
    root = Path(root_path)
    if not root.exists():
        raise FileNotFoundError(f"Directory not found: {root_path}")
    by_size: dict[int, list[Path]] = defaultdict(list)
    scanned = 0
    for p in root.rglob("*"):
        if p.is_file():
            scanned += 1
            by_size[p.stat().st_size].append(p)
            if scanned >= max_files:
                break

    groups: list[dict[str, Any]] = []
    reclaimable = 0
    for size, paths in by_size.items():
        if len(paths) < 2:
            continue
        by_hash: dict[str, list[str]] = defaultdict(list)
        for p in paths:
            h = hashlib.sha256()
            with p.open("rb") as fh:
                for chunk in iter(lambda: fh.read(65536), b""):
                    h.update(chunk)
            by_hash[h.hexdigest()].append(str(p))
        for digest, dup_paths in by_hash.items():
            if len(dup_paths) > 1:
                reclaimable += size * (len(dup_paths) - 1)
                groups.append({"sha256": digest, "size_bytes": size, "paths": sorted(dup_paths)})
    return {"scanned_files": scanned, "duplicate_groups": groups, "reclaimable_bytes": reclaimable}


@capability_tool({
    "tool_id": "computer.pkg.python_inventory",
    "name": "Python Environment Package Inventory & Presence Audit",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "sys_diagnostics",
    "description": "List installed Python packages with versions and audit required package presence in the active interpreter.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["PEP 376 / importlib.metadata Inspection"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "properties": {"check_packages": {"type": "array", "items": {"type": "string"}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["installed_count", "checked", "missing"],
        "properties": {"installed_count": {"type": "integer"}, "checked": {"type": "object"}, "missing": {"type": "array", "items": {"type": "string"}}},
    },
})
def python_inventory(check_packages: list[str] | None = None) -> dict[str, Any]:
    """Inspect active Python interpreter package versions cleanly."""
    dists = {d.metadata["Name"].lower(): d.version for d in importlib.metadata.distributions() if d.metadata.get("Name")}
    checked: dict[str, str | None] = {}
    missing: list[str] = []
    for pkg in check_packages or ["PyYAML", "pydantic", "click", "fastapi"]:
        ver = dists.get(pkg.lower())
        checked[pkg] = ver
        if ver is None:
            missing.append(pkg)
    return {"installed_count": len(dists), "checked": checked, "missing": missing}


@capability_tool({
    "tool_id": "computer.env.secret_leak_scan",
    "name": "Environment Variable Secret Exposure Auditor",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "sys_diagnostics",
    "description": "Scan a candidate environment key-value map for sensitive credential names without echoing secret values.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Zero-Secret Exposure Environment Hygiene"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["env_map"],
        "properties": {"env_map": {"type": "object", "minProperties": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["flagged_keys", "safe_keys", "exposure_count"],
        "properties": {
            "flagged_keys": {"type": "array", "items": {"type": "string"}},
            "safe_keys": {"type": "array", "items": {"type": "string"}},
            "exposure_count": {"type": "integer"},
        },
    },
})
def secret_leak_scan(env_map: dict[str, str]) -> dict[str, Any]:
    """Detect sensitive credential env var names without revealing secret values."""
    pat = re.compile(r"(KEY|TOKEN|SECRET|PASS|AUTH|CREDENTIAL|PRIVATE)", re.IGNORECASE)
    flagged = sorted(k for k in env_map.keys() if pat.search(k))
    safe = sorted(k for k in env_map.keys() if k not in flagged)
    return {"flagged_keys": flagged, "safe_keys": safe, "exposure_count": len(flagged)}


@capability_tool({
    "tool_id": "computer.net.tcp_port_probe",
    "name": "Localhost & Authorized TCP Socket Readiness Probe",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "sys_diagnostics",
    "description": "Probe whether a TCP service port is open on loopback/target host cleanly with sub-second timeout.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["POSIX TCP Socket Connect Readiness"],
    "permissions": ["network:outbound"],
    "cost_classification": "local_free",
    "security_classification": "network_egress",
    "input_schema": {
        "type": "object",
        "required": ["host", "port"],
        "properties": {
            "host": {"type": "string", "minLength": 1},
            "port": {"type": "integer", "minimum": 1, "maximum": 65535},
            "timeout_seconds": {"type": "number", "minimum": 0.05, "maximum": 5.0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["host", "port", "reachable", "latency_ms"],
        "properties": {"host": {"type": "string"}, "port": {"type": "integer"}, "reachable": {"type": "boolean"}, "latency_ms": {"type": "number"}},
    },
})
def tcp_port_probe(host: str, port: int, timeout_seconds: float = 0.5) -> dict[str, Any]:
    """Check TCP port reachability cleanly."""
    t0 = time.perf_counter()
    reachable = False
    try:
        with socket.create_connection((host, port), timeout=timeout_seconds):
            reachable = True
    except OSError:
        reachable = False
    return {"host": host, "port": port, "reachable": reachable, "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2)}


@capability_tool({
    "tool_id": "computer.net.dns_resolve_check",
    "name": "Local DNS Resolution & Latency Inspector",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "sys_diagnostics",
    "description": "Resolve a hostname to IPv4/IPv6 addresses via OS resolver and measure lookup duration.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["getaddrinfo POSIX Resolver"],
    "permissions": ["network:outbound"],
    "cost_classification": "local_free",
    "security_classification": "network_egress",
    "input_schema": {
        "type": "object",
        "required": ["hostname"],
        "properties": {"hostname": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["hostname", "addresses", "latency_ms"],
        "properties": {"hostname": {"type": "string"}, "addresses": {"type": "array", "items": {"type": "string"}}, "latency_ms": {"type": "number"}},
    },
})
def dns_resolve_check(hostname: str) -> dict[str, Any]:
    """Resolve hostname via OS DNS resolver cleanly."""
    t0 = time.perf_counter()
    infos = socket.getaddrinfo(hostname, None)
    addrs = sorted({info[4][0] for info in infos})
    return {"hostname": hostname, "addresses": addrs, "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2)}


@capability_tool({
    "tool_id": "computer.disk.temp_bloat_preview",
    "name": "Non-Destructive Cache & Build Artifact Cleanup Preview",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "files_storage",
    "description": "Estimate disk space occupied by __pycache__, .pyc, .tmp, and .log artifacts in a workspace without deleting files.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Safe Read-Only Storage Bloat Audit"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["root_path"],
        "properties": {"root_path": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["candidate_files", "reclaimable_bytes", "by_category"],
        "properties": {"candidate_files": {"type": "integer"}, "reclaimable_bytes": {"type": "integer"}, "by_category": {"type": "object"}},
    },
})
def temp_bloat_preview(root_path: str) -> dict[str, Any]:
    """Measure reclaimable cache/temp file space read-only."""
    root = Path(root_path)
    if not root.exists():
        raise FileNotFoundError(f"Directory not found: {root_path}")
    by_cat: dict[str, int] = {"pycache": 0, "tmp_bak": 0, "logs": 0}
    count = 0
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        sz = p.stat().st_size
        if "__pycache__" in p.parts or p.suffix in (".pyc", ".pyo"):
            by_cat["pycache"] += sz
            count += 1
        elif p.suffix in (".tmp", ".bak"):
            by_cat["tmp_bak"] += sz
            count += 1
        elif p.suffix == ".log":
            by_cat["logs"] += sz
            count += 1
    return {"candidate_files": count, "reclaimable_bytes": sum(by_cat.values()), "by_category": by_cat}


@capability_tool({
    "tool_id": "computer.process.runtime_snapshot",
    "name": "Current Interpreter Process & Thread Inspector",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "sys_diagnostics",
    "description": "Report live Python process PID, executable path, active thread count, and recursion/GC diagnostics.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Python sys/os/threading Runtime Introspection"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {"type": "object", "properties": {}},
    "output_schema": {
        "type": "object",
        "required": ["pid", "python_version", "active_threads", "cpu_count"],
        "properties": {"pid": {"type": "integer"}, "python_version": {"type": "string"}, "active_threads": {"type": "integer"}, "cpu_count": {"type": "integer"}},
    },
})
def runtime_snapshot() -> dict[str, Any]:
    """Inspect active runtime process characteristics."""
    import threading

    return {
        "pid": os.getpid(),
        "python_version": sys.version.split()[0],
        "active_threads": threading.active_count(),
        "cpu_count": os.cpu_count() or 1,
        "platform": sys.platform,
    }


@capability_tool({
    "tool_id": "computer.fs.extension_histogram",
    "name": "Directory File Extension & Byte Distribution Analyzer",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "files_storage",
    "description": "Aggregate workspace file counts and cumulative byte sizes grouped by lowercase extension cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Filesystem Telemetry Aggregation"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["root_path"],
        "properties": {"root_path": {"type": "string", "minLength": 1}, "top_n": {"type": "integer", "minimum": 1, "maximum": 50}},
    },
    "output_schema": {
        "type": "object",
        "required": ["total_files", "total_bytes", "top_extensions"],
        "properties": {"total_files": {"type": "integer"}, "total_bytes": {"type": "integer"}, "top_extensions": {"type": "array"}},
    },
})
def extension_histogram(root_path: str, top_n: int = 12) -> dict[str, Any]:
    """Summarize file counts and bytes grouped by extension."""
    root = Path(root_path)
    if not root.exists():
        raise FileNotFoundError(f"Directory not found: {root_path}")
    counts: Counter[str] = Counter()
    sizes: Counter[str] = Counter()
    total_files = 0
    total_bytes = 0
    for p in root.rglob("*"):
        if p.is_file() and ".git" not in p.parts and ".omni" not in p.parts:
            ext = p.suffix.lower() or "<no_ext>"
            sz = p.stat().st_size
            counts[ext] += 1
            sizes[ext] += sz
            total_files += 1
            total_bytes += sz
    top = [{"extension": ext, "files": cnt, "bytes": sizes[ext]} for ext, cnt in counts.most_common(top_n)]
    return {"total_files": total_files, "total_bytes": total_bytes, "top_extensions": top}


@capability_tool({
    "tool_id": "computer.sys.locale_encoding_check",
    "name": "OS Locale, Encoding & Path Separator Diagnostics",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "sys_diagnostics",
    "description": "Report filesystem encoding, preferred locale encoding, stdout encoding, and OS path separators for portability checks.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["PEP 538 / Cross-Platform Encoding Diagnostics"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {"type": "object", "properties": {}},
    "output_schema": {
        "type": "object",
        "required": ["fs_encoding", "preferred_encoding", "path_sep", "utf8_ready"],
        "properties": {"fs_encoding": {"type": "string"}, "preferred_encoding": {"type": "string"}, "path_sep": {"type": "string"}, "utf8_ready": {"type": "boolean"}},
    },
})
def locale_encoding_check() -> dict[str, Any]:
    """Inspect host OS encoding defaults."""
    fs_enc = sys.getfilesystemencoding()
    pref_enc = locale.getpreferredencoding(False)
    return {
        "fs_encoding": fs_enc,
        "preferred_encoding": pref_enc,
        "path_sep": os.sep,
        "utf8_ready": "utf" in fs_enc.lower(),
    }


@capability_tool({
    "tool_id": "computer.diagnostics.log_tail_errors",
    "name": "Structured System Log Severity & Error Triage",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "sys_diagnostics",
    "description": "Classify log stream lines into ERROR, WARNING, and INFO buckets and rank repeated failure signatures.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Log Severity Frequency Aggregation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["log_text"],
        "properties": {"log_text": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["error_count", "warning_count", "top_errors"],
        "properties": {"error_count": {"type": "integer"}, "warning_count": {"type": "integer"}, "top_errors": {"type": "array"}},
    },
})
def log_tail_errors(log_text: str) -> dict[str, Any]:
    """Aggregate log error and warning counts cleanly."""
    errs: Counter[str] = Counter()
    warns = 0
    for raw in log_text.splitlines():
        line = raw.strip()
        if not line:
            continue
        upper = line.upper()
        if "ERROR" in upper or "CRITICAL" in upper or "FATAL" in upper:
            errs[line[:120]] += 1
        elif "WARN" in upper:
            warns += 1
    return {
        "error_count": sum(errs.values()),
        "warning_count": warns,
        "top_errors": [{"message": m, "count": c} for m, c in errs.most_common(5)],
    }
