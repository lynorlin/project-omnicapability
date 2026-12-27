"""Phase 9 expanded verified capabilities for Computer & Operating Systems."""

from __future__ import annotations

import ipaddress
import re
from pathlib import Path
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "computer.system_inspection.byte_unit_human_format",
    "name": "Dual IEC Binary (GiB) & SI Decimal (GB) Storage Formatter",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "system_inspection",
    "description": "Convert raw byte count into exact human-readable IEC (1024) and SI (1000) storage strings cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["IEC 80000-13 Binary vs SI Decimal Prefixes"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["byte_count"],
        "properties": {"byte_count": {"type": "integer", "minimum": 0}},
    },
    "output_schema": {
        "type": "object",
        "required": ["iec", "si"],
        "properties": {"iec": {"type": "string"}, "si": {"type": "string"}},
    },
})
def byte_unit_human_format(byte_count: int) -> dict[str, Any]:
    """Format exact bytes cleanly as binary IEC and decimal SI units."""
    def _fmt(val: float, base: float, units: tuple[str, ...]) -> str:
        u_idx = 0
        while val >= base and u_idx < len(units) - 1:
            val /= base
            u_idx += 1
        return f"{val:.2f} {units[u_idx]}"

    return {
        "iec": _fmt(float(byte_count), 1024.0, ("B", "KiB", "MiB", "GiB", "TiB")),
        "si": _fmt(float(byte_count), 1000.0, ("B", "KB", "MB", "GB", "TB")),
    }


@capability_tool({
    "tool_id": "computer.filesystem_utilities.extension_mismatch_magic",
    "name": "File Magic-Bytes Signature vs Filename Extension Verifier",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "filesystem_utilities",
    "description": "Read first 16 magic header bytes of a local file read-only to detect PNG/JPEG/PDF/ZIP/WAV extension spoofing.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["File Magic Number Signature Verification"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["file_path"],
        "properties": {"file_path": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["detected_format", "declared_ext", "matches_extension"],
        "properties": {"detected_format": {"type": "string"}, "declared_ext": {"type": "string"}, "matches_extension": {"type": "boolean"}},
    },
})
def extension_mismatch_magic(file_path: str) -> dict[str, Any]:
    """Compare leading magic bytes against declared filename extension safely."""
    if not file_path.strip():
        raise ValueError("file_path must not be blank.")
    p = Path(file_path)
    if not p.is_file():
        raise FileNotFoundError(f"File not found: {file_path}")
    head = p.read_bytes()[:16]
    ext = p.suffix.lower()
    sigs = [
        (b"\x89PNG\r\n\x1a\n", "png", {".png"}),
        (b"\xff\xd8\xff", "jpeg", {".jpg", ".jpeg"}),
        (b"%PDF-", "pdf", {".pdf"}),
        (b"PK\x03\x04", "zip", {".zip", ".xlsx", ".docx", ".pptx"}),
        (b"RIFF", "riff", {".wav", ".webp", ".avi"}),
    ]
    det = "unknown"
    matches = True
    for magic, fmt, exts in sigs:
        if head.startswith(magic):
            det = fmt
            matches = ext in exts
            break
    return {"detected_format": det, "declared_ext": ext, "matches_extension": matches}


@capability_tool({
    "tool_id": "computer.system_inspection.semver_toolchain_constraint",
    "name": "Local Binary / Interpreter Version Range Satisfaction Checker",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "system_inspection",
    "description": "Check whether an installed version string (e.g. '3.12.4') satisfies min_version and exclusive max_version bounds.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Toolchain Version Bounds Validation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["version", "min_version"],
        "properties": {"version": {"type": "string", "minLength": 3}, "min_version": {"type": "string", "minLength": 3}, "max_exclusive": {"type": "string"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["satisfied", "parsed_tuple"],
        "properties": {"satisfied": {"type": "boolean"}, "parsed_tuple": {"type": "array"}},
    },
})
def semver_toolchain_constraint(version: str, min_version: str, max_exclusive: str | None = None) -> dict[str, Any]:
    """Compare dotted semantic version tuples strictly against min/max gates."""
    def _tup(v: str) -> tuple[int, ...]:
        nums = [int(x) for x in re.findall(r"\d+", v)[:3]]
        if not nums:
            raise ValueError(f"Unparseable version string: {v!r}")
        while len(nums) < 3:
            nums.append(0)
        return tuple(nums)

    cur = _tup(version)
    ok = cur >= _tup(min_version)
    if max_exclusive:
        ok = ok and cur < _tup(max_exclusive)
    return {"satisfied": ok, "parsed_tuple": list(cur)}


@capability_tool({
    "tool_id": "computer.filesystem_utilities.empty_zero_tree_prune_dry",
    "name": "Dry-Run Workspace Cleanup (Empty Dirs + Temp Files) Previewer",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "filesystem_utilities",
    "description": "Report empty directories and .tmp/.bak files under root_path read-only without mutating disk.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Non-Destructive Dry-Run Filesystem Cleanup Preview"],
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
        "required": ["candidate_count", "reclaimable_bytes"],
        "properties": {"candidate_count": {"type": "integer"}, "reclaimable_bytes": {"type": "integer"}},
    },
})
def empty_zero_tree_prune_dry(root_path: str) -> dict[str, Any]:
    """Preview empty dir + temp cleanup candidates strictly read-only."""
    if not root_path.strip():
        raise ValueError("root_path must not be blank.")
    root = Path(root_path)
    if not root.is_dir():
        raise FileNotFoundError(f"Directory not found: {root_path}")
    cnt = rbytes = 0
    for p in root.rglob("*"):
        if p.is_dir() and not any(p.iterdir()):
            cnt += 1
        elif p.is_file() and p.suffix.lower() in (".tmp", ".bak", ".old"):
            cnt += 1
            rbytes += p.stat().st_size
    return {"candidate_count": cnt, "reclaimable_bytes": rbytes}


@capability_tool({
    "tool_id": "computer.system_inspection.cpu_load_average_saturation",
    "name": "POSIX 1m/5m/15m Load Average Core Saturation & Trend Classifier",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "system_inspection",
    "description": "Normalize POSIX 1/5/15-minute load averages by logical CPU cores to classify saturation & workload trend.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["POSIX Load Average Per-Core Runqueue Normalization"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["load_1m", "load_5m", "load_15m", "logical_cores"],
        "properties": {
            "load_1m": {"type": "number", "minimum": 0},
            "load_5m": {"type": "number", "minimum": 0},
            "load_15m": {"type": "number", "minimum": 0},
            "logical_cores": {"type": "integer", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["load_per_core_1m", "status", "trend"],
        "properties": {"load_per_core_1m": {"type": "number"}, "status": {"type": "string"}, "trend": {"type": "string"}},
    },
})
def cpu_load_average_saturation(
    load_1m: float,
    load_5m: float,
    load_15m: float,
    logical_cores: int,
) -> dict[str, Any]:
    """Evaluate per-core CPU runqueue saturation and rising vs falling trend."""
    per_core_1 = load_1m / logical_cores
    status = "overloaded" if per_core_1 >= 1.25 else ("saturated" if per_core_1 >= 0.85 else "healthy")
    if load_1m > load_5m > load_15m:
        trend = "rising"
    elif load_1m < load_5m < load_15m:
        trend = "draining"
    else:
        trend = "steady"
    return {"load_per_core_1m": round(per_core_1, 3), "status": status, "trend": trend}
