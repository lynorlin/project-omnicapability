"""Phase 7 expanded verified capabilities for Gaming Utilities."""

from __future__ import annotations

import math
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "gaming.performance.one_pct_low_fps_calc",
    "name": "Average, 1% Low & 0.1% Low FPS Frame-Time Telemetry Scorer",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "performance_telemetry",
    "description": "Compute true frame-time-weighted average FPS, 1% low FPS, and 0.1% low FPS cleanly from frame durations in ms.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["NVIDIA FrameView / CapFrameX Percentile FPS Calculation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["frametimes_ms"],
        "properties": {"frametimes_ms": {"type": "array", "minItems": 5, "items": {"type": "number", "minimum": 0.1}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["avg_fps", "low_1pct_fps", "low_01pct_fps"],
        "properties": {"avg_fps": {"type": "number"}, "low_1pct_fps": {"type": "number"}, "low_01pct_fps": {"type": "number"}},
    },
})
def one_pct_low_fps_calc(frametimes_ms: list[float]) -> dict[str, Any]:
    """Calculate frame-time-exact Avg, 1% low, and 0.1% low FPS."""
    mean_ms = sum(frametimes_ms) / len(frametimes_ms)
    s = sorted(frametimes_ms)
    p99 = s[min(len(s) - 1, math.floor(0.99 * (len(s) - 1)))]
    p999 = s[min(len(s) - 1, math.floor(0.999 * (len(s) - 1)))]
    return {
        "avg_fps": round(1000.0 / mean_ms, 2),
        "low_1pct_fps": round(1000.0 / p99, 2),
        "low_01pct_fps": round(1000.0 / p999, 2),
    }


@capability_tool({
    "tool_id": "gaming.performance.upscale_render_res",
    "name": "DLSS / FSR Preset Internal Render Resolution Calculator",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "performance_telemetry",
    "description": "Compute exact internal base render resolution (width x height) and pixel fill reduction from output display dimensions and upscale preset.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["AMD FSR / NVIDIA DLSS Standard Scale Factors"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["out_width", "out_height", "preset"],
        "properties": {
            "out_width": {"type": "integer", "minimum": 640},
            "out_height": {"type": "integer", "minimum": 480},
            "preset": {"type": "string", "enum": ["ultra_quality", "quality", "balanced", "performance", "ultra_performance"]},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["render_width", "render_height", "shading_pixel_ratio"],
        "properties": {"render_width": {"type": "integer"}, "render_height": {"type": "integer"}, "shading_pixel_ratio": {"type": "number"}},
    },
})
def upscale_render_res(out_width: int, out_height: int, preset: str) -> dict[str, Any]:
    """Compute base render resolution and shading fill savings for upscalers."""
    factors = {
        "ultra_quality": 1.3,
        "quality": 1.5,
        "balanced": 1.7,
        "performance": 2.0,
        "ultra_performance": 3.0,
    }
    f = factors[preset]
    rw = max(2, int(round(out_width / f)) & ~1)
    rh = max(2, int(round(out_height / f)) & ~1)
    ratio = (rw * rh) / (out_width * out_height)
    return {"render_width": rw, "render_height": rh, "shading_pixel_ratio": round(ratio, 4)}


@capability_tool({
    "tool_id": "gaming.network.bufferbloat_latency_delta",
    "name": "Idle vs Under-Load Ping Bufferbloat Severity Grader",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "network_diagnostics",
    "description": "Compare idle vs download/upload loaded ping latency distributions and assign a bufferbloat latency penalty grade.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Waveform Bufferbloat Latency-Under-Load Grading"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["idle_ms", "loaded_ms"],
        "properties": {
            "idle_ms": {"type": "array", "minItems": 3, "items": {"type": "number", "minimum": 0.1}},
            "loaded_ms": {"type": "array", "minItems": 3, "items": {"type": "number", "minimum": 0.1}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["added_latency_ms", "grade"],
        "properties": {"added_latency_ms": {"type": "number"}, "grade": {"type": "string"}},
    },
})
def bufferbloat_latency_delta(idle_ms: list[float], loaded_ms: list[float]) -> dict[str, Any]:
    """Compute latency spike added under network saturation cleanly."""
    i_med = sorted(idle_ms)[len(idle_ms) // 2]
    l_med = sorted(loaded_ms)[len(loaded_ms) // 2]
    delta = max(0.0, l_med - i_med)
    if delta < 5.0:
        grade = "A+"
    elif delta < 30.0:
        grade = "A"
    elif delta < 60.0:
        grade = "B"
    elif delta < 200.0:
        grade = "C"
    else:
        grade = "F"
    return {"added_latency_ms": round(delta, 2), "grade": grade}


@capability_tool({
    "tool_id": "gaming.library.save_backup_rotate_plan",
    "name": "Dry-Run Save-Game Snapshot Retention Rotation Planner",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "library_saves",
    "description": "Compute a non-destructive keep/prune save-file rotation plan retaining the newest keep_count backups.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Dry-Run Rotating Game Save Snapshot Policy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["backups", "keep_count"],
        "properties": {
            "backups": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["filename", "epoch"]}},
            "keep_count": {"type": "integer", "minimum": 1, "maximum": 100},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["keep", "prune_candidates"],
        "properties": {"keep": {"type": "array"}, "prune_candidates": {"type": "array"}},
    },
})
def save_backup_rotate_plan(backups: list[dict[str, Any]], keep_count: int) -> dict[str, Any]:
    """Generate dry-run newest-N backup retention split cleanly."""
    ordered = sorted(backups, key=lambda b: float(b["epoch"]), reverse=True)
    return {
        "keep": [str(b["filename"]) for b in ordered[:keep_count]],
        "prune_candidates": [str(b["filename"]) for b in ordered[keep_count:]],
    }
