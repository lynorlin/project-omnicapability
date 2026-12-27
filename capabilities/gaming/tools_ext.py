"""Gaming Utilities Phase 2 capabilities (VRR cap, VRAM textures, save diff, FOV aspect, polling rate)."""

from __future__ import annotations

import hashlib
import math
import statistics
from pathlib import Path
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "gaming.display.refresh_vrr_window",
    "name": "Monitor VRR & Frame-Cap Calculator",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "performance_telemetry",
    "description": "Compute optimal VRR (G-Sync/FreeSync) frame-rate cap, frame-time target ms, and VRR range boundaries from display Hz.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Blur Busters G-Sync / VRR Optimal Settings"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["max_refresh_hz"],
        "properties": {
            "max_refresh_hz": {"type": "number", "minimum": 60, "maximum": 600},
            "min_vrr_hz": {"type": "number", "minimum": 24, "maximum": 120},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["recommended_fps_cap", "cap_frametime_ms", "native_frametime_ms"],
        "properties": {
            "recommended_fps_cap": {"type": "integer"},
            "cap_frametime_ms": {"type": "number"},
            "native_frametime_ms": {"type": "number"},
        },
    },
})
def refresh_vrr_window(max_refresh_hz: float, min_vrr_hz: float = 48.0) -> dict[str, Any]:
    cap = max(int(min_vrr_hz), int(round(max_refresh_hz - 3)))
    return {
        "recommended_fps_cap": cap,
        "cap_frametime_ms": round(1000.0 / cap, 3),
        "native_frametime_ms": round(1000.0 / max_refresh_hz, 3),
    }


@capability_tool({
    "tool_id": "gaming.perf.vram_texture_budget",
    "name": "Game Texture VRAM Footprint Estimator",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "performance_telemetry",
    "description": "Estimate total mipmapped GPU VRAM usage in MB for texture batches across RGBA8, BC7/DXT5, and BC1 compression.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Block Compression BC1/BC7 & Mipmap 1.333x overhead"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["width", "height", "count", "format"],
        "properties": {
            "width": {"type": "integer", "minimum": 64},
            "height": {"type": "integer", "minimum": 64},
            "count": {"type": "integer", "minimum": 1},
            "format": {"type": "string", "enum": ["rgba8", "bc7", "bc1"]},
            "include_mipmaps": {"type": "boolean"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["total_vram_mb", "bytes_per_pixel"],
        "properties": {"total_vram_mb": {"type": "number"}, "bytes_per_pixel": {"type": "number"}},
    },
})
def vram_texture_budget(
    width: int, height: int, count: int, format: str, include_mipmaps: bool = True
) -> dict[str, Any]:
    bpp = {"rgba8": 4.0, "bc7": 1.0, "bc1": 0.5}[format]
    mip_mult = (4.0 / 3.0) if include_mipmaps else 1.0
    total_bytes = width * height * bpp * mip_mult * count
    return {"total_vram_mb": round(total_bytes / (1024 ** 2), 3), "bytes_per_pixel": bpp}


@capability_tool({
    "tool_id": "gaming.storage.save_manifest_diff",
    "name": "Game Save Directory Backup Manifest Differ",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "library_saves",
    "description": "Compare two local save directories via SHA-256 hashes to report modified, new, and deleted save files.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Deterministic save-file manifest verification"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["baseline_dir", "current_dir"],
        "properties": {"baseline_dir": {"type": "string"}, "current_dir": {"type": "string"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["added", "removed", "modified"],
        "properties": {"added": {"type": "array"}, "removed": {"type": "array"}, "modified": {"type": "array"}},
    },
})
def save_manifest_diff(baseline_dir: str, current_dir: str) -> dict[str, Any]:
    if not baseline_dir.strip() or not current_dir.strip():
        raise ValueError("baseline_dir and current_dir must not be blank.")

    def scan(root: Path) -> dict[str, str]:
        return {
            p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob("*"))
            if p.is_file()
        }

    b_map = scan(Path(baseline_dir).resolve())
    c_map = scan(Path(current_dir).resolve())
    added = sorted(set(c_map) - set(b_map))
    removed = sorted(set(b_map) - set(c_map))
    modified = sorted(k for k in (set(b_map) & set(c_map)) if b_map[k] != c_map[k])
    return {"added": added, "removed": removed, "modified": modified}


@capability_tool({
    "tool_id": "gaming.display.fov_aspect_convert",
    "name": "Horizontal <-> Vertical Game FOV Converter",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "performance_telemetry",
    "description": "Convert Horizontal Field of View (HFOV) to Vertical FOV (VFOV) and 21:9 ultrawide equivalent using exact trigonometry.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Hor+ FOV aspect ratio projection math"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["hfov_deg", "aspect_w", "aspect_h"],
        "properties": {
            "hfov_deg": {"type": "number", "exclusiveMinimum": 10, "maximum": 170},
            "aspect_w": {"type": "number", "exclusiveMinimum": 0},
            "aspect_h": {"type": "number", "exclusiveMinimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["vfov_deg", "ultrawide_21_9_hfov_deg"],
        "properties": {"vfov_deg": {"type": "number"}, "ultrawide_21_9_hfov_deg": {"type": "number"}},
    },
})
def fov_aspect_convert(hfov_deg: float, aspect_w: float = 16.0, aspect_h: float = 9.0) -> dict[str, Any]:
    aspect = aspect_w / aspect_h
    vfov_rad = 2.0 * math.atan(math.tan(math.radians(hfov_deg) / 2.0) / aspect)
    uw_rad = 2.0 * math.atan(math.tan(vfov_rad / 2.0) * (21.0 / 9.0))
    return {"vfov_deg": round(math.degrees(vfov_rad), 3), "ultrawide_21_9_hfov_deg": round(math.degrees(uw_rad), 3)}


@capability_tool({
    "tool_id": "gaming.input.polling_rate_jitter",
    "name": "Mouse/Controller Polling Rate & Jitter Analyzer",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "network_diagnostics",
    "description": "Compute effective USB polling frequency (Hz) and interval standard deviation from microsecond inter-event deltas.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["HID USB polling interval analysis"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["intervals_us"],
        "properties": {
            "intervals_us": {"type": "array", "items": {"type": "number", "exclusiveMinimum": 0}, "minItems": 2}
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["effective_hz", "mean_interval_us", "jitter_stdev_us"],
        "properties": {
            "effective_hz": {"type": "number"},
            "mean_interval_us": {"type": "number"},
            "jitter_stdev_us": {"type": "number"},
        },
    },
})
def polling_rate_jitter(intervals_us: list[float]) -> dict[str, Any]:
    mean_us = statistics.mean(intervals_us)
    sd = statistics.stdev(intervals_us)
    return {
        "effective_hz": round(1_000_000.0 / mean_us, 2),
        "mean_interval_us": round(mean_us, 2),
        "jitter_stdev_us": round(sd, 2),
    }
