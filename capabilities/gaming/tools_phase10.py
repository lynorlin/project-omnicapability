"""Phase 10 expanded verified capabilities for Gaming Utilities."""

from __future__ import annotations

import hashlib
import math
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "gaming.performance_telemetry.frametime_onepct_jitter_budget",
    "name": "Frame-Time 1% Low FPS & Target Hz Jitter Budget Audit",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "performance_telemetry",
    "description": "Analyze frame-time samples (ms) for average FPS, 1% low FPS, stutter spikes, and miss ratio against display Hz.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["PC Frame Pacing & 1% Low Frametime Telemetry"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["frametimes_ms"],
        "properties": {"frametimes_ms": {"type": "array", "minItems": 2}, "target_hz": {"type": "number", "exclusiveMinimum": 0}},
    },
    "output_schema": {
        "type": "object",
        "required": ["avg_fps", "one_pct_low_fps", "budget_miss_count"],
        "properties": {"avg_fps": {"type": "number"}, "one_pct_low_fps": {"type": "number"}, "budget_miss_count": {"type": "integer"}},
    },
})
def frametime_onepct_jitter_budget(frametimes_ms: list[float], target_hz: float = 60.0) -> dict[str, Any]:
    """Compute average FPS, 1% low FPS, and Hz budget misses from frame-time trace."""
    vals = [float(x) for x in frametimes_ms]
    if len(vals) < 2 or any(v <= 0 for v in vals):
        raise ValueError("frametimes_ms must contain >= 2 positive durations.")
    budget_ms = 1000.0 / target_hz
    avg_ft = sum(vals) / len(vals)
    sorted_desc = sorted(vals, reverse=True)
    top_n = max(1, int(math.ceil(0.01 * len(vals))))
    one_pct_ft = sum(sorted_desc[:top_n]) / top_n
    misses = sum(1 for v in vals if v > budget_ms)
    return {
        "avg_fps": round(1000.0 / avg_ft, 2),
        "one_pct_low_fps": round(1000.0 / one_pct_ft, 2),
        "budget_ms": round(budget_ms, 3),
        "budget_miss_count": misses,
    }


@capability_tool({
    "tool_id": "gaming.network_diagnostics.tickrate_interp_delay_ms",
    "name": "Multiplayer Server Tickrate & Client Lerp Interpolation Delay",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "network_diagnostics",
    "description": "Compute tick duration, interpolation lerp window (cl_interp), and effective peek latency budget.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Valve Source Engine / Competitive FPS Netcode"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["tickrate_hz", "ping_ms"],
        "properties": {
            "tickrate_hz": {"type": "number", "exclusiveMinimum": 0},
            "ping_ms": {"type": "number", "minimum": 0},
            "interp_ratio": {"type": "integer", "minimum": 1, "maximum": 5},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["tick_interval_ms", "lerp_delay_ms", "total_oneway_buffer_ms"],
        "properties": {"tick_interval_ms": {"type": "number"}, "lerp_delay_ms": {"type": "number"}, "total_oneway_buffer_ms": {"type": "number"}},
    },
})
def tickrate_interp_delay_ms(tickrate_hz: float, ping_ms: float, interp_ratio: int = 2) -> dict[str, Any]:
    """Calculate server tick period, client lerp window, and one-way netcode latency."""
    tick_ms = 1000.0 / tickrate_hz
    lerp_ms = tick_ms * interp_ratio
    total_oneway = (ping_ms / 2.0) + lerp_ms
    return {
        "tick_interval_ms": round(tick_ms, 3),
        "lerp_delay_ms": round(lerp_ms, 3),
        "total_oneway_buffer_ms": round(total_oneway, 3),
    }


@capability_tool({
    "tool_id": "gaming.library_saves.save_slot_checksum_compare",
    "name": "Game Save Payload SHA-256 Snapshot & Byte-Diff Comparator",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "library_saves",
    "description": "Hash two save-file payloads and report SHA-256 match, size delta, and first differing byte offset.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Save State Integrity Verification"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["slot_a_text", "slot_b_text"],
        "properties": {"slot_a_text": {"type": "string", "minLength": 1}, "slot_b_text": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["identical", "sha256_a", "sha256_b", "first_diff_offset"],
        "properties": {"identical": {"type": "boolean"}, "sha256_a": {"type": "string"}, "sha256_b": {"type": "string"}, "first_diff_offset": {"type": "integer"}},
    },
})
def save_slot_checksum_compare(slot_a_text: str, slot_b_text: str) -> dict[str, Any]:
    """Compare two serialized save payloads cleanly without filesystem side effects."""
    if not slot_a_text or not slot_b_text:
        raise ValueError("Save slot payloads must not be empty.")
    ba, bb = slot_a_text.encode("utf-8"), slot_b_text.encode("utf-8")
    ha = hashlib.sha256(ba).hexdigest()
    hb = hashlib.sha256(bb).hexdigest()
    first_diff = -1
    for i in range(min(len(ba), len(bb))):
        if ba[i] != bb[i]:
            first_diff = i
            break
    if first_diff == -1 and len(ba) != len(bb):
        first_diff = min(len(ba), len(bb))
    return {"identical": ha == hb, "sha256_a": ha, "sha256_b": hb, "size_delta_bytes": len(bb) - len(ba), "first_diff_offset": first_diff}


@capability_tool({
    "tool_id": "gaming.performance_telemetry.gpu_power_perf_per_watt",
    "name": "GPU FPS-per-Watt Thermal Efficiency Curve Calculator",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "performance_telemetry",
    "description": "Rank GPU power limit tuning points by FPS-per-watt and efficiency vs baseline TDP.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["GPU Undervolting & Power Limit Efficiency Analysis"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["samples"],
        "properties": {"samples": {"type": "array", "minItems": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["ranked", "most_efficient_label"],
        "properties": {"ranked": {"type": "array"}, "most_efficient_label": {"type": "string"}},
    },
})
def gpu_power_perf_per_watt(samples: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute FPS/Watt efficiency across GPU power profiles."""
    if not samples:
        raise ValueError("samples must be non-empty.")
    ranked: list[dict[str, Any]] = []
    for item in samples:
        if not isinstance(item, dict) or "label" not in item or "fps" not in item or "watts" not in item:
            raise ValueError("Each sample requires label, fps, watts.")
        watts = float(item["watts"])
        fps = float(item["fps"])
        if watts <= 0 or fps < 0:
            raise ValueError("watts must be > 0 and fps >= 0.")
        ranked.append({"label": str(item["label"]), "fps": fps, "watts": watts, "fps_per_watt": round(fps / watts, 4)})
    ranked.sort(key=lambda r: r["fps_per_watt"], reverse=True)
    return {"ranked": ranked, "most_efficient_label": ranked[0]["label"]}


@capability_tool({
    "tool_id": "gaming.performance_telemetry.aspect_ratio_fov_convert",
    "name": "Vertical/Horizontal FOV & Ultrawide Aspect Ratio Converter",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "performance_telemetry",
    "description": "Convert horizontal field-of-view (degrees) across arbitrary aspect ratios preserving Hor+ vertical FOV.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["3D Projection Hor+ Field of View Trigonometry"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["hfov_source_deg", "source_aspect", "target_aspect"],
        "properties": {
            "hfov_source_deg": {"type": "number", "minimum": 10.1, "maximum": 174.9},
            "source_aspect": {"type": "number", "minimum": 0.51},
            "target_aspect": {"type": "number", "minimum": 0.51},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["vfov_deg", "hfov_target_deg"],
        "properties": {"vfov_deg": {"type": "number"}, "hfov_target_deg": {"type": "number"}},
    },
})
def aspect_ratio_fov_convert(hfov_source_deg: float, source_aspect: float, target_aspect: float) -> dict[str, Any]:
    """Convert horizontal FOV across monitor aspect ratios using exact Hor+ projection."""
    if not (10.0 < hfov_source_deg < 175.0) or source_aspect <= 0.5 or target_aspect <= 0.5:
        raise ValueError("FOV must be in (10, 175) degrees and aspect ratios must be > 0.5.")
    vfov_rad = 2.0 * math.atan(math.tan(math.radians(hfov_source_deg) / 2.0) / source_aspect)
    hfov_target_rad = 2.0 * math.atan(math.tan(vfov_rad / 2.0) * target_aspect)
    return {"vfov_deg": round(math.degrees(vfov_rad), 3), "hfov_target_deg": round(math.degrees(hfov_target_rad), 3)}
