"""Phase 5 expanded verified capabilities for Game Development."""

from __future__ import annotations

import math
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "game.physics.projectile_parabola_arc",
    "name": "Ballistic Projectile Range, Apex & Flight Time Solver",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "vfx_animation",
    "description": "Compute horizontal range, max apex height, and air time for a projectile launched at speed v0 and elevation angle.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Classical Kinematic Ballistics"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["speed_m_s", "angle_deg"],
        "properties": {
            "speed_m_s": {"type": "number", "minimum": 0.1},
            "angle_deg": {"type": "number", "minimum": 1.0, "maximum": 89.0},
            "gravity": {"type": "number", "minimum": 0.1},
            "start_height_m": {"type": "number", "minimum": 0.0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["flight_time_s", "max_height_m", "range_m"],
        "properties": {"flight_time_s": {"type": "number"}, "max_height_m": {"type": "number"}, "range_m": {"type": "number"}},
    },
})
def projectile_parabola_arc(
    speed_m_s: float, angle_deg: float, gravity: float = 9.81, start_height_m: float = 0.0
) -> dict[str, Any]:
    """Calculate ballistic arc flight time, peak height, and landing distance."""
    rad = math.radians(angle_deg)
    vx = speed_m_s * math.cos(rad)
    vy = speed_m_s * math.sin(rad)
    t_flight = (vy + math.sqrt(vy * vy + 2.0 * gravity * start_height_m)) / gravity
    max_h = start_height_m + (vy * vy) / (2.0 * gravity)
    return {"flight_time_s": round(t_flight, 4), "max_height_m": round(max_h, 4), "range_m": round(vx * t_flight, 4)}


@capability_tool({
    "tool_id": "game.economy.gacha_pity_expectation",
    "name": "Soft/Hard Pity Drop-Rate Expected Pull Calculator",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "economy_balancing",
    "description": "Compute exact expected pulls, effective drop rate %, and 90th-percentile pull cost for a pity-capped banner.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Finite-Horizon Markov Pity Expectation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["base_prob", "soft_pity_start", "hard_pity"],
        "properties": {
            "base_prob": {"type": "number", "minimum": 0.0001, "maximum": 0.5},
            "soft_pity_start": {"type": "integer", "minimum": 1},
            "hard_pity": {"type": "integer", "minimum": 2},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["expected_pulls", "effective_rate_pct", "p90_pulls"],
        "properties": {"expected_pulls": {"type": "number"}, "effective_rate_pct": {"type": "number"}, "p90_pulls": {"type": "integer"}},
    },
})
def gacha_pity_expectation(base_prob: float, soft_pity_start: int, hard_pity: int) -> dict[str, Any]:
    """Compute exact probability distribution under linear soft-pity + hard-pity."""
    if soft_pity_start > hard_pity:
        raise ValueError("soft_pity_start cannot exceed hard_pity.")
    surv = 1.0
    exp_pulls = 0.0
    cum = 0.0
    p90 = hard_pity
    found_90 = False
    ramp_len = max(1, hard_pity - soft_pity_start)
    for pull in range(1, hard_pity + 1):
        if pull == hard_pity:
            p_i = 1.0
        elif pull >= soft_pity_start:
            p_i = min(1.0, base_prob + ((pull - soft_pity_start + 1) / ramp_len) * (1.0 - base_prob))
        else:
            p_i = base_prob
        hit = surv * p_i
        exp_pulls += pull * hit
        cum += hit
        if not found_90 and cum >= 0.90:
            p90 = pull
            found_90 = True
        surv *= 1.0 - p_i
    return {
        "expected_pulls": round(exp_pulls, 3),
        "effective_rate_pct": round((1.0 / exp_pulls) * 100.0, 3),
        "p90_pulls": p90,
    }


@capability_tool({
    "tool_id": "game.roblox.streaming_memory_estimate",
    "name": "Roblox Client StreamingEnabled Memory Budget Estimator",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "roblox_tools",
    "description": "Estimate active streamed client instance count and mobile memory MB inside StreamingTargetRadius.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Roblox StreamingEnabled Mobile Memory Budgeting"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["density_parts_per_100m2", "target_radius_studs", "avg_kb_per_instance"],
        "properties": {
            "density_parts_per_100m2": {"type": "number", "minimum": 1},
            "target_radius_studs": {"type": "number", "minimum": 64},
            "avg_kb_per_instance": {"type": "number", "minimum": 0.2},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["active_instances", "estimated_mb", "low_ram_mobile_safe"],
        "properties": {"active_instances": {"type": "integer"}, "estimated_mb": {"type": "number"}, "low_ram_mobile_safe": {"type": "boolean"}},
    },
})
def streaming_memory_estimate(
    density_parts_per_100m2: float, target_radius_studs: float, avg_kb_per_instance: float
) -> dict[str, Any]:
    """Estimate active streamed client memory from world density and radius."""
    area_units = (math.pi * (target_radius_studs ** 2)) / 10000.0
    insts = round(area_units * density_parts_per_100m2)
    mb = (insts * avg_kb_per_instance) / 1024.0
    return {"active_instances": insts, "estimated_mb": round(mb, 2), "low_ram_mobile_safe": mb <= 250.0}
