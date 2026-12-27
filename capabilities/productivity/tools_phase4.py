"""Phase 4 expanded verified capabilities for Everyday Productivity."""

from __future__ import annotations

from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "productivity.schedule.free_slot_intersect",
    "name": "Dual-Calendar Open Meeting Slot Finder",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "scheduling",
    "description": "Compute available [start, end] minute windows across a workday given two busy interval lists and min duration.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Interval Merge Calendar Free-Slot Intersection"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["day_start_min", "day_end_min", "busy_intervals", "min_slot_min"],
        "properties": {
            "day_start_min": {"type": "integer", "minimum": 0},
            "day_end_min": {"type": "integer", "minimum": 1},
            "busy_intervals": {"type": "array"},
            "min_slot_min": {"type": "integer", "minimum": 5},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["free_slots", "total_free_minutes"],
        "properties": {"free_slots": {"type": "array"}, "total_free_minutes": {"type": "integer"}},
    },
})
def free_slot_intersect(
    day_start_min: int, day_end_min: int, busy_intervals: list[list[int]], min_slot_min: int
) -> dict[str, Any]:
    """Find contiguous open time slots outside all busy blocks."""
    if day_end_min <= day_start_min:
        raise ValueError("day_end_min must exceed day_start_min.")
    clipped = sorted(
        (max(day_start_min, int(a)), min(day_end_min, int(b)))
        for a, b in busy_intervals
        if b > day_start_min and a < day_end_min
    )
    merged: list[list[int]] = []
    for a, b in clipped:
        if not merged or a > merged[-1][1]:
            merged.append([a, b])
        else:
            merged[-1][1] = max(merged[-1][1], b)
    free: list[list[int]] = []
    cur = day_start_min
    for a, b in merged:
        if a - cur >= min_slot_min:
            free.append([cur, a])
        cur = max(cur, b)
    if day_end_min - cur >= min_slot_min:
        free.append([cur, day_end_min])
    return {"free_slots": free, "total_free_minutes": sum(b - a for a, b in free)}


@capability_tool({
    "tool_id": "productivity.finance.emergency_fund_target",
    "name": "Household Emergency Reserve Coverage Estimator",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "personal_finance",
    "description": "Compute liquid savings runway in months against essential living costs and remaining target shortfall.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Personal Financial Cushion Planning"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["liquid_savings", "monthly_essentials", "target_months"],
        "properties": {
            "liquid_savings": {"type": "number", "minimum": 0},
            "monthly_essentials": {"type": "number", "minimum": 1},
            "target_months": {"type": "integer", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["covered_months", "shortfall", "funded"],
        "properties": {"covered_months": {"type": "number"}, "shortfall": {"type": "number"}, "funded": {"type": "boolean"}},
    },
})
def emergency_fund_target(liquid_savings: float, monthly_essentials: float, target_months: int) -> dict[str, Any]:
    """Evaluate emergency savings runway and shortfall."""
    covered = liquid_savings / monthly_essentials
    needed = monthly_essentials * target_months
    shortfall = max(0.0, needed - liquid_savings)
    return {"covered_months": round(covered, 2), "shortfall": round(shortfall, 2), "funded": shortfall == 0.0}


@capability_tool({
    "tool_id": "productivity.kitchen.nutrition_macro_calc",
    "name": "Meal Macronutrient & Caloric Split Calculator",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "home_daily",
    "description": "Sum meal protein/carb/fat grams using Atwater factors (4/4/9 kcal/g) and return calorie percentage splits.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Atwater 4-4-9 Nutritional Energy Factors"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["protein_g", "carbs_g", "fat_g"],
        "properties": {
            "protein_g": {"type": "number", "minimum": 0},
            "carbs_g": {"type": "number", "minimum": 0},
            "fat_g": {"type": "number", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["total_kcal", "protein_pct", "carbs_pct", "fat_pct"],
        "properties": {
            "total_kcal": {"type": "number"},
            "protein_pct": {"type": "number"},
            "carbs_pct": {"type": "number"},
            "fat_pct": {"type": "number"},
        },
    },
})
def nutrition_macro_calc(protein_g: float, carbs_g: float, fat_g: float) -> dict[str, Any]:
    """Compute kcal and macronutrient energy percentages cleanly."""
    pk, ck, fk = protein_g * 4.0, carbs_g * 4.0, fat_g * 9.0
    tot = pk + ck + fk
    if tot <= 0:
        raise ValueError("Total macronutrient grams must be positive.")
    return {
        "total_kcal": round(tot, 1),
        "protein_pct": round((pk / tot) * 100.0, 1),
        "carbs_pct": round((ck / tot) * 100.0, 1),
        "fat_pct": round((fk / tot) * 100.0, 1),
    }
