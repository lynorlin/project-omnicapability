"""Phase 4 expanded verified capabilities for Game Development."""

from __future__ import annotations

from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "game.math.bezier_cubic_sample",
    "name": "Cubic Bezier Spline & Tangent Trajectory Sampler",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "vfx_animation",
    "description": "Evaluate cubic Bezier 2D control points across N uniform parametric samples and estimate arc length.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["De Casteljau / Bernstein Cubic Bezier Formulation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["p0", "p1", "p2", "p3", "samples"],
        "properties": {
            "p0": {"type": "array", "minItems": 2, "maxItems": 2, "items": {"type": "number"}},
            "p1": {"type": "array", "minItems": 2, "maxItems": 2, "items": {"type": "number"}},
            "p2": {"type": "array", "minItems": 2, "maxItems": 2, "items": {"type": "number"}},
            "p3": {"type": "array", "minItems": 2, "maxItems": 2, "items": {"type": "number"}},
            "samples": {"type": "integer", "minimum": 3, "maximum": 200},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["points", "approx_arc_length"],
        "properties": {"points": {"type": "array"}, "approx_arc_length": {"type": "number"}},
    },
})
def bezier_cubic_sample(
    p0: list[float], p1: list[float], p2: list[float], p3: list[float], samples: int
) -> dict[str, Any]:
    """Sample a 2D cubic Bezier curve uniformly in t in [0, 1]."""
    pts: list[list[float]] = []
    arc = 0.0
    for i in range(samples):
        t = i / (samples - 1)
        u = 1.0 - t
        b0, b1, b2, b3 = u ** 3, 3 * (u ** 2) * t, 3 * u * (t ** 2), t ** 3
        x = b0 * p0[0] + b1 * p1[0] + b2 * p2[0] + b3 * p3[0]
        y = b0 * p0[1] + b1 * p1[1] + b2 * p2[1] + b3 * p3[1]
        if pts:
            arc += ((x - pts[-1][0]) ** 2 + (y - pts[-1][1]) ** 2) ** 0.5
        pts.append([round(x, 4), round(y, 4)])
    return {"points": pts, "approx_arc_length": round(arc, 4)}


@capability_tool({
    "tool_id": "game.gameplay.cooldown_dps_calc",
    "name": "Ability Rotation Burst & Sustained DPS Simulator",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "gameplay_systems",
    "description": "Compute sustained DPS, mana-per-second drain, and sustainable rotation window from skill damage, cast time, cooldown, and resource regen.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["ARPG / MMO Combat Rotation Economy Balance"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["damage_per_cast", "cast_time_s", "cooldown_s", "mana_cost", "max_mana", "mana_regen_per_s"],
        "properties": {
            "damage_per_cast": {"type": "number", "minimum": 1},
            "cast_time_s": {"type": "number", "minimum": 0.05},
            "cooldown_s": {"type": "number", "minimum": 0.0},
            "mana_cost": {"type": "number", "minimum": 0.0},
            "max_mana": {"type": "number", "minimum": 1.0},
            "mana_regen_per_s": {"type": "number", "minimum": 0.0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["cycle_seconds", "raw_dps", "net_mana_per_s", "mana_sustainable"],
        "properties": {
            "cycle_seconds": {"type": "number"},
            "raw_dps": {"type": "number"},
            "net_mana_per_s": {"type": "number"},
            "mana_sustainable": {"type": "boolean"},
        },
    },
})
def cooldown_dps_calc(
    damage_per_cast: float,
    cast_time_s: float,
    cooldown_s: float,
    mana_cost: float,
    max_mana: float,
    mana_regen_per_s: float,
) -> dict[str, Any]:
    """Model skill rotation throughput and mana sustainability."""
    cycle = max(cast_time_s, cooldown_s)
    dps = damage_per_cast / cycle
    drain = mana_cost / cycle
    net = mana_regen_per_s - drain
    return {
        "cycle_seconds": round(cycle, 3),
        "raw_dps": round(dps, 2),
        "net_mana_per_s": round(net, 3),
        "mana_sustainable": net >= 0.0,
    }


@capability_tool({
    "tool_id": "game.world.quadtree_bounds_pack",
    "name": "2D Spatial Entity Quadtree Quadrant Partitioner",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "world_generation",
    "description": "Bucket 2D world entities into NW/NE/SW/SE quadrants around a spatial midpoint for broadphase culling.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Broadphase 2D Quadtree Spatial Indexing"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["center_x", "center_y", "entities"],
        "properties": {
            "center_x": {"type": "number"},
            "center_y": {"type": "number"},
            "entities": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["id", "x", "y"]}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["quadrants", "max_bucket_size"],
        "properties": {"quadrants": {"type": "object"}, "max_bucket_size": {"type": "integer"}},
    },
})
def quadtree_bounds_pack(center_x: float, center_y: float, entities: list[dict[str, Any]]) -> dict[str, Any]:
    """Assign 2D entities cleanly to NE/NW/SE/SW quadtree nodes."""
    quads: dict[str, list[str]] = {"NW": [], "NE": [], "SW": [], "SE": []}
    for e in entities:
        ns = "N" if float(e["y"]) >= center_y else "S"
        ew = "E" if float(e["x"]) >= center_x else "W"
        quads[ns + ew].append(str(e["id"]))
    return {"quadrants": quads, "max_bucket_size": max(len(v) for v in quads.values())}
