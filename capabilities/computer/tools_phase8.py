"""Phase 8 expanded verified capabilities for Computer & Operating Systems."""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "computer.system_inspection.python_venv_site_check",
    "name": "Python Interpreter & Virtualenv Isolation Inspector",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "system_inspection",
    "description": "Report active Python version, prefix vs base_prefix virtualenv state, and default stdout/filesystem encoding cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["PEP 405 Python Virtual Environment Detection"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {"type": "object", "properties": {"include_paths": {"type": "boolean"}}},
    "output_schema": {
        "type": "object",
        "required": ["python_version", "in_virtualenv", "fs_encoding"],
        "properties": {"python_version": {"type": "string"}, "in_virtualenv": {"type": "boolean"}, "fs_encoding": {"type": "string"}},
    },
})
def python_venv_site_check(include_paths: bool = False) -> dict[str, Any]:
    """Inspect active Python runtime environment state cleanly."""
    res: dict[str, Any] = {
        "python_version": sys.version.split()[0],
        "in_virtualenv": sys.prefix != sys.base_prefix,
        "fs_encoding": sys.getfilesystemencoding(),
    }
    if include_paths:
        res["executable"] = sys.executable
    return res


@capability_tool({
    "tool_id": "computer.filesystem_utilities.path_depth_limit_audit",
    "name": "Read-Only Deeply Nested Directory Depth Auditor",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "filesystem_utilities",
    "description": "Measure directory tree nesting depth and report paths exceeding max_depth read-only.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Filesystem Tree Hierarchy Depth Audit"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["root_path", "max_depth"],
        "properties": {"root_path": {"type": "string", "minLength": 1}, "max_depth": {"type": "integer", "minimum": 1, "maximum": 50}},
    },
    "output_schema": {
        "type": "object",
        "required": ["observed_max_depth", "over_depth_paths", "within_limit"],
        "properties": {"observed_max_depth": {"type": "integer"}, "over_depth_paths": {"type": "array"}, "within_limit": {"type": "boolean"}},
    },
})
def path_depth_limit_audit(root_path: str, max_depth: int) -> dict[str, Any]:
    """Scan filesystem tree depth cleanly without modifying disk."""
    root = Path(root_path)
    if not root.is_dir():
        raise FileNotFoundError(f"Directory not found: {root_path}")
    obs = 0
    over: list[str] = []
    for p in root.rglob("*"):
        depth = len(p.relative_to(root).parts)
        obs = max(obs, depth)
        if depth > max_depth:
            over.append(str(p.relative_to(root)))
    return {"observed_max_depth": obs, "over_depth_paths": sorted(over)[:50], "within_limit": len(over) == 0}


@capability_tool({
    "tool_id": "computer.filesystem_utilities.temp_artifact_size_summary",
    "name": "Read-Only Cache & Temporary Artifact Footprint Summary",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "filesystem_utilities",
    "description": "Sum byte footprints across __pycache__, .tmp, .log, and .bak files inside a workspace read-only without deletion.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Dry-Run Workspace Cache & Temp File Accounting"],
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
        "required": ["temp_file_count", "total_bytes"],
        "properties": {"temp_file_count": {"type": "integer"}, "total_bytes": {"type": "integer"}},
    },
})
def temp_artifact_size_summary(root_path: str) -> dict[str, Any]:
    """Measure temporary/cache artifact storage footprint read-only."""
    root = Path(root_path)
    if not root.is_dir():
        raise FileNotFoundError(f"Directory not found: {root_path}")
    cnt = tot = 0
    for p in root.rglob("*"):
        if p.is_file() and ("__pycache__" in p.parts or p.suffix.lower() in (".tmp", ".log", ".bak", ".pyc")):
            cnt += 1
            tot += p.stat().st_size
    return {"temp_file_count": cnt, "total_bytes": tot}


@capability_tool({
    "tool_id": "computer.system_inspection.env_var_duplicate_path_check",
    "name": "OS PATH String Duplicate & Empty-Segment Cleaner",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "system_inspection",
    "description": "Parse a PATH environment string using separator and report duplicates/empty slots alongside deduplicated PATH.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Cross-Platform PATH Integrity & Deduplication"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["path_string"],
        "properties": {"path_string": {"type": "string", "minLength": 2}, "sep": {"type": "string", "minLength": 1, "maxLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["duplicates", "empty_segments", "deduplicated_path"],
        "properties": {"duplicates": {"type": "array"}, "empty_segments": {"type": "integer"}, "deduplicated_path": {"type": "string"}},
    },
})
def env_var_duplicate_path_check(path_string: str, sep: str = os.pathsep) -> dict[str, Any]:
    """Audit PATH segments for redundant duplicates and empty slots."""
    raw_parts = path_string.split(sep)
    empty = sum(1 for p in raw_parts if not p.strip())
    seen: set[str] = set()
    dups: list[str] = []
    clean: list[str] = []
    for p in raw_parts:
        val = p.strip().rstrip("/\\") if len(p.strip()) > 3 else p.strip()
        if not val:
            continue
        key = val.lower() if os.name == "nt" else val
        if key in seen:
            dups.append(val)
        else:
            seen.add(key)
            clean.append(val)
    return {"duplicates": dups, "empty_segments": empty, "deduplicated_path": sep.join(clean)}
