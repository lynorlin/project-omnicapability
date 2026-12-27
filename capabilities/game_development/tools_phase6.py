"""Phase 6 expanded verified capabilities for Game Development."""

from __future__ import annotations

from collections import Counter
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "game.physics.verlet_spring_step",
    "name": "Damped Hooke Spring Camera/Cloth Verlet Integrator",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "vfx_animation",
    "description": "Simulate a 1D damped Hooke spring system over N fixed-timestep substeps for smooth UI/camera motion.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Symplectic Euler Damped Spring Physics"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["position", "target", "stiffness", "damping", "dt", "steps"],
        "properties": {
            "position": {"type": "number"},
            "target": {"type": "number"},
            "stiffness": {"type": "number", "minimum": 0.1},
            "damping": {"type": "number", "minimum": 0.0},
            "dt": {"type": "number", "minimum": 0.001, "maximum": 0.1},
            "steps": {"type": "integer", "minimum": 1, "maximum": 500},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["final_position", "final_velocity"],
        "properties": {"final_position": {"type": "number"}, "final_velocity": {"type": "number"}},
    },
})
def verlet_spring_step(
    position: float, target: float, stiffness: float, damping: float, dt: float, steps: int
) -> dict[str, Any]:
    """Integrate damped spring kinematics cleanly over fixed timesteps."""
    x = float(position)
    v = 0.0
    for _ in range(steps):
        accel = stiffness * (target - x) - damping * v
        v += accel * dt
        x += v * dt
    return {"final_position": round(x, 5), "final_velocity": round(v, 5)}


@capability_tool({
    "tool_id": "game.world.hex_grid_neighbors",
    "name": "Axial Hexagonal Strategy Grid Distance & Neighbors",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "world_generation",
    "description": "Compute exact cube-coordinate distance between two axial hex cells (q, r) and list all 6 adjacent neighbors.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Red Blob Games Hexagonal Grids Cube Coordinates"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["q1", "r1", "q2", "r2"],
        "properties": {"q1": {"type": "integer"}, "r1": {"type": "integer"}, "q2": {"type": "integer"}, "r2": {"type": "integer"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["distance", "neighbors_of_start"],
        "properties": {"distance": {"type": "integer"}, "neighbors_of_start": {"type": "array"}},
    },
})
def hex_grid_neighbors(q1: int, r1: int, q2: int, r2: int) -> dict[str, Any]:
    """Compute exact hex grid Manhattan cube distance and 6 neighbors."""
    dq, dr = q1 - q2, r1 - r2
    dist = (abs(dq) + abs(dq + dr) + abs(dr)) // 2
    dirs = [(1, 0), (1, -1), (0, -1), (-1, 0), (-1, 1), (0, 1)]
    nbrs = [[q1 + dx, r1 + dy] for dx, dy in dirs]
    return {"distance": int(dist), "neighbors_of_start": nbrs}


@capability_tool({
    "tool_id": "game.gameplay.crafting_tree_flatten",
    "name": "Recursive RPG Crafting Recipe Raw-Material Expander",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "gameplay_systems",
    "description": "Expand nested crafting recipe DAGs recursively to compute total base leaf resource counts with cycle checks.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["BOM / Crafting Recipe Bill-of-Materials Explosion"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["target_item", "quantity", "recipes"],
        "properties": {
            "target_item": {"type": "string", "minLength": 1},
            "quantity": {"type": "integer", "minimum": 1},
            "recipes": {"type": "object"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["raw_materials"],
        "properties": {"raw_materials": {"type": "object"}},
    },
})
def crafting_tree_flatten(
    target_item: str, quantity: int, recipes: dict[str, dict[str, int]]
) -> dict[str, Any]:
    """Compute base leaf raw material BOM for a crafted item."""
    totals: Counter[str] = Counter()

    def _expand(item: str, mult: int, stack: set[str]) -> None:
        if item not in recipes:
            totals[item] += mult
            return
        if item in stack:
            raise ValueError(f"Cyclic crafting recipe involving '{item}'.")
        stack.add(item)
        for sub, qty in recipes[item].items():
            _expand(sub, mult * int(qty), stack)
        stack.remove(item)

    _expand(target_item, quantity, set())
    return {"raw_materials": dict(sorted(totals.items()))}


@capability_tool({
    "tool_id": "game.roblox.collection_tag_audit",
    "name": "Roblox CollectionService Tag Coverage Auditor",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "roblox_tools",
    "description": "Audit Roblox workspace instance specs for required CollectionService gameplay tags and typos.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Roblox CollectionService Tagging Architecture"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["instances", "valid_tags"],
        "properties": {
            "instances": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["name", "tags"]}},
            "valid_tags": {"type": "array", "minItems": 1, "items": {"type": "string"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["unknown_tag_instances", "untagged_instances", "clean"],
        "properties": {
            "unknown_tag_instances": {"type": "array"},
            "untagged_instances": {"type": "array"},
            "clean": {"type": "boolean"},
        },
    },
})
def collection_tag_audit(instances: list[dict[str, Any]], valid_tags: list[str]) -> dict[str, Any]:
    """Audit Roblox instance manifests for untagged objects and unknown tags."""
    allowed = set(valid_tags)
    unknown = []
    untagged = []
    for inst in instances:
        tags = list(inst.get("tags", []))
        if not tags:
            untagged.append(inst["name"])
        bad = [t for t in tags if t not in allowed]
        if bad:
            unknown.append({"name": inst["name"], "unknown_tags": bad})
    return {
        "unknown_tag_instances": unknown,
        "untagged_instances": untagged,
        "clean": not unknown and not untagged,
    }
