"""Phase 6 expanded verified capabilities for Gaming Utilities."""

from __future__ import annotations

import math
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "gaming.hardware.psu_wattage_headroom",
    "name": "Gaming PC PSU Wattage & Transient Spike Headroom Estimator",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "hardware_bench",
    "description": "Sum CPU package power, GPU TBP (with transient excursion factor), drives/fans, and compare to PSU rating.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["ATX 3.0 Power Excursion & Efficiency Curve Sizing"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["cpu_watts", "gpu_watts", "psu_rated_watts"],
        "properties": {
            "cpu_watts": {"type": "number", "minimum": 10},
            "gpu_watts": {"type": "number", "minimum": 0},
            "other_watts": {"type": "number", "minimum": 0},
            "psu_rated_watts": {"type": "number", "minimum": 150},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["estimated_load_watts", "peak_with_headroom_watts", "recommended_psu_sufficient"],
        "properties": {
            "estimated_load_watts": {"type": "number"},
            "peak_with_headroom_watts": {"type": "number"},
            "recommended_psu_sufficient": {"type": "boolean"},
        },
    },
})
def psu_wattage_headroom(
    cpu_watts: float, gpu_watts: float, psu_rated_watts: float, other_watts: float = 65.0
) -> dict[str, Any]:
    """Calculate gaming rig sustained & transient PSU wattage margin."""
    load = cpu_watts + gpu_watts + other_watts
    peak = load * 1.25
    return {
        "estimated_load_watts": round(load, 1),
        "peak_with_headroom_watts": round(peak, 1),
        "recommended_psu_sufficient": psu_rated_watts >= peak,
    }


@capability_tool({
    "tool_id": "gaming.display.ppi_viewing_distance",
    "name": "Monitor Pixel Density (PPI) & Retina Viewing Distance Calculator",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "telemetry_perf",
    "description": "Compute screen PPI from pixel resolution & diagonal inches plus minimum 20/20 retinal acuity distance in cm.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Display PPI & 60 PPD Angular Retinal Acuity"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["width_px", "height_px", "diagonal_inches"],
        "properties": {
            "width_px": {"type": "integer", "minimum": 320},
            "height_px": {"type": "integer", "minimum": 240},
            "diagonal_inches": {"type": "number", "minimum": 5.0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["ppi", "retina_distance_cm"],
        "properties": {"ppi": {"type": "number"}, "retina_distance_cm": {"type": "number"}},
    },
})
def ppi_viewing_distance(width_px: int, height_px: int, diagonal_inches: float) -> dict[str, Any]:
    """Calculate screen PPI and 60-PPD retinal viewing distance."""
    ppi = math.hypot(width_px, height_px) / diagonal_inches
    # 1 arcminute (~1/60 deg) acuity distance in inches = 3438 / ppi
    dist_cm = (3438.0 / ppi) * 2.54
    return {"ppi": round(ppi, 2), "retina_distance_cm": round(dist_cm, 1)}


@capability_tool({
    "tool_id": "gaming.perf.frame_pacing_variance",
    "name": "Frame-Time Delta RMSSD Smoothness Scorer",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "telemetry_perf",
    "description": "Compute Root-Mean-Square of Successive Differences (RMSSD) across frame times to score pacing consistency.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Consecutive Frame-Time Jitter RMSSD"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["frametimes_ms"],
        "properties": {"frametimes_ms": {"type": "array", "minItems": 3, "items": {"type": "number", "minimum": 0.1}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["rmssd_ms", "pacing_grade"],
        "properties": {"rmssd_ms": {"type": "number"}, "pacing_grade": {"type": "string"}},
    },
})
def frame_pacing_variance(frametimes_ms: list[float]) -> dict[str, Any]:
    """Evaluate consecutive frame-to-frame delta smoothness."""
    diffs = [(frametimes_ms[i] - frametimes_ms[i - 1]) ** 2 for i in range(1, len(frametimes_ms))]
    rmssd = math.sqrt(sum(diffs) / len(diffs))
    grade = "butter_smooth" if rmssd < 1.0 else ("stable" if rmssd < 3.0 else "juddery")
    return {"rmssd_ms": round(rmssd, 4), "pacing_grade": grade}


@capability_tool({
    "tool_id": "gaming.storage.shader_cache_size_audit",
    "name": "Game Shader-Cache Asset Directory Size Breakdown",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "library_saves",
    "description": "Analyze shader-cache and pipeline-cache files inside a directory non-destructively reporting MB total and largest files.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Read-Only Shader Cache Storage Profiling"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["cache_dir"],
        "properties": {"cache_dir": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["file_count", "total_mb", "largest_files"],
        "properties": {"file_count": {"type": "integer"}, "total_mb": {"type": "number"}, "largest_files": {"type": "array"}},
    },
})
def shader_cache_size_audit(cache_dir: str) -> dict[str, Any]:
    """Inspect shader cache directory file sizes cleanly read-only."""
    from pathlib import Path

    root = Path(cache_dir)
    if not root.is_dir():
        raise FileNotFoundError(f"Directory not found: {cache_dir}")
    entries = sorted(
        ((p.stat().st_size, p.name) for p in root.rglob("*") if p.is_file()),
        reverse=True,
    )
    tot = sum(sz for sz, _ in entries)
    return {
        "file_count": len(entries),
        "total_mb": round(tot / (1024.0 * 1024.0), 4),
        "largest_files": [{"name": n, "bytes": sz} for sz, n in entries[:5]],
    }
