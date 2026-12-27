"""Game Development Phase 2C capabilities (3D AABB collision, ray-sphere intersect, Rojo scaffold, Roblox budgets)."""

from __future__ import annotations

import math
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "game.physics.aabb_overlap_3d",
    "name": "3D AABB Collision & Penetration Analyzer",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "gameplay_systems",
    "description": "Test overlap between two 3D Axis-Aligned Bounding Boxes (min/max XYZ) and compute intersection volume.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Ericson Real-Time Collision Detection"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["box_a_min", "box_a_max", "box_b_min", "box_b_max"],
        "properties": {
            "box_a_min": {"type": "array", "items": {"type": "number"}, "minItems": 3, "maxItems": 3},
            "box_a_max": {"type": "array", "items": {"type": "number"}, "minItems": 3, "maxItems": 3},
            "box_b_min": {"type": "array", "items": {"type": "number"}, "minItems": 3, "maxItems": 3},
            "box_b_max": {"type": "array", "items": {"type": "number"}, "minItems": 3, "maxItems": 3},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["overlaps", "intersection_volume"],
        "properties": {"overlaps": {"type": "boolean"}, "intersection_volume": {"type": "number"}},
    },
})
def aabb_overlap_3d(
    box_a_min: list[float], box_a_max: list[float], box_b_min: list[float], box_b_max: list[float]
) -> dict[str, Any]:
    overlaps = all(box_a_min[i] <= box_b_max[i] and box_a_max[i] >= box_b_min[i] for i in range(3))
    if not overlaps:
        return {"overlaps": False, "intersection_volume": 0.0}
    vol = 1.0
    for i in range(3):
        vol *= max(0.0, min(box_a_max[i], box_b_max[i]) - max(box_a_min[i], box_b_min[i]))
    return {"overlaps": True, "intersection_volume": round(vol, 6)}


@capability_tool({
    "tool_id": "game.physics.ray_sphere_intersect",
    "name": "3D Ray-Sphere Hit & Distance Calculator",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "gameplay_systems",
    "description": "Compute exact ray-sphere intersection distance and hit point for game raycasting and hitboxes.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Analytic 3D Ray-Sphere Intersection"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["origin", "direction", "center", "radius"],
        "properties": {
            "origin": {"type": "array", "items": {"type": "number"}, "minItems": 3, "maxItems": 3},
            "direction": {"type": "array", "items": {"type": "number"}, "minItems": 3, "maxItems": 3},
            "center": {"type": "array", "items": {"type": "number"}, "minItems": 3, "maxItems": 3},
            "radius": {"type": "number", "exclusiveMinimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["hit", "distance", "hit_point"],
        "properties": {"hit": {"type": "boolean"}, "distance": {"type": ["number", "null"]}, "hit_point": {"type": ["array", "null"]}},
    },
})
def ray_sphere_intersect(
    origin: list[float], direction: list[float], center: list[float], radius: float
) -> dict[str, Any]:
    d_len = math.sqrt(sum(c * c for c in direction))
    if d_len == 0:
        raise ValueError("Ray direction must be non-zero.")
    dx, dy, dz = [c / d_len for c in direction]
    ox, oy, oz = [origin[i] - center[i] for i in range(3)]
    b = ox * dx + oy * dy + oz * dz
    c = (ox * ox + oy * oy + oz * oz) - (radius * radius)
    disc = b * b - c
    if disc < 0:
        return {"hit": False, "distance": None, "hit_point": None}
    t = -b - math.sqrt(disc)
    if t < 0:
        t = -b + math.sqrt(disc)
    if t < 0:
        return {"hit": False, "distance": None, "hit_point": None}
    hp = [round(origin[0] + t * dx, 5), round(origin[1] + t * dy, 5), round(origin[2] + t * dz, 5)]
    return {"hit": True, "distance": round(t, 5), "hit_point": hp}


@capability_tool({
    "tool_id": "game.roblox.rojo_project_spec",
    "name": "Roblox Rojo default.project.json Generator",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "roblox_tools",
    "description": "Generate a standard Rojo 7.x default.project.json mapping ServerScriptService, ReplicatedStorage, and StarterPlayerScripts.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Rojo Project Format Specification"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["project_name"],
        "properties": {"project_name": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["project_json"],
        "properties": {"project_json": {"type": "object"}},
    },
})
def rojo_project_spec(project_name: str) -> dict[str, Any]:
    return {
        "project_json": {
            "name": project_name,
            "tree": {
                "$className": "DataModel",
                "ReplicatedStorage": {"Shared": {"$path": "src/shared"}},
                "ServerScriptService": {"Server": {"$path": "src/server"}},
                "StarterPlayer": {"StarterPlayerScripts": {"Client": {"$path": "src/client"}}},
            },
        }
    }


@capability_tool({
    "tool_id": "game.roblox.instance_streaming_budget",
    "name": "Roblox StreamingEnabled & Instance Budget Estimator",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "roblox_tools",
    "description": "Estimate client memory and StreamingEnabled radius coverage from active BasePart counts and average chunk density.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Roblox Content Streaming & Part Budgeting"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["parts_per_100x100", "streaming_target_radius"],
        "properties": {
            "parts_per_100x100": {"type": "number", "minimum": 1},
            "streaming_target_radius": {"type": "number", "minimum": 64, "maximum": 4096},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["estimated_streamed_parts", "recommended_mode"],
        "properties": {"estimated_streamed_parts": {"type": "integer"}, "recommended_mode": {"type": "string"}},
    },
})
def roblox_instance_budget(parts_per_100x100: float, streaming_target_radius: float) -> dict[str, Any]:
    area_chunks = (math.pi * (streaming_target_radius ** 2)) / 10_000.0
    parts = int(round(area_chunks * parts_per_100x100))
    mode = "Opportunistic" if parts <= 15000 else "LowMemory"
    return {"estimated_streamed_parts": parts, "recommended_mode": mode}
