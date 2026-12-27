"""Phase 8 expanded verified capabilities for Gaming Utilities."""

from __future__ import annotations

import math
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "gaming.performance_telemetry.vram_frame_budget_split",
    "name": "GPU VRAM Framebuffer, OS Reserve & Texture Pool Partitioner",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "performance_telemetry",
    "description": "Compute available VRAM texture budget after OS reserve, swapchain buffers, and RT/geometry overhead.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Real-Time Rendering VRAM Budget Partitioning"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["total_vram_gb", "width_px", "height_px"],
        "properties": {
            "total_vram_gb": {"type": "number", "minimum": 2.0},
            "width_px": {"type": "integer", "minimum": 640},
            "height_px": {"type": "integer", "minimum": 480},
            "os_reserve_gb": {"type": "number", "minimum": 0.2},
            "geom_bvh_gb": {"type": "number", "minimum": 0.1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["framebuffer_mb", "texture_pool_gb", "fits_ultra_textures"],
        "properties": {"framebuffer_mb": {"type": "number"}, "texture_pool_gb": {"type": "number"}, "fits_ultra_textures": {"type": "boolean"}},
    },
})
def vram_frame_budget_split(
    total_vram_gb: float,
    width_px: int,
    height_px: int,
    os_reserve_gb: float = 1.0,
    geom_bvh_gb: float = 0.8,
) -> dict[str, Any]:
    """Partition GPU VRAM into buffers/geometry vs streaming texture pool."""
    # ~48 bytes/px across G-buffer + depth + swapchain + TAA history
    fb_mb = (width_px * height_px * 48.0) / (1024.0 * 1024.0)
    tex_gb = total_vram_gb - os_reserve_gb - geom_bvh_gb - (fb_mb / 1024.0)
    if tex_gb <= 0:
        raise ValueError("VRAM insufficient for base framebuffer + reserve.")
    return {"framebuffer_mb": round(fb_mb, 2), "texture_pool_gb": round(tex_gb, 3), "fits_ultra_textures": tex_gb >= 4.0}


@capability_tool({
    "tool_id": "gaming.performance_telemetry.latency_reflex_pct_gain",
    "name": "System Click-to-Photon Latency Delta & Percent Improvement Calculator",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "performance_telemetry",
    "description": "Compute exact ms delta and percentage responsiveness improvement from baseline vs low-latency frame-queue settings.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["NVIDIA Reflex / Anti-Lag End-to-End PC Latency Reduction"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["baseline_ms", "optimized_ms"],
        "properties": {"baseline_ms": {"type": "number", "minimum": 1.0}, "optimized_ms": {"type": "number", "minimum": 0.5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["saved_ms", "reduction_pct"],
        "properties": {"saved_ms": {"type": "number"}, "reduction_pct": {"type": "number"}},
    },
})
def latency_reflex_pct_gain(baseline_ms: float, optimized_ms: float) -> dict[str, Any]:
    """Compare end-to-end PC latency before and after queue optimization."""
    if optimized_ms > baseline_ms:
        raise ValueError("optimized_ms exceeds baseline_ms.")
    delta = baseline_ms - optimized_ms
    pct = (delta / baseline_ms) * 100.0
    return {"saved_ms": round(delta, 2), "reduction_pct": round(pct, 2)}


@capability_tool({
    "tool_id": "gaming.network_diagnostics.jitter_mos_voip_quality",
    "name": "Squad Voice/Relay E-Model R-Factor & MOS Quality Scorer",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "network_diagnostics",
    "description": "Compute ITU-T G.107 simplified E-Model R-factor and Mean Opinion Score (MOS 1.0-4.5) from ping, jitter, and packet loss %.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["ITU-T G.107 Simplified E-Model Voice R-Factor & MOS"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["one_way_latency_ms", "jitter_ms", "packet_loss_pct"],
        "properties": {
            "one_way_latency_ms": {"type": "number", "minimum": 0},
            "jitter_ms": {"type": "number", "minimum": 0},
            "packet_loss_pct": {"type": "number", "minimum": 0, "maximum": 100},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["r_factor", "mos_score", "voice_quality"],
        "properties": {"r_factor": {"type": "number"}, "mos_score": {"type": "number"}, "voice_quality": {"type": "string"}},
    },
})
def jitter_mos_voip_quality(
    one_way_latency_ms: float, jitter_ms: float, packet_loss_pct: float
) -> dict[str, Any]:
    """Evaluate squad voice call quality from latency, jitter, and loss."""
    eff_lat = one_way_latency_ms + jitter_ms * 2.0 + 10.0
    id_imp = 0.024 * eff_lat + (0.11 * max(0.0, eff_lat - 177.3))
    r_fac = max(0.0, min(100.0, 93.2 - id_imp - 2.5 * packet_loss_pct))
    mos = 1.0 + 0.035 * r_fac + 7e-6 * r_fac * (r_fac - 60.0) * (100.0 - r_fac)
    mos = max(1.0, min(4.5, mos))
    qual = "toll_grade" if mos >= 4.0 else ("acceptable" if mos >= 3.6 else "degraded")
    return {"r_factor": round(r_fac, 2), "mos_score": round(mos, 3), "voice_quality": qual}


@capability_tool({
    "tool_id": "gaming.library_saves.proton_prefix_manifest_scan",
    "name": "Cold Game Library Storage Reclamation Advisor",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "library_saves",
    "description": "Identify unplayed installed game entries older than stale_days and compute reclaimable disk GB without modifying files.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Dry-Run Game Library Disk Reclamation Ranking"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["games", "stale_days"],
        "properties": {
            "games": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["title", "size_gb", "days_since_played"]}},
            "stale_days": {"type": "integer", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["archive_candidates", "reclaimable_gb"],
        "properties": {"archive_candidates": {"type": "array"}, "reclaimable_gb": {"type": "number"}},
    },
})
def proton_prefix_manifest_scan(games: list[dict[str, Any]], stale_days: int) -> dict[str, Any]:
    """Rank unplayed large titles for storage cleanup read-only."""
    cands = sorted(
        (g for g in games if int(g["days_since_played"]) >= stale_days),
        key=lambda x: float(x["size_gb"]),
        reverse=True,
    )
    tot = sum(float(g["size_gb"]) for g in cands)
    return {"archive_candidates": [str(g["title"]) for g in cands], "reclaimable_gb": round(tot, 2)}
