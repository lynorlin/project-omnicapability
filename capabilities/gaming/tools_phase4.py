"""Phase 4 expanded verified capabilities for Gaming Utilities."""

from __future__ import annotations

from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "gaming.display.input_to_photon_budget",
    "name": "End-to-End Click-to-Photon Latency Breakdown Calculator",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "telemetry_perf",
    "description": "Sum average mouse poll delay, simulation/render queue frames, and display refresh scanout into total system latency ms.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["NVIDIA Reflex Click-to-Photon Latency Model"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["mouse_poll_hz", "fps", "render_queue_frames", "monitor_hz"],
        "properties": {
            "mouse_poll_hz": {"type": "number", "minimum": 125},
            "fps": {"type": "number", "minimum": 15},
            "render_queue_frames": {"type": "number", "minimum": 0},
            "monitor_hz": {"type": "number", "minimum": 30},
            "display_processing_ms": {"type": "number", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["total_latency_ms", "frame_pipeline_ms", "display_scanout_ms"],
        "properties": {"total_latency_ms": {"type": "number"}, "frame_pipeline_ms": {"type": "number"}, "display_scanout_ms": {"type": "number"}},
    },
})
def input_to_photon_budget(
    mouse_poll_hz: float,
    fps: float,
    render_queue_frames: float,
    monitor_hz: float,
    display_processing_ms: float = 2.0,
) -> dict[str, Any]:
    """Model complete input-to-photon system latency pipeline in milliseconds."""
    poll_avg = 500.0 / mouse_poll_hz
    frame_ms = (1000.0 / fps) * (1.0 + render_queue_frames)
    scanout_avg = (500.0 / monitor_hz) + display_processing_ms
    total = poll_avg + frame_ms + scanout_avg
    return {
        "total_latency_ms": round(total, 2),
        "frame_pipeline_ms": round(frame_ms, 2),
        "display_scanout_ms": round(scanout_avg, 2),
    }


@capability_tool({
    "tool_id": "gaming.perf.thermal_throttle_detect",
    "name": "CPU/GPU Thermal Throttle Correlation Detector",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "hardware_bench",
    "description": "Detect simultaneous high-temperature threshold exceedance (>=tj_limit_c) coupled with clock frequency drops.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Hardware Telemetry Thermal Throttle Detection"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["temps_c", "clocks_mhz", "throttle_temp_c"],
        "properties": {
            "temps_c": {"type": "array", "minItems": 3, "items": {"type": "number"}},
            "clocks_mhz": {"type": "array", "minItems": 3, "items": {"type": "number"}},
            "throttle_temp_c": {"type": "number", "minimum": 60},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["throttled_samples", "peak_temp_c", "throttling_detected"],
        "properties": {"throttled_samples": {"type": "integer"}, "peak_temp_c": {"type": "number"}, "throttling_detected": {"type": "boolean"}},
    },
})
def thermal_throttle_detect(temps_c: list[float], clocks_mhz: list[float], throttle_temp_c: float) -> dict[str, Any]:
    """Identify samples experiencing thermal clock throttling."""
    if len(temps_c) != len(clocks_mhz):
        raise ValueError("temps_c and clocks_mhz must share equal length.")
    baseline_clk = max(clocks_mhz) * 0.90
    throttled = sum(1 for t, c in zip(temps_c, clocks_mhz) if t >= throttle_temp_c and c < baseline_clk)
    return {"throttled_samples": throttled, "peak_temp_c": round(max(temps_c), 2), "throttling_detected": throttled > 0}


@capability_tool({
    "tool_id": "gaming.mod.load_order_conflicts",
    "name": "Game Mod Load-Order Override & Dependency Checker",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "library_saves",
    "description": "Detect missing parent mod dependencies and asset path override collisions across ordered mod manifests.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Mod Manager Load Order Dependency & Override Audit"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["mods"],
        "properties": {
            "mods": {
                "type": "array",
                "minItems": 1,
                "items": {"type": "object", "required": ["id"]},
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["missing_dependencies", "file_conflicts", "clean"],
        "properties": {"missing_dependencies": {"type": "array"}, "file_conflicts": {"type": "array"}, "clean": {"type": "boolean"}},
    },
})
def load_order_conflicts(mods: list[dict[str, Any]]) -> dict[str, Any]:
    """Audit mod load order for missing masters or colliding asset files."""
    loaded_before: set[str] = set()
    file_owners: dict[str, str] = {}
    missing_deps: list[str] = []
    conflicts: list[str] = []
    for mod in mods:
        mid = str(mod["id"])
        for req in mod.get("requires", []):
            if req not in loaded_before:
                missing_deps.append(f"{mid} requires unloaded '{req}'")
        for f in mod.get("files", []):
            if f in file_owners:
                conflicts.append(f"{f}: '{file_owners[f]}' overridden by '{mid}'")
            file_owners[f] = mid
        loaded_before.add(mid)
    return {"missing_dependencies": missing_deps, "file_conflicts": conflicts, "clean": not missing_deps and not conflicts}
