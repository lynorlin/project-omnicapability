"""Phase 3 expanded verified capabilities for Game Development."""

from __future__ import annotations

import json
import math
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "game.math.quaternion_slerp",
    "name": "3D Rotation Quaternion SLERP Interpolator",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "vfx_animation",
    "description": "Compute shortest-path Spherical Linear Interpolation (SLERP) between two unit [x, y, z, w] quaternions.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Shoemake (1985) SIGGRAPH Quaternion SLERP"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["q1", "q2", "t"],
        "properties": {
            "q1": {"type": "array", "minItems": 4, "maxItems": 4, "items": {"type": "number"}},
            "q2": {"type": "array", "minItems": 4, "maxItems": 4, "items": {"type": "number"}},
            "t": {"type": "number", "minimum": 0.0, "maximum": 1.0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["quaternion", "norm"],
        "properties": {"quaternion": {"type": "array", "items": {"type": "number"}}, "norm": {"type": "number"}},
    },
})
def quaternion_slerp(q1: list[float], q2: list[float], t: float) -> dict[str, Any]:
    """Interpolate cleanly along shortest great-circle arc on S3."""
    def _norm(q: list[float]) -> list[float]:
        n = math.sqrt(sum(c * c for c in q))
        if n <= 1e-9:
            raise ValueError("Zero-norm quaternion cannot be normalized.")
        return [c / n for c in q]

    a = _norm(q1)
    b = _norm(q2)
    dot = sum(x * y for x, y in zip(a, b))
    if dot < 0.0:
        b = [-y for y in b]
        dot = -dot
    if dot > 0.9995:
        res = _norm([a[i] + t * (b[i] - a[i]) for i in range(4)])
    else:
        theta0 = math.acos(min(1.0, max(-1.0, dot)))
        sin0 = math.sin(theta0)
        s0 = math.sin((1.0 - t) * theta0) / sin0
        s1 = math.sin(t * theta0) / sin0
        res = [s0 * a[i] + s1 * b[i] for i in range(4)]
    rounded = [round(x, 6) for x in res]
    return {"quaternion": rounded, "norm": round(math.sqrt(sum(x * x for x in rounded)), 6)}


@capability_tool({
    "tool_id": "game.assets.lod_triangle_budget",
    "name": "3D Mesh LOD0-LOD3 Triangle Reduction Planner",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "assets_3d",
    "description": "Compute geometric LOD triangle decimation targets and camera switch thresholds for real-time 3D engines.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Real-Time Engine Geometric LOD Chains"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["base_triangles", "levels"],
        "properties": {
            "base_triangles": {"type": "integer", "minimum": 100},
            "levels": {"type": "integer", "minimum": 2, "maximum": 6},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["lods", "total_lod_triangles"],
        "properties": {"lods": {"type": "array"}, "total_lod_triangles": {"type": "integer"}},
    },
})
def lod_triangle_budget(base_triangles: int, levels: int = 4) -> dict[str, Any]:
    """Generate geometric 50%-step LOD triangle targets."""
    lods = []
    tot = 0
    for lvl in range(levels):
        tris = max(24, round(base_triangles * (0.5 ** lvl)))
        tot += tris
        lods.append({"level": f"LOD{lvl}", "target_triangles": tris, "screen_height_pct": round(100.0 * (0.55 ** lvl), 1)})
    return {"lods": lods, "total_lod_triangles": tot}


@capability_tool({
    "tool_id": "game.world.poisson_disc_sample",
    "name": "2D Blue-Noise Prop & Foliage Scatter Generator",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "world_generation",
    "description": "Generate non-overlapping deterministic 2D Poisson-disc scatter coordinates for trees, rocks, and props.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Bridson (2007) Fast Poisson Disk Sampling"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["width", "height", "min_radius"],
        "properties": {
            "width": {"type": "number", "minimum": 5},
            "height": {"type": "number", "minimum": 5},
            "min_radius": {"type": "number", "minimum": 1},
            "seed": {"type": "integer"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["point_count", "points", "min_observed_distance"],
        "properties": {"point_count": {"type": "integer"}, "points": {"type": "array"}, "min_observed_distance": {"type": "number"}},
    },
})
def poisson_disc_sample(width: float, height: float, min_radius: float, seed: int = 42) -> dict[str, Any]:
    """Sample well-spaced 2D coordinates respecting minimum spacing radius."""
    import random

    rng = random.Random(seed)
    cell = min_radius / math.sqrt(2.0)
    cols = max(1, math.ceil(width / cell))
    rows = max(1, math.ceil(height / cell))
    grid: list[int] = [-1] * (cols * rows)
    points: list[tuple[float, float]] = []
    active: list[int] = []

    p0 = (rng.uniform(0.0, width), rng.uniform(0.0, height))
    points.append(p0)
    active.append(0)
    grid[int(p0[1] / cell) * cols + int(p0[0] / cell)] = 0

    while active and len(points) < 500:
        idx = rng.randrange(len(active))
        px, py = points[active[idx]]
        placed = False
        for _ in range(24):
            ang = rng.uniform(0.0, 2.0 * math.pi)
            dist = rng.uniform(min_radius, 2.0 * min_radius)
            nx, ny = px + dist * math.cos(ang), py + dist * math.sin(ang)
            if not (0.0 <= nx < width and 0.0 <= ny < height):
                continue
            gx, gy = int(nx / cell), int(ny / cell)
            ok = True
            for yy in range(max(0, gy - 2), min(rows, gy + 3)):
                for xx in range(max(0, gx - 2), min(cols, gx + 3)):
                    ni = grid[yy * cols + xx]
                    if ni != -1 and math.hypot(points[ni][0] - nx, points[ni][1] - ny) < min_radius:
                        ok = False
                        break
                if not ok:
                    break
            if ok:
                new_i = len(points)
                points.append((nx, ny))
                active.append(new_i)
                grid[gy * cols + gx] = new_i
                placed = True
                break
        if not placed:
            active.pop(idx)

    min_d = min_radius
    if len(points) >= 2:
        min_d = min(
            math.hypot(points[i][0] - points[j][0], points[i][1] - points[j][1])
            for i in range(len(points))
            for j in range(i + 1, len(points))
        )
    return {
        "point_count": len(points),
        "points": [[round(x, 3), round(y, 3)] for x, y in points],
        "min_observed_distance": round(min_d, 4),
    }


@capability_tool({
    "tool_id": "game.gameplay.damage_mitigation_calc",
    "name": "Combat Armor Mitigation & Effective HP Calculator",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "gameplay_systems",
    "description": "Compute hyperbolic armor damage multiplier, effective health pool (EHP), and net damage after shields.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["MOBA/RPG Hyperbolic Armor Mitigation Math"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["raw_damage", "armor", "max_hp"],
        "properties": {
            "raw_damage": {"type": "number", "minimum": 0},
            "armor": {"type": "number", "minimum": 0},
            "max_hp": {"type": "number", "minimum": 1},
            "shield": {"type": "number", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["mitigation_pct", "hp_damage", "effective_hp"],
        "properties": {"mitigation_pct": {"type": "number"}, "hp_damage": {"type": "number"}, "effective_hp": {"type": "number"}},
    },
})
def damage_mitigation_calc(raw_damage: float, armor: float, max_hp: float, shield: float = 0.0) -> dict[str, Any]:
    """Simulate hyperbolic armor mitigation and shield absorption."""
    mult = 100.0 / (100.0 + armor)
    mitigated = raw_damage * mult
    hp_dmg = max(0.0, mitigated - shield)
    ehp = max_hp * (1.0 + armor / 100.0) + shield
    return {
        "mitigation_pct": round((1.0 - mult) * 100.0, 2),
        "hp_damage": round(hp_dmg, 2),
        "effective_hp": round(ehp, 2),
    }


@capability_tool({
    "tool_id": "game.roblox.remote_payload_validate",
    "name": "Roblox RemoteEvent Bandwidth & Rate Auditor",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "roblox_tools",
    "description": "Measure JSON/Luau RemoteEvent payload size and projected KB/s throughput across active player broadcasts.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Roblox Network Replication Budgets"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["sample_payload", "events_per_sec", "player_count"],
        "properties": {
            "sample_payload": {"type": "object"},
            "events_per_sec": {"type": "number", "minimum": 0.1},
            "player_count": {"type": "integer", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["payload_bytes", "total_kbps", "within_50kbps_budget"],
        "properties": {"payload_bytes": {"type": "integer"}, "total_kbps": {"type": "number"}, "within_50kbps_budget": {"type": "boolean"}},
    },
})
def remote_payload_validate(sample_payload: dict[str, Any], events_per_sec: float, player_count: int) -> dict[str, Any]:
    """Estimate serialized RemoteEvent wire size and broadcast KB/s."""
    wire_bytes = len(json.dumps(sample_payload).encode("utf-8")) + 18  # header estimate
    kbps = (wire_bytes * events_per_sec * player_count) / 1024.0
    return {"payload_bytes": wire_bytes, "total_kbps": round(kbps, 3), "within_50kbps_budget": kbps <= 50.0}
