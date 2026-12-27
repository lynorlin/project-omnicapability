"""Phase 5 expanded verified capabilities for Gaming Utilities."""

from __future__ import annotations

from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "gaming.display.motion_blur_persistence",
    "name": "Sample-and-Hold Display MPRT Motion Blur Estimator",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "telemetry_perf",
    "description": "Calculate perceived motion-blur pixel smear at a given horizontal pan speed (px/sec) and display persistence ms.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Blur Busters MPRT Sample-and-Hold Motion Blur Formula"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["refresh_hz", "pan_pixels_per_sec"],
        "properties": {
            "refresh_hz": {"type": "number", "minimum": 30},
            "pan_pixels_per_sec": {"type": "number", "minimum": 1},
            "strobe_duty_cycle": {"type": "number", "minimum": 0.05, "maximum": 1.0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["persistence_ms", "blur_smear_pixels"],
        "properties": {"persistence_ms": {"type": "number"}, "blur_smear_pixels": {"type": "number"}},
    },
})
def motion_blur_persistence(
    refresh_hz: float, pan_pixels_per_sec: float, strobe_duty_cycle: float = 1.0
) -> dict[str, Any]:
    """Compute MPRT display persistence blur width in pixels."""
    mprt_ms = (1000.0 / refresh_hz) * strobe_duty_cycle
    smear_px = pan_pixels_per_sec * (mprt_ms / 1000.0)
    return {"persistence_ms": round(mprt_ms, 3), "blur_smear_pixels": round(smear_px, 2)}


@capability_tool({
    "tool_id": "gaming.perf.dlss_upscale_ratio",
    "name": "Spatial/Temporal Upscaler Render Resolution Calculator",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "hardware_bench",
    "description": "Calculate internal render width/height and shading pixel savings across Quality/Balanced/Performance upscale presets.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["FSR / DLSS / XeSS Preset Scaling Ratios"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["output_width", "output_height", "preset"],
        "properties": {
            "output_width": {"type": "integer", "minimum": 640},
            "output_height": {"type": "integer", "minimum": 360},
            "preset": {"type": "string", "enum": ["quality", "balanced", "performance", "ultra_performance"]},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["render_width", "render_height", "pixel_reduction_pct"],
        "properties": {"render_width": {"type": "integer"}, "render_height": {"type": "integer"}, "pixel_reduction_pct": {"type": "number"}},
    },
})
def dlss_upscale_ratio(output_width: int, output_height: int, preset: str) -> dict[str, Any]:
    """Calculate internal render dimensions and shading load reduction."""
    factors = {"quality": 1.5, "balanced": 1.7, "performance": 2.0, "ultra_performance": 3.0}
    f = factors[preset]
    rw, rh = round(output_width / f), round(output_height / f)
    saved = (1.0 - (rw * rh) / (output_width * output_height)) * 100.0
    return {"render_width": rw, "render_height": rh, "pixel_reduction_pct": round(saved, 2)}


@capability_tool({
    "tool_id": "gaming.network.tick_interpolation_window",
    "name": "Netcode Snapshot Interpolation Buffer Sizer",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "network_diag",
    "description": "Compute safe client snapshot interpolation delay ms (cl_interp style) from server tickrate Hz and observed jitter.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Source / Overwatch Snapshot Interpolation Netcode"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["server_tick_hz", "jitter_ms"],
        "properties": {
            "server_tick_hz": {"type": "number", "minimum": 10},
            "jitter_ms": {"type": "number", "minimum": 0},
            "safety_ticks": {"type": "number", "minimum": 1.0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["tick_interval_ms", "recommended_interp_ms"],
        "properties": {"tick_interval_ms": {"type": "number"}, "recommended_interp_ms": {"type": "number"}},
    },
})
def tick_interpolation_window(server_tick_hz: float, jitter_ms: float, safety_ticks: float = 2.0) -> dict[str, Any]:
    """Calculate safe multiplayer client interpolation buffer."""
    tick_ms = 1000.0 / server_tick_hz
    interp = tick_ms * safety_ticks + 2.0 * jitter_ms
    return {"tick_interval_ms": round(tick_ms, 2), "recommended_interp_ms": round(interp, 2)}
