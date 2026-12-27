"""Phase 10 expanded verified capabilities for Computer & Operating Systems."""

from __future__ import annotations

import fnmatch
import math
from pathlib import Path
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "computer.system_inspection.uptime_human_duration",
    "name": "System Seconds Uptime to Days/Hours/Minutes/Seconds Formatter",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "system_inspection",
    "description": "Break raw OS/service uptime seconds into exact days, hours, minutes, seconds and ISO display label.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["POSIX Uptime Duration Decomposition"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["seconds"],
        "properties": {"seconds": {"type": "number", "minimum": 0}},
    },
    "output_schema": {
        "type": "object",
        "required": ["days", "hours", "minutes", "formatted"],
        "properties": {"days": {"type": "integer"}, "hours": {"type": "integer"}, "minutes": {"type": "integer"}, "formatted": {"type": "string"}},
    },
})
def uptime_human_duration(seconds: float) -> dict[str, Any]:
    """Format duration seconds cleanly into Dd Xh Ym Zs breakdown."""
    tot = int(seconds)
    days, rem = divmod(tot, 86400)
    hrs, rem = divmod(rem, 3600)
    mins, secs = divmod(rem, 60)
    return {"days": days, "hours": hrs, "minutes": mins, "formatted": f"{days}d {hrs}h {mins}m {secs}s"}


@capability_tool({
    "tool_id": "computer.filesystem_utilities.duplicate_filename_collision_scan",
    "name": "Read-Only Cross-Directory Duplicate Basename Scanner",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "filesystem_utilities",
    "description": "Scan directory tree read-only to identify filenames appearing across multiple folders for flat-bundle collision safety.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Flat Bundle Export Filename Collision Check"],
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
        "required": ["colliding_basenames", "collision_count"],
        "properties": {"colliding_basenames": {"type": "object"}, "collision_count": {"type": "integer"}},
    },
})
def duplicate_filename_collision_scan(root_path: str) -> dict[str, Any]:
    """Detect repeated file basenames across subdirectories read-only."""
    if not root_path.strip():
        raise ValueError("root_path must not be blank.")
    root = Path(root_path)
    if not root.is_dir():
        raise FileNotFoundError(f"Directory not found: {root_path}")
    by_name: dict[str, list[str]] = {}
    for p in root.rglob("*"):
        if p.is_file():
            by_name.setdefault(p.name, []).append(str(p.relative_to(root)).replace("\\", "/"))
    dups = {k: sorted(v) for k, v in sorted(by_name.items()) if len(v) > 1}
    return {"colliding_basenames": dups, "collision_count": len(dups)}


@capability_tool({
    "tool_id": "computer.system_inspection.memory_page_align_calc",
    "name": "Virtual Memory Page Size (4KiB/64KiB/2MiB) Allocation Aligner",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "system_inspection",
    "description": "Round requested byte allocation cleanly upward to page_bytes alignment reporting slack waste %.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["OS Virtual Memory Page Boundary Alignment"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["requested_bytes", "page_bytes"],
        "properties": {"requested_bytes": {"type": "integer", "minimum": 1}, "page_bytes": {"type": "integer", "enum": [4096, 65536, 2097152]}},
    },
    "output_schema": {
        "type": "object",
        "required": ["aligned_bytes", "pages_used", "slack_pct"],
        "properties": {"aligned_bytes": {"type": "integer"}, "pages_used": {"type": "integer"}, "slack_pct": {"type": "number"}},
    },
})
def memory_page_align_calc(requested_bytes: int, page_bytes: int) -> dict[str, Any]:
    """Compute aligned memory page allocation size and internal slack %."""
    pages = math.ceil(requested_bytes / page_bytes)
    aligned = pages * page_bytes
    slack_pct = ((aligned - requested_bytes) / aligned) * 100.0
    return {"aligned_bytes": aligned, "pages_used": pages, "slack_pct": round(slack_pct, 2)}


@capability_tool({
    "tool_id": "computer.filesystem_utilities.gitignore_untracked_sim",
    "name": "Gitignore Glob Pattern Path Filter Simulator",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "filesystem_utilities",
    "description": "Simulate .gitignore exclusion patterns against relative file paths returning kept and ignored path lists.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Repository Ignore Pattern Matching Dry-Run"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["patterns", "paths"],
        "properties": {"patterns": {"type": "array", "minItems": 1, "items": {"type": "string"}}, "paths": {"type": "array", "minItems": 1, "items": {"type": "string"}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["tracked_paths", "ignored_paths"],
        "properties": {"tracked_paths": {"type": "array"}, "ignored_paths": {"type": "array"}},
    },
})
def gitignore_untracked_sim(patterns: list[str], paths: list[str]) -> dict[str, Any]:
    """Partition candidate relative paths into ignored vs tracked lists."""
    pats = [p.strip().rstrip("/") for p in patterns if p.strip() and not p.strip().startswith("#")]
    ignored: list[str] = []
    tracked: list[str] = []
    for path in paths:
        norm = path.strip().replace("\\", "/")
        parts = norm.split("/")
        hit = any(fnmatch.fnmatch(norm, pt) or any(fnmatch.fnmatch(part, pt) for part in parts) for pt in pats)
        if hit:
            ignored.append(norm)
        else:
            tracked.append(norm)
    return {"tracked_paths": tracked, "ignored_paths": ignored}


@capability_tool({
    "tool_id": "computer.system_inspection.port_range_conflict_check",
    "name": "Local Service Port Binding Conflict & Privileged Range Auditor",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "system_inspection",
    "description": "Audit local service port maps detecting duplicate host port collisions and privileged <1024 ports cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Local Microservice TCP Port Allocation Conflict Check"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["services"],
        "properties": {"services": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["name", "port"]}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["conflicting_ports", "privileged_ports", "conflict_free"],
        "properties": {"conflicting_ports": {"type": "array"}, "privileged_ports": {"type": "array"}, "conflict_free": {"type": "boolean"}},
    },
})
def port_range_conflict_check(services: list[dict[str, Any]]) -> dict[str, Any]:
    """Detect duplicate TCP port bindings and <1024 privileged ports."""
    seen: dict[int, int] = {}
    priv: list[int] = []
    for s in services:
        p = int(s["port"])
        seen[p] = seen.get(p, 0) + 1
        if p < 1024:
            priv.append(p)
    conflicts = sorted(p for p, cnt in seen.items() if cnt > 1)
    return {"conflicting_ports": conflicts, "privileged_ports": sorted(set(priv)), "conflict_free": len(conflicts) == 0}
