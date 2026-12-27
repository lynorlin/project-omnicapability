"""Phase 11 expanded verified capabilities for Game Development."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "game.world_generation.cellular_automata_cave_step",
    "name": "2D Procedural Cave Cellular Automata Smoothing Pass",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "world_generation",
    "description": "Apply one B5678/S45678 8-neighbor cellular automata wall-smoothing generation to a 2D binary dungeon grid.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Procedural Roguelike Cave Cellular Automata"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["grid"],
        "properties": {"grid": {"type": "array", "minItems": 3}},
    },
    "output_schema": {
        "type": "object",
        "required": ["next_grid", "wall_ratio"],
        "properties": {"next_grid": {"type": "array"}, "wall_ratio": {"type": "number"}},
    },
})
def cellular_automata_cave_step(grid: list[list[int]]) -> dict[str, Any]:
    """Run one 4-5 cellular automata cave smoothing iteration keeping boundary walls intact."""
    rows = len(grid)
    if rows < 3 or len(grid[0]) < 3:
        raise ValueError("grid must be at least 3x3.")
    cols = len(grid[0])
    out = [[1] * cols for _ in range(rows)]
    walls = 0
    for r in range(rows):
        for c in range(cols):
            if r == 0 or c == 0 or r == rows - 1 or c == cols - 1:
                out[r][c] = 1
            else:
                nbrs = sum(
                    1 if grid[r + dr][c + dc] else 0
                    for dr in (-1, 0, 1)
                    for dc in (-1, 0, 1)
                    if not (dr == 0 and dc == 0)
                )
                out[r][c] = 1 if (nbrs >= 5 or (grid[r][c] == 1 and nbrs >= 4)) else 0
            walls += out[r][c]
    return {"next_grid": out, "wall_ratio": round(walls / (rows * cols), 4)}


@capability_tool({
    "tool_id": "game.vfx_animation.particle_overdraw_budget",
    "name": "GPU VFX Particle Quad Overdraw Pixel Fill-Rate Budgeter",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "vfx_animation",
    "description": "Compute simultaneous particle billboard fill-rate MPix/sec and screen overdraw multiple at target FPS.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Real-Time VFX Particle Fillrate & Overdraw Optimization"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["active_particles", "quad_size_px", "screen_w", "screen_h", "target_fps"],
        "properties": {
            "active_particles": {"type": "integer", "minimum": 1},
            "quad_size_px": {"type": "number", "exclusiveMinimum": 0},
            "screen_w": {"type": "integer", "minimum": 320},
            "screen_h": {"type": "integer", "minimum": 240},
            "target_fps": {"type": "number", "exclusiveMinimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["screen_overdraw_x", "mpix_per_second", "high_overdraw_risk"],
        "properties": {"screen_overdraw_x": {"type": "number"}, "mpix_per_second": {"type": "number"}, "high_overdraw_risk": {"type": "boolean"}},
    },
})
def particle_overdraw_budget(
    active_particles: int,
    quad_size_px: float,
    screen_w: int,
    screen_h: int,
    target_fps: float,
) -> dict[str, Any]:
    """Calculate VFX billboard overdraw ratio and fillrate demand."""
    quad_area = quad_size_px * quad_size_px
    total_px_frame = active_particles * quad_area
    overdraw = total_px_frame / (screen_w * screen_h)
    mpix_s = (total_px_frame * target_fps) / 1e6
    return {"screen_overdraw_x": round(overdraw, 3), "mpix_per_second": round(mpix_s, 2), "high_overdraw_risk": overdraw > 4.0}


@capability_tool({
    "tool_id": "game.multiplayer_infra.interest_management_aoi_grid",
    "name": "Spatial Hash Grid Area-of-Interest Replication Pair Filter",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "multiplayer_infra",
    "description": "Compute nearby entity pairs within Area-of-Interest replication radius vs naive N^2 broadcast pairs.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Multiplayer Spatial Grid Interest Management"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["entities", "radius"],
        "properties": {
            "entities": {"type": "array", "minItems": 2, "items": {"type": "object", "required": ["id", "x", "y"]}},
            "radius": {"type": "number", "exclusiveMinimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["nearby_pairs", "naive_pairs", "bandwidth_saved_pct"],
        "properties": {"nearby_pairs": {"type": "integer"}, "naive_pairs": {"type": "integer"}, "bandwidth_saved_pct": {"type": "number"}},
    },
})
def interest_management_aoi_grid(entities: list[dict[str, Any]], radius: float) -> dict[str, Any]:
    """Filter multiplayer entity pairs using a uniform spatial grid of cell size = radius."""
    if len(entities) < 2:
        raise ValueError("Need at least 2 entities.")
    buckets: dict[tuple[int, int], list[tuple[str, float, float]]] = defaultdict(list)
    pts: list[tuple[str, float, float]] = []
    for ent in entities:
        eid, x, y = str(ent["id"]), float(ent["x"]), float(ent["y"])
        buckets[(int(x // radius), int(y // radius))].append((eid, x, y))
        pts.append((eid, x, y))
    r2 = radius * radius
    pairs: set[tuple[str, str]] = set()
    for eid, x, y in pts:
        cx, cy = int(x // radius), int(y // radius)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for oid, ox, oy in buckets[(cx + dx, cy + dy)]:
                    if eid < oid and ((x - ox) ** 2 + (y - oy) ** 2) <= r2:
                        pairs.add((eid, oid))
    naive = len(pts) * (len(pts) - 1) // 2
    saved = (1.0 - (len(pairs) / max(1, naive))) * 100.0
    return {"nearby_pairs": len(pairs), "naive_pairs": naive, "bandwidth_saved_pct": round(saved, 2)}


@capability_tool({
    "tool_id": "game.gameplay_systems.cooldown_haste_cdr_scaling",
    "name": "Ability Haste Rating to Effective CDR & Cast Rate Converter",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "gameplay_systems",
    "description": "Convert linear Ability Haste stat into diminishing Cooldown Reduction %, effective cooldown seconds, and casts/minute.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Linear Ability Haste Cooldown Reduction Curve (100 / (100 + H))"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["base_cooldown_s", "ability_haste"],
        "properties": {"base_cooldown_s": {"type": "number", "exclusiveMinimum": 0}, "ability_haste": {"type": "number", "minimum": 0}},
    },
    "output_schema": {
        "type": "object",
        "required": ["effective_cooldown_s", "equivalent_cdr_pct", "casts_per_minute"],
        "properties": {"effective_cooldown_s": {"type": "number"}, "equivalent_cdr_pct": {"type": "number"}, "casts_per_minute": {"type": "number"}},
    },
})
def cooldown_haste_cdr_scaling(base_cooldown_s: float, ability_haste: float) -> dict[str, Any]:
    """Compute effective cooldown and linear cast-rate scaling from Ability Haste."""
    eff_cd = base_cooldown_s * (100.0 / (100.0 + ability_haste))
    cdr_pct = (1.0 - (100.0 / (100.0 + ability_haste))) * 100.0
    return {
        "effective_cooldown_s": round(eff_cd, 4),
        "equivalent_cdr_pct": round(cdr_pct, 2),
        "casts_per_minute": round(60.0 / eff_cd, 3),
    }


@capability_tool({
    "tool_id": "game.roblox_tools.roblox_remoteevent_payload_size",
    "name": "Roblox RemoteEvent Packet Wire Size & Replication Quota Estimator",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "roblox_tools",
    "description": "Estimate serialized Roblox RemoteEvent JSON/Variant packet bytes and Kbps load against 50 KB/s soft limits.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Roblox Network Replication 50 KB/s Send Limit"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["payload_bytes", "fires_per_sec", "recipient_count"],
        "properties": {
            "payload_bytes": {"type": "integer", "minimum": 1},
            "fires_per_sec": {"type": "number", "exclusiveMinimum": 0},
            "recipient_count": {"type": "integer", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["per_client_kbps", "total_server_kbps", "exceeds_50kb_soft_limit"],
        "properties": {"per_client_kbps": {"type": "number"}, "total_server_kbps": {"type": "number"}, "exceeds_50kb_soft_limit": {"type": "boolean"}},
    },
})
def roblox_remoteevent_payload_size(payload_bytes: int, fires_per_sec: float, recipient_count: int) -> dict[str, Any]:
    """Estimate per-client and total server KB/s for RemoteEvent frequency."""
    wire_bytes = payload_bytes + 9
    per_client_kb_s = (wire_bytes * fires_per_sec) / 1024.0
    total_kb_s = per_client_kb_s * recipient_count
    return {
        "per_client_kbps": round(per_client_kb_s, 3),
        "total_server_kbps": round(total_kb_s, 3),
        "exceeds_50kb_soft_limit": per_client_kb_s > 50.0,
    }
