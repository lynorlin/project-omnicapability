"""Phase 11 expanded verified capabilities for Computer & OS Utilities."""

from __future__ import annotations

import math
import re
from typing import Any

from core.runtime.engine import capability_tool

_WIN_RESERVED = {"CON", "PRN", "AUX", "NUL"} | {f"COM{i}" for i in range(1, 10)} | {f"LPT{i}" for i in range(1, 10)}


@capability_tool({
    "tool_id": "computer.system_inspection.cpu_cache_line_pad_calc",
    "name": "64-Byte CPU L1 Cache Line Alignment & False-Sharing Pad Solver",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "system_inspection",
    "description": "Compute stride alignment padding to fit a struct cleanly inside 64B cache lines avoiding multi-core false sharing.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["x86/ARM64 64-Byte L1 Cache Line Alignment"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["struct_bytes"],
        "properties": {"struct_bytes": {"type": "integer", "minimum": 1}, "cache_line_bytes": {"type": "integer", "enum": [64, 128]}},
    },
    "output_schema": {
        "type": "object",
        "required": ["aligned_stride_bytes", "pad_bytes", "lines_per_element"],
        "properties": {"aligned_stride_bytes": {"type": "integer"}, "pad_bytes": {"type": "integer"}, "lines_per_element": {"type": "integer"}},
    },
})
def cpu_cache_line_pad_calc(struct_bytes: int, cache_line_bytes: int = 64) -> dict[str, Any]:
    """Compute cache-line aligned struct stride and padding byte count."""
    lines = math.ceil(struct_bytes / cache_line_bytes)
    stride = lines * cache_line_bytes
    return {"aligned_stride_bytes": stride, "pad_bytes": stride - struct_bytes, "lines_per_element": lines}


@capability_tool({
    "tool_id": "computer.filesystem_utilities.filename_cross_os_compat_lint",
    "name": "Windows / macOS / Linux Portable Filename Safety Linter",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "filesystem_utilities",
    "description": "Validate filenames against Windows NTFS reserved device names, illegal characters, and trailing dots/spaces.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Microsoft Windows Naming Files, Paths, and Namespaces"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["filenames"],
        "properties": {"filenames": {"type": "array", "minItems": 1, "items": {"type": "string"}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["violations", "portable"],
        "properties": {"violations": {"type": "array"}, "portable": {"type": "boolean"}},
    },
})
def filename_cross_os_compat_lint(filenames: list[str]) -> dict[str, Any]:
    """Audit candidate file names for cross-platform NTFS/APFS/POSIX portability."""
    if not filenames:
        raise ValueError("filenames must not be empty.")
    violations: list[dict[str, str]] = []
    for name in filenames:
        if not name or not name.strip():
            violations.append({"filename": name, "reason": "empty_or_whitespace"})
            continue
        if re.search(r'[<>:"/\\|?*\x00-\x1f]', name):
            violations.append({"filename": name, "reason": "illegal_ntfs_char"})
        if name.endswith((".", " ")):
            violations.append({"filename": name, "reason": "trailing_dot_or_space"})
        stem = name.split(".", 1)[0].upper()
        if stem in _WIN_RESERVED:
            violations.append({"filename": name, "reason": f"reserved_device_name_{stem}"})
    return {"violations": violations, "portable": len(violations) == 0}


@capability_tool({
    "tool_id": "computer.system_inspection.nvme_iops_queue_depth_little",
    "name": "NVMe Queue-Depth Little's Law IOPS & Latency Calculator",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "system_inspection",
    "description": "Compute achievable storage IOPS from NVMe queue depth and mean device latency (ms) via Little's Law.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Little's Law Storage Queue Concurrency"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["queue_depth", "latency_ms"],
        "properties": {"queue_depth": {"type": "integer", "minimum": 1}, "latency_ms": {"type": "number", "exclusiveMinimum": 0}},
    },
    "output_schema": {
        "type": "object",
        "required": ["expected_iops", "bw_mb_s_4k"],
        "properties": {"expected_iops": {"type": "number"}, "bw_mb_s_4k": {"type": "number"}},
    },
})
def nvme_iops_queue_depth_little(queue_depth: int, latency_ms: float) -> dict[str, Any]:
    """Estimate random 4K IOPS and MB/s via Little's Law L = lambda * W."""
    iops = queue_depth / (latency_ms / 1000.0)
    mb_s = (iops * 4096.0) / (1024.0 * 1024.0)
    return {"expected_iops": round(iops, 1), "bw_mb_s_4k": round(mb_s, 2)}


@capability_tool({
    "tool_id": "computer.filesystem_utilities.symbolic_chmod_octal_convert",
    "name": "POSIX Octal Mode <-> Symbolic rwxrwxrwx Permission Decoder",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "filesystem_utilities",
    "description": "Decode a 3-digit POSIX octal file mode ('755', '600') into symbolic rwx strings and world-writable alerts.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["POSIX.1-2017 File Mode Bits"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["octal_mode"],
        "properties": {"octal_mode": {"type": "string", "minLength": 3, "maxLength": 4}},
    },
    "output_schema": {
        "type": "object",
        "required": ["symbolic", "world_writable"],
        "properties": {"symbolic": {"type": "string"}, "world_writable": {"type": "boolean"}},
    },
})
def symbolic_chmod_octal_convert(octal_mode: str) -> dict[str, Any]:
    """Convert POSIX octal mode string into symbolic rwxrwxrwx string."""
    s = octal_mode.strip()
    if len(s) == 4 and s.startswith("0"):
        s = s[1:]
    if not re.fullmatch(r"[0-7]{3}", s):
        raise ValueError(f"Invalid 3-digit octal mode: {octal_mode!r}")
    table = ["---", "--x", "-w-", "-wx", "r--", "r-x", "rw-", "rwx"]
    sym = "".join(table[int(ch)] for ch in s)
    return {"symbolic": sym, "world_writable": (int(s[2]) & 2) != 0}


@capability_tool({
    "tool_id": "computer.system_inspection.ups_battery_runtime_minutes",
    "name": "Workstation UPS Battery Runtime & Load Percentage Estimator",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "system_inspection",
    "description": "Estimate battery UPS backup minutes under workstation watt draw accounting for inverter efficiency.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["UPS Lead-Acid / LiFePO4 Inverter Runtime Sizing"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["battery_wh", "load_watts"],
        "properties": {
            "battery_wh": {"type": "number", "exclusiveMinimum": 0},
            "load_watts": {"type": "number", "exclusiveMinimum": 0},
            "inverter_efficiency": {"type": "number", "minimum": 0.5, "maximum": 0.99},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["runtime_minutes", "usable_wh"],
        "properties": {"runtime_minutes": {"type": "number"}, "usable_wh": {"type": "number"}},
    },
})
def ups_battery_runtime_minutes(battery_wh: float, load_watts: float, inverter_efficiency: float = 0.85) -> dict[str, Any]:
    """Compute estimated UPS backup runtime in minutes."""
    usable = battery_wh * inverter_efficiency
    mins = (usable / load_watts) * 60.0
    return {"runtime_minutes": round(mins, 2), "usable_wh": round(usable, 2)}
