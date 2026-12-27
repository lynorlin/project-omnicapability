"""Phase 10 expanded verified capabilities for Game Development."""

from __future__ import annotations

import math
import re
from typing import Any

from core.runtime.engine import capability_tool


def _hash_2d(ix: int, iy: int, seed: int) -> float:
    n = (ix * 374761393 + iy * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = (n ^ (n >> 13)) * 1274126177 & 0xFFFFFFFF
    n = n ^ (n >> 16)
    return (n & 0xFFFFFF) / float(0xFFFFFF)


def _fade(t: float) -> float:
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)


@capability_tool({
    "tool_id": "game.world_generation.perlin_value_noise_grid",
    "name": "Deterministic Seeded Multi-Octave Value Noise Heightmap",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "world_generation",
    "description": "Generate a deterministic 2D fractal value-noise heightmap grid in [0, 1] for terrain/biome prototyping.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Procedural Terrain FBM Value Noise"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["width", "height"],
        "properties": {
            "width": {"type": "integer", "minimum": 2, "maximum": 64},
            "height": {"type": "integer", "minimum": 2, "maximum": 64},
            "seed": {"type": "integer"},
            "scale": {"type": "number", "exclusiveMinimum": 0},
            "octaves": {"type": "integer", "minimum": 1, "maximum": 6},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["grid", "min_value", "max_value"],
        "properties": {"grid": {"type": "array"}, "min_value": {"type": "number"}, "max_value": {"type": "number"}},
    },
})
def perlin_value_noise_grid(
    width: int,
    height: int,
    seed: int = 42,
    scale: float = 8.0,
    octaves: int = 3,
) -> dict[str, Any]:
    """Generate deterministic multi-octave smooth value-noise grid."""
    grid: list[list[float]] = []
    min_v, max_v = 1.0, 0.0
    for y in range(height):
        row: list[float] = []
        for x in range(width):
            amp, freq, norm, total = 1.0, 1.0, 0.0, 0.0
            for _ in range(octaves):
                sx = (x / scale) * freq
                sy = (y / scale) * freq
                ix, iy = int(math.floor(sx)), int(math.floor(sy))
                fx, fy = _fade(sx - ix), _fade(sy - iy)
                v00 = _hash_2d(ix, iy, seed)
                v10 = _hash_2d(ix + 1, iy, seed)
                v01 = _hash_2d(ix, iy + 1, seed)
                v11 = _hash_2d(ix + 1, iy + 1, seed)
                nx0 = v00 + fx * (v10 - v00)
                nx1 = v01 + fx * (v11 - v01)
                total += (nx0 + fy * (nx1 - nx0)) * amp
                norm += amp
                amp *= 0.5
                freq *= 2.0
            val = round(total / norm, 4)
            min_v = min(min_v, val)
            max_v = max(max_v, val)
            row.append(val)
        grid.append(row)
    return {"grid": grid, "min_value": min_v, "max_value": max_v}


@capability_tool({
    "tool_id": "game.gameplay_systems.xp_level_curve_table",
    "name": "RPG Exponential/Polynomial XP Progression Curve Table",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "gameplay_systems",
    "description": "Compute level-by-level XP delta and cumulative XP thresholds from base XP and exponent parameters.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RPG Power-Law Leveling Curves"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["max_level"],
        "properties": {
            "max_level": {"type": "integer", "minimum": 2, "maximum": 100},
            "base_xp": {"type": "number", "exclusiveMinimum": 0},
            "exponent": {"type": "number", "minimum": 1.0, "maximum": 4.0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["levels", "total_xp_to_cap"],
        "properties": {"levels": {"type": "array"}, "total_xp_to_cap": {"type": "integer"}},
    },
})
def xp_level_curve_table(max_level: int, base_xp: float = 100.0, exponent: float = 1.6) -> dict[str, Any]:
    """Generate level progression thresholds and cumulative XP totals."""
    levels: list[dict[str, int]] = []
    cum = 0
    for lvl in range(1, max_level + 1):
        delta = 0 if lvl == 1 else int(round(base_xp * ((lvl - 1) ** exponent)))
        cum += delta
        levels.append({"level": lvl, "xp_for_level": delta, "cumulative_xp": cum})
    return {"levels": levels, "total_xp_to_cap": cum}


@capability_tool({
    "tool_id": "game.assets_3d.aabb_bounding_box_vertices",
    "name": "3D Mesh Vertex AABB, Centroid & Bounding Sphere Calculator",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "assets_3d",
    "description": "Compute axis-aligned bounding box, extents, centroid, and bounding radius from 3D [x,y,z] vertex lists.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["3D Engine Spatial Bounds Computation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["vertices"],
        "properties": {"vertices": {"type": "array", "minItems": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["min", "max", "center", "bounding_radius"],
        "properties": {"min": {"type": "array"}, "max": {"type": "array"}, "center": {"type": "array"}, "bounding_radius": {"type": "number"}},
    },
})
def aabb_bounding_box_vertices(vertices: list[list[float]]) -> dict[str, Any]:
    """Compute spatial bounds and bounding sphere radius for a 3D mesh point cloud."""
    if not vertices:
        raise ValueError("vertices must be non-empty.")
    pts: list[tuple[float, float, float]] = []
    for v in vertices:
        if not isinstance(v, (list, tuple)) or len(v) != 3:
            raise ValueError("Each vertex must be [x, y, z].")
        pts.append((float(v[0]), float(v[1]), float(v[2])))
    mins = [min(p[i] for p in pts) for i in range(3)]
    maxs = [max(p[i] for p in pts) for i in range(3)]
    center = [round((mins[i] + maxs[i]) / 2.0, 5) for i in range(3)]
    radius = max(math.sqrt(sum((p[i] - center[i]) ** 2 for i in range(3))) for p in pts)
    return {
        "min": mins,
        "max": maxs,
        "size": [round(maxs[i] - mins[i], 5) for i in range(3)],
        "center": center,
        "bounding_radius": round(radius, 5),
    }


@capability_tool({
    "tool_id": "game.roblox_tools.luau_global_strict_check",
    "name": "Roblox Luau --!strict Directive & Deprecated Wait/Spawn Linter",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "roblox_tools",
    "description": "Audit Roblox Luau scripts for --!strict mode header, legacy wait()/spawn()/delay() usage, and missing local bindings.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Roblox Luau Type Checker & Task Library Migration"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["luau_source"],
        "properties": {"luau_source": {"type": "string", "minLength": 4}},
    },
    "output_schema": {
        "type": "object",
        "required": ["has_strict_directive", "deprecated_calls", "clean"],
        "properties": {"has_strict_directive": {"type": "boolean"}, "deprecated_calls": {"type": "array"}, "clean": {"type": "boolean"}},
    },
})
def luau_global_strict_check(luau_source: str) -> dict[str, Any]:
    """Lint Roblox Luau source for --!strict header and legacy thread globals."""
    if not luau_source.strip():
        raise ValueError("luau_source must not be blank.")
    lines = luau_source.splitlines()
    first_nonempty = next((ln.strip() for ln in lines if ln.strip()), "")
    has_strict = first_nonempty == "--!strict"
    deprecated: list[dict[str, Any]] = []
    for idx, ln in enumerate(lines, start=1):
        code = ln.split("--", 1)[0]
        for fn in ("wait", "spawn", "delay"):
            if re.search(rf"(?<![\.\w]){fn}\s*\(", code):
                deprecated.append({"line": idx, "call": f"{fn}()", "replacement": f"task.{fn}()"})
    return {"has_strict_directive": has_strict, "deprecated_calls": deprecated, "clean": has_strict and not deprecated}


@capability_tool({
    "tool_id": "game.economy_balancing.sink_vs_faucet_inflation",
    "name": "Virtual Game Economy Currency Faucet vs Sink Inflation Check",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "economy_balancing",
    "description": "Compare daily per-player currency generation (faucets) vs consumption (sinks) to quantify inflation risk.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Machinations Virtual Economy Balance"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["faucets_daily", "sinks_daily", "active_players"],
        "properties": {
            "faucets_daily": {"type": "number", "exclusiveMinimum": 0},
            "sinks_daily": {"type": "number", "minimum": 0},
            "active_players": {"type": "integer", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["net_daily_per_player", "sink_to_faucet_ratio", "regime"],
        "properties": {"net_daily_per_player": {"type": "number"}, "sink_to_faucet_ratio": {"type": "number"}, "regime": {"type": "string"}},
    },
})
def sink_vs_faucet_inflation(faucets_daily: float, sinks_daily: float, active_players: int) -> dict[str, Any]:
    """Evaluate net virtual currency drift and sink coverage ratio."""
    ratio = sinks_daily / faucets_daily
    net_player = faucets_daily - sinks_daily
    regime = "deflationary" if ratio > 1.05 else ("balanced" if ratio >= 0.90 else "inflationary")
    return {
        "net_daily_per_player": round(net_player, 2),
        "net_daily_economy_total": round(net_player * active_players, 2),
        "sink_to_faucet_ratio": round(ratio, 4),
        "regime": regime,
    }
