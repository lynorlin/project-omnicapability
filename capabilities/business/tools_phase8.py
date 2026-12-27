"""Phase 8 expanded verified capabilities for Business & Finance."""

from __future__ import annotations

import math
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "business.financial_modeling.rule_of_72_compound_double",
    "name": "Exact vs Rule-of-72 Compounding Doubling-Time Calculator",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "financial_modeling",
    "description": "Compare Rule-of-72 heuristic against exact ln(2)/ln(1+r) doubling periods for annual return rate r%.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Pacioli Rule of 72 vs Continuous Compounding"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["annual_rate_pct"],
        "properties": {"annual_rate_pct": {"type": "number", "minimum": 0.1, "maximum": 100.0}},
    },
    "output_schema": {
        "type": "object",
        "required": ["exact_years", "rule_72_years", "approximation_error_years"],
        "properties": {"exact_years": {"type": "number"}, "rule_72_years": {"type": "number"}, "approximation_error_years": {"type": "number"}},
    },
})
def rule_of_72_compound_double(annual_rate_pct: float) -> dict[str, Any]:
    """Compare analytical compound doubling time vs Rule-of-72."""
    r = annual_rate_pct / 100.0
    exact = math.log(2.0) / math.log(1.0 + r)
    r72 = 72.0 / annual_rate_pct
    return {
        "exact_years": round(exact, 4),
        "rule_72_years": round(r72, 4),
        "approximation_error_years": round(abs(exact - r72), 4),
    }


@capability_tool({
    "tool_id": "business.financial_modeling.break_even_multiproduct_mix",
    "name": "Multi-SKU Sales-Mix Weighted Break-Even Revenue Solver",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "financial_modeling",
    "description": "Compute portfolio weighted contribution margin ratio and aggregate dollar break-even point across fixed costs and SKUs.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Cost-Volume-Profit Multi-Product Sales-Mix Break-Even"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["fixed_costs", "products"],
        "properties": {
            "fixed_costs": {"type": "number", "minimum": 1},
            "products": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["price", "variable_cost", "revenue_share"]}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["weighted_cm_ratio", "breakeven_revenue"],
        "properties": {"weighted_cm_ratio": {"type": "number"}, "breakeven_revenue": {"type": "number"}},
    },
})
def break_even_multiproduct_mix(fixed_costs: float, products: list[dict[str, Any]]) -> dict[str, Any]:
    """Calculate multi-product CVP break-even sales dollar threshold."""
    tot_share = sum(float(p["revenue_share"]) for p in products)
    if tot_share <= 0:
        raise ValueError("Total revenue_share must be positive.")
    w_cm = 0.0
    for p in products:
        price = float(p["price"])
        vc = float(p["variable_cost"])
        cm_ratio = (price - vc) / max(1e-9, price)
        w_cm += (float(p["revenue_share"]) / tot_share) * cm_ratio
    if w_cm <= 0:
        raise ValueError("Weighted contribution margin ratio is non-positive.")
    return {"weighted_cm_ratio": round(w_cm, 4), "breakeven_revenue": round(fixed_costs / w_cm, 2)}


@capability_tool({
    "tool_id": "business.invoicing_ops.prorated_subscription_delta",
    "name": "Mid-Cycle SaaS Plan Upgrade/Downgrade Daily Proration Engine",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "invoicing_ops",
    "description": "Compute exact unused credit from current plan and prorated charge for new plan over remaining days in billing cycle.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Subscription Daily Proration Net Invoice Adjustment"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["old_price", "new_price", "days_remaining", "cycle_days"],
        "properties": {
            "old_price": {"type": "number", "minimum": 0},
            "new_price": {"type": "number", "minimum": 0},
            "days_remaining": {"type": "integer", "minimum": 0},
            "cycle_days": {"type": "integer", "minimum": 1, "maximum": 366},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["unused_credit", "new_charge", "net_adjustment"],
        "properties": {"unused_credit": {"type": "number"}, "new_charge": {"type": "number"}, "net_adjustment": {"type": "number"}},
    },
})
def prorated_subscription_delta(
    old_price: float, new_price: float, days_remaining: int, cycle_days: int
) -> dict[str, Any]:
    """Compute exact mid-cycle upgrade charge or downgrade credit."""
    if days_remaining > cycle_days:
        raise ValueError("days_remaining cannot exceed cycle_days.")
    frac = days_remaining / cycle_days
    credit = round(old_price * frac, 2)
    charge = round(new_price * frac, 2)
    return {"unused_credit": credit, "new_charge": charge, "net_adjustment": round(charge - credit, 2)}


@capability_tool({
    "tool_id": "business.planning_analytics.cohort_ltv_cac_sensitivity",
    "name": "SaaS LTV:CAC Ratio Churn vs CAC Sensitivity Matrix",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "planning_analytics",
    "description": "Generate 2D LTV:CAC ratio grid across candidate monthly churn percentages and customer acquisition costs.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SaaS Unit Economics Sensitivity Grid"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["monthly_gm_arpa", "churn_pcts", "cac_values"],
        "properties": {
            "monthly_gm_arpa": {"type": "number", "minimum": 1},
            "churn_pcts": {"type": "array", "minItems": 2, "items": {"type": "number", "minimum": 0.1, "maximum": 50}},
            "cac_values": {"type": "array", "minItems": 2, "items": {"type": "number", "minimum": 1}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["ratio_matrix", "healthy_cell_count"],
        "properties": {"ratio_matrix": {"type": "object"}, "healthy_cell_count": {"type": "integer"}},
    },
})
def cohort_ltv_cac_sensitivity(
    monthly_gm_arpa: float, churn_pcts: list[float], cac_values: list[float]
) -> dict[str, Any]:
    """Build SaaS LTV:CAC ratio grid counting scenarios >= 3.0x."""
    mat: dict[str, dict[str, float]] = {}
    healthy = 0
    for c in churn_pcts:
        ltv = monthly_gm_arpa / (c / 100.0)
        row: dict[str, float] = {}
        for cac in cac_values:
            r = round(ltv / cac, 2)
            row[str(cac)] = r
            if r >= 3.0:
                healthy += 1
        mat[f"{c}%"] = row
    return {"ratio_matrix": mat, "healthy_cell_count": healthy}
