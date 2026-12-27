"""Phase 7 expanded verified capabilities for Game Development."""

from __future__ import annotations

import json
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "game.world.chunk_coord_ring_spiral",
    "name": "Spiral Chunk Streaming Coordinate Generator",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "world_generation",
    "description": "Emit world streaming chunk (cx, cz) coordinates ordered nearest-first radially around center chunk inside radius R.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Open-World Radial Chunk Load Priority"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["center_x", "center_z", "radius"],
        "properties": {"center_x": {"type": "integer"}, "center_z": {"type": "integer"}, "radius": {"type": "integer", "minimum": 0, "maximum": 32}},
    },
    "output_schema": {
        "type": "object",
        "required": ["chunk_coords", "total_chunks"],
        "properties": {"chunk_coords": {"type": "array"}, "total_chunks": {"type": "integer"}},
    },
})
def chunk_coord_ring_spiral(center_x: int, center_z: int, radius: int) -> dict[str, Any]:
    """Generate center-outward world chunk coordinates up to Chebyshev radius."""
    coords = []
    for dx in range(-radius, radius + 1):
        for dz in range(-radius, radius + 1):
            coords.append((dx * dx + dz * dz, max(abs(dx), abs(dz)), [center_x + dx, center_z + dz]))
    coords.sort(key=lambda item: (item[0], item[1], item[2][0], item[2][1]))
    out = [c[2] for c in coords]
    return {"chunk_coords": out, "total_chunks": len(out)}


@capability_tool({
    "tool_id": "game.gameplay.status_effect_stack_tick",
    "name": "RPG Buff/Debuff Stack & Tick Damage Integrator",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "gameplay_systems",
    "description": "Simulate finite tick-by-tick stacking DoT/HoT status applications enforcing max_stacks and expiry durations.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Action-RPG Status Effect Stacking State Machine"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["applications", "max_stacks", "damage_per_stack_per_tick", "total_ticks"],
        "properties": {
            "applications": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["apply_tick", "duration"]}},
            "max_stacks": {"type": "integer", "minimum": 1},
            "damage_per_stack_per_tick": {"type": "number", "minimum": 0.1},
            "total_ticks": {"type": "integer", "minimum": 1, "maximum": 500},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["total_damage", "peak_stacks"],
        "properties": {"total_damage": {"type": "number"}, "peak_stacks": {"type": "integer"}},
    },
})
def status_effect_stack_tick(
    applications: list[dict[str, int]], max_stacks: int, damage_per_stack_per_tick: float, total_ticks: int
) -> dict[str, Any]:
    """Compute cumulative capped stack damage over finite game ticks."""
    tot = 0.0
    peak = 0
    for t in range(total_ticks):
        active = sum(1 for a in applications if a["apply_tick"] <= t < a["apply_tick"] + a["duration"])
        stacks = min(max_stacks, active)
        peak = max(peak, stacks)
        tot += stacks * damage_per_stack_per_tick
    return {"total_damage": round(tot, 2), "peak_stacks": peak}


@capability_tool({
    "tool_id": "game.economy.crafting_margin_rank",
    "name": "MMO/RPG Crafting Item Profit-Per-Second Ranker",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "economy_balancing",
    "description": "Compute net margin and gold-per-second crafting profitability across recipes cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Game Economy Recipe Value-Add Analysis"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["recipes"],
        "properties": {
            "recipes": {
                "type": "array",
                "minItems": 1,
                "items": {"type": "object", "required": ["item", "sell_price", "input_cost", "craft_seconds"]},
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["best_item", "ranked"],
        "properties": {"best_item": {"type": "string"}, "ranked": {"type": "array"}},
    },
})
def crafting_margin_rank(recipes: list[dict[str, Any]]) -> dict[str, Any]:
    """Rank game crafting blueprints by profit per crafting second."""
    rows = []
    for r in recipes:
        profit = float(r["sell_price"]) - float(r["input_cost"])
        dur = max(0.1, float(r["craft_seconds"]))
        rows.append({"item": str(r["item"]), "profit": round(profit, 2), "profit_per_sec": round(profit / dur, 4)})
    rows.sort(key=lambda x: x["profit_per_sec"], reverse=True)
    return {"best_item": rows[0]["item"], "ranked": rows}


@capability_tool({
    "tool_id": "game.roblox.datastore_key_budget_audit",
    "name": "Roblox DataStore Key Length & 4MB Value Limit Checker",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "roblox_tools",
    "description": "Validate Roblox DataStore key length (<=50 UTF-8 chars) and serialized JSON value size against the 4,194,304-byte cap.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Roblox Creator Docs DataStore Limits (50-char key, 4MB value)"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["key", "payload"],
        "properties": {"key": {"type": "string", "minLength": 1}, "payload": {}},
    },
    "output_schema": {
        "type": "object",
        "required": ["key_len", "payload_bytes", "utilization_pct", "valid"],
        "properties": {"key_len": {"type": "integer"}, "payload_bytes": {"type": "integer"}, "utilization_pct": {"type": "number"}, "valid": {"type": "boolean"}},
    },
})
def datastore_key_budget_audit(key: str, payload: Any) -> dict[str, Any]:
    """Check Roblox DataStore key length and serialized JSON byte ceiling."""
    max_bytes = 4 * 1024 * 1024
    raw = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    valid = len(key) <= 50 and len(raw) <= max_bytes
    return {
        "key_len": len(key),
        "payload_bytes": len(raw),
        "utilization_pct": round((len(raw) / max_bytes) * 100.0, 5),
        "valid": valid,
    }
