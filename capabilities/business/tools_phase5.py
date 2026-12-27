"""Phase 5 expanded verified capabilities for Business & Finance."""

from __future__ import annotations

from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "business.finance.wacc_cost_capital",
    "name": "Corporate WACC & Tax-Shield Cost of Capital Calculator",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "financial_math",
    "description": "Compute market-weighted WACC from equity value, debt value, cost of equity, pre-tax cost of debt, and tax rate.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Modigliani-Miller / Corporate Finance WACC"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["equity_value", "debt_value", "cost_of_equity_pct", "cost_of_debt_pct", "tax_rate_pct"],
        "properties": {
            "equity_value": {"type": "number", "minimum": 0},
            "debt_value": {"type": "number", "minimum": 0},
            "cost_of_equity_pct": {"type": "number", "minimum": 0},
            "cost_of_debt_pct": {"type": "number", "minimum": 0},
            "tax_rate_pct": {"type": "number", "minimum": 0, "maximum": 60},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["wacc_pct", "equity_weight", "debt_weight"],
        "properties": {"wacc_pct": {"type": "number"}, "equity_weight": {"type": "number"}, "debt_weight": {"type": "number"}},
    },
})
def wacc_cost_capital(
    equity_value: float,
    debt_value: float,
    cost_of_equity_pct: float,
    cost_of_debt_pct: float,
    tax_rate_pct: float,
) -> dict[str, Any]:
    """Compute tax-adjusted Weighted Average Cost of Capital percentage."""
    tot = equity_value + debt_value
    if tot <= 0:
        raise ValueError("Total capital (equity + debt) must be positive.")
    ew, dw = equity_value / tot, debt_value / tot
    wacc = ew * cost_of_equity_pct + dw * cost_of_debt_pct * (1.0 - tax_rate_pct / 100.0)
    return {"wacc_pct": round(wacc, 3), "equity_weight": round(ew, 4), "debt_weight": round(dw, 4)}


@capability_tool({
    "tool_id": "business.analytics.nrr_net_retention",
    "name": "SaaS Net & Gross Revenue Retention (NRR / GRR) Analyzer",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "analytics_crm",
    "description": "Compute Net Revenue Retention (NRR%) and Gross Revenue Retention (GRR%) from cohort ARR movements.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["B2B SaaS Net Dollar Retention Reporting"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["starting_arr", "expansion_arr", "contraction_arr", "churned_arr"],
        "properties": {
            "starting_arr": {"type": "number", "minimum": 1},
            "expansion_arr": {"type": "number", "minimum": 0},
            "contraction_arr": {"type": "number", "minimum": 0},
            "churned_arr": {"type": "number", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["ending_arr", "nrr_pct", "grr_pct"],
        "properties": {"ending_arr": {"type": "number"}, "nrr_pct": {"type": "number"}, "grr_pct": {"type": "number"}},
    },
})
def nrr_net_retention(
    starting_arr: float, expansion_arr: float, contraction_arr: float, churned_arr: float
) -> dict[str, Any]:
    """Calculate NRR% and capped GRR% cleanly."""
    ending = starting_arr + expansion_arr - contraction_arr - churned_arr
    nrr = (ending / starting_arr) * 100.0
    grr = ((starting_arr - contraction_arr - churned_arr) / starting_arr) * 100.0
    return {"ending_arr": round(ending, 2), "nrr_pct": round(nrr, 2), "grr_pct": round(max(0.0, min(100.0, grr)), 2)}


@capability_tool({
    "tool_id": "business.ops.pareto_abc_classify",
    "name": "Inventory / Revenue ABC Pareto SKU Classifier",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "planning_ops",
    "description": "Sort SKU items by annual value and label Class A (<=80% cumulative), B (80-95%), or C (tail 5%).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["ABC Pareto Inventory Stratification"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["items"],
        "properties": {"items": {"type": "array", "minItems": 2, "items": {"type": "object", "required": ["sku", "value"]}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["classified", "class_counts"],
        "properties": {"classified": {"type": "array"}, "class_counts": {"type": "object"}},
    },
})
def pareto_abc_classify(items: list[dict[str, Any]]) -> dict[str, Any]:
    """Assign ABC inventory tiers cleanly via cumulative value shares."""
    ordered = sorted(items, key=lambda x: float(x["value"]), reverse=True)
    tot = sum(max(0.0, float(x["value"])) for x in ordered) or 1.0
    cum = 0.0
    counts = {"A": 0, "B": 0, "C": 0}
    out = []
    for it in ordered:
        v = max(0.0, float(it["value"]))
        cum_pct = (cum / tot) * 100.0
        tier = "A" if cum_pct < 80.0 else ("B" if cum_pct < 95.0 else "C")
        cum += v
        counts[tier] += 1
        out.append({"sku": it["sku"], "value": v, "class": tier})
    return {"classified": out, "class_counts": counts}
