"""Computer and Operating Systems department capabilities."""

from __future__ import annotations

import json
import os
import platform
import shutil
import sys
from collections import Counter
from pathlib import Path
from typing import Any

from core.runtime.engine import capability_tool
from sandbox.runner import run_sandboxed_subprocess


@capability_tool({
    "tool_id": "computer.system.hardware_profile",
    "name": "Host Hardware & Runtime Profiler",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "system_inspection",
    "description": "Inspect local OS, CPU architecture, logical core count, Python version, CUDA GPU availability, and disk free space.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Python platform, os, shutil"],
    "permissions": ["system:inspect"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {"type": "object", "properties": {"path": {"type": "string"}}},
    "output_schema": {
        "type": "object",
        "required": ["os", "machine", "cpu_cores", "python_version", "disk_free_gb"],
        "properties": {
            "os": {"type": "string"},
            "machine": {"type": "string"},
            "cpu_cores": {"type": "integer"},
            "python_version": {"type": "string"},
            "disk_free_gb": {"type": "number"},
            "cuda_available": {"type": "boolean"},
        },
    },
})
def hardware_profile(path: str = ".") -> dict[str, Any]:
    if not str(path).strip():
        raise ValueError("path must not be blank.")
    usage = shutil.disk_usage(Path(path).resolve())
    cuda = False
    try:
        import torch  # type: ignore

        cuda = bool(torch.cuda.is_available())
    except Exception:
        pass
    return {
        "os": platform.system(),
        "os_release": platform.release(),
        "machine": platform.machine(),
        "cpu_cores": os.cpu_count() or 1,
        "python_version": sys.version.split()[0],
        "disk_total_gb": round(usage.total / (1024 ** 3), 2),
        "disk_free_gb": round(usage.free / (1024 ** 3), 2),
        "cuda_available": cuda,
    }


@capability_tool({
    "tool_id": "computer.system.disk_usage_tree",
    "name": "Workspace Disk Usage & Extension Breakdown",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "system_inspection",
    "description": "Scan a local directory to report total files, total bytes, and top file extensions by storage size.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Python pathlib directory traversal"],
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
        "required": ["file_count", "total_bytes", "by_extension"],
        "properties": {"file_count": {"type": "integer"}, "total_bytes": {"type": "integer"}, "by_extension": {"type": "object"}},
    },
})
def disk_usage_tree(directory: str) -> dict[str, Any]:
    if not directory.strip():
        raise ValueError("Directory path must not be blank.")
    root = Path(directory).resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"Directory not found: {directory}")
    total_bytes = 0
    file_count = 0
    ext_bytes: Counter[str] = Counter()
    for p in root.rglob("*"):
        if p.is_file():
            sz = p.stat().st_size
            file_count += 1
            total_bytes += sz
            ext = p.suffix.lower() or "(no_ext)"
            ext_bytes[ext] += sz
    top_ext = dict(ext_bytes.most_common(15))
    return {"file_count": file_count, "total_bytes": total_bytes, "by_extension": top_ext}


@capability_tool({
    "tool_id": "computer.system.env_path_audit",
    "name": "PATH Environment Integrity Auditor",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "system_inspection",
    "description": "Audit system PATH entries for missing directories and duplicate segments without reading secret environment variables.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["OS PATH hygiene inspection"],
    "permissions": ["system:inspect"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {"type": "object", "properties": {}},
    "output_schema": {
        "type": "object",
        "required": ["total_entries", "missing_paths", "duplicate_paths"],
        "properties": {
            "total_entries": {"type": "integer"},
            "missing_paths": {"type": "array"},
            "duplicate_paths": {"type": "array"},
        },
    },
})
def env_path_audit() -> dict[str, Any]:
    raw = os.environ.get("PATH", "")
    entries = [e for e in raw.split(os.pathsep) if e.strip()]
    seen: set[str] = set()
    dups: list[str] = []
    missing: list[str] = []
    for e in entries:
        norm = os.path.normcase(os.path.normpath(e))
        if norm in seen and e not in dups:
            dups.append(e)
        seen.add(norm)
        if not Path(e).exists():
            missing.append(e)
    return {"total_entries": len(entries), "missing_paths": missing, "duplicate_paths": dups}


@capability_tool({
    "tool_id": "computer.filesystem.directory_index",
    "name": "Local Directory File Indexer",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "filesystem_utilities",
    "description": "Build a searchable index of files under a directory filtered by optional substring or extension.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Local file indexing"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["directory"],
        "properties": {
            "directory": {"type": "string", "minLength": 1},
            "extension": {"type": "string"},
            "limit": {"type": "integer", "minimum": 1, "maximum": 1000},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["files", "count"],
        "properties": {"files": {"type": "array"}, "count": {"type": "integer"}},
    },
})
def directory_index(directory: str, extension: str = "", limit: int = 200) -> dict[str, Any]:
    if not directory.strip():
        raise ValueError("Directory path must not be blank.")
    root = Path(directory).resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"Directory not found: {directory}")
    ext_norm = extension.lower() if not extension or extension.startswith(".") else f".{extension.lower()}"
    out = []
    for p in sorted(root.rglob("*")):
        if p.is_file():
            if ext_norm and p.suffix.lower() != ext_norm:
                continue
            out.append({"path": p.relative_to(root).as_posix(), "bytes": p.stat().st_size})
            if len(out) >= limit:
                break
    return {"files": out, "count": len(out)}


@capability_tool({
    "tool_id": "computer.filesystem.incremental_backup_plan",
    "name": "Incremental Directory Sync & Backup Planner",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "filesystem_utilities",
    "description": "Compare source and backup directories without modifying files, listing new, modified, and unchanged items.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Delta manifest comparison"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["source_dir", "backup_dir"],
        "properties": {"source_dir": {"type": "string"}, "backup_dir": {"type": "string"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["to_copy", "unchanged_count"],
        "properties": {"to_copy": {"type": "array"}, "unchanged_count": {"type": "integer"}},
    },
})
def incremental_backup_plan(source_dir: str, backup_dir: str) -> dict[str, Any]:
    if not source_dir.strip() or not backup_dir.strip():
        raise ValueError("source_dir and backup_dir must not be blank.")
    src = Path(source_dir).resolve()
    dst = Path(backup_dir).resolve()
    if not src.is_dir():
        raise FileNotFoundError(f"Source directory not found: {source_dir}")
    to_copy: list[dict[str, Any]] = []
    unchanged = 0
    for p in sorted(src.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(src)
        target = dst / rel
        if not target.exists() or target.stat().st_size != p.stat().st_size:
            to_copy.append({"path": rel.as_posix(), "bytes": p.stat().st_size})
        else:
            unchanged += 1
    return {"to_copy": to_copy, "unchanged_count": unchanged}


@capability_tool({
    "tool_id": "computer.system.installed_tools_probe",
    "name": "Local Toolchain Availability Probe",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "system_inspection",
    "description": "Probe PATH for installed developer and media binaries (git, python, cargo, rustc, node, docker, ffmpeg).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["shutil.which runtime probe"],
    "permissions": ["system:inspect"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "properties": {"tools": {"type": "array", "items": {"type": "string"}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["available", "missing"],
        "properties": {"available": {"type": "object"}, "missing": {"type": "array"}},
    },
})
def installed_tools_probe(tools: list[str] | None = None) -> dict[str, Any]:
    targets = tools or ["git", "python", "rustc", "cargo", "node", "npm", "go", "docker", "ffmpeg"]
    avail = {}
    missing = []
    for t in targets:
        loc = shutil.which(t)
        if loc:
            avail[t] = loc
        else:
            missing.append(t)
    return {"available": avail, "missing": missing}


@capability_tool({
    "tool_id": "computer.native.rust_fnv_checksum",
    "name": "Rust Native FNV-1a & Adler-32 Checksum",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "system_inspection",
    "description": "Execute the compiled zero-dependency Rust binary (omni_native_hash) in a scrubbed sandbox to compute FNV-1a 64-bit and Adler-32 checksums.",
    "implementation_status": "implemented",
    "verification_status": "unverified",
    "source_references": ["crates/omni_native_hash/src/main.rs"],
    "permissions": ["process:exec"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "known_limitations": [
        "Requires a system linker (MSVC link.exe + Windows SDK on Windows, or ld on Linux/macOS) to compile crates/omni_native_hash."
    ],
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
def rust_fnv_checksum(payload: str) -> dict[str, Any]:
    repo_root = Path(__file__).resolve().parents[2]
    exe_name = "omni_native_hash.exe" if os.name == "nt" else "omni_native_hash"
    candidates = [
        repo_root / "crates" / "omni_native_hash" / "target" / "release" / exe_name,
        repo_root / "crates" / "omni_native_hash" / "target" / "debug" / exe_name,
    ]
    bin_path = next((c for c in candidates if c.exists()), None)
    if bin_path is None:
        raise FileNotFoundError(
            "Rust binary omni_native_hash not built yet. Run 'cargo build --release --manifest-path crates/omni_native_hash/Cargo.toml'."
        )
    res = run_sandboxed_subprocess([str(bin_path)], stdin_data=payload, timeout_seconds=10)
    if res.returncode != 0:
        raise RuntimeError(f"Native Rust binary failed: {res.stderr}")
    return json.loads(res.stdout)
