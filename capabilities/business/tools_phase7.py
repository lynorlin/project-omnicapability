"""Phase 7 expanded verified capabilities for Business & Finance."""

from __future__ import annotations

from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "business.finance.saas_quick_ratio",
    "name": "SaaS Revenue Quick Ratio & Growth Efficiency Scorer",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "financial_modeling",
    "description": "Compute SaaS Quick Ratio = (New MRR + Expansion MRR) / (Churned MRR + Contraction MRR) and net MRR delta.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Mamoon Hamid SaaS Quick Ratio Benchmark (>4.0 = Strong)"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["new_mrr", "expansion_mrr", "churned_mrr", "contraction_mrr"],
        "properties": {
            "new_mrr": {"type": "number", "minimum": 0},
            "expansion_mrr": {"type": "number", "minimum": 0},
            "churned_mrr": {"type": "number", "minimum": 0},
            "contraction_mrr": {"type": "number", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["quick_ratio", "net_mrr_change", "health_tier"],
        "properties": {"quick_ratio": {"type": "number"}, "net_mrr_change": {"type": "number"}, "health_tier": {"type": "string"}},
    },
})
def saas_quick_ratio(
    new_mrr: float, expansion_mrr: float, churned_mrr: float, contraction_mrr: float
) -> dict[str, Any]:
    """Calculate SaaS MRR inflow-to-outflow efficiency ratio."""
    inflow = new_mrr + expansion_mrr
    outflow = churned_mrr + contraction_mrr
    if outflow <= 0:
        raise ValueError("Churned + contraction MRR must be positive to compute finite Quick Ratio.")
    qr = inflow / outflow
    tier = "hyper_efficient" if qr >= 4.0 else ("healthy" if qr >= 2.0 else "leaky")
    return {"quick_ratio": round(qr, 3), "net_mrr_change": round(inflow - outflow, 2), "health_tier": tier}


@capability_tool({
    "tool_id": "business.finance.gross_margin_cohort_ltv",
    "name": "WACC-Discounted Cohort Customer Lifetime Value (LTV)",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "financial_modeling",
    "description": "Compute discounted present-value LTV factoring gross margin %, monthly churn %, and annual cost of capital.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Gupta & Lehmann Discounted Customer Lifetime Value Formula"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["monthly_arpa", "gross_margin_pct", "monthly_churn_pct", "annual_discount_pct"],
        "properties": {
            "monthly_arpa": {"type": "number", "minimum": 1},
            "gross_margin_pct": {"type": "number", "minimum": 1, "maximum": 100},
            "monthly_churn_pct": {"type": "number", "minimum": 0.1, "maximum": 99},
            "annual_discount_pct": {"type": "number", "minimum": 0, "maximum": 50},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["discounted_ltv", "undiscounted_ltv"],
        "properties": {"discounted_ltv": {"type": "number"}, "undiscounted_ltv": {"type": "number"}},
    },
})
def gross_margin_cohort_ltv(
    monthly_arpa: float, gross_margin_pct: float, monthly_churn_pct: float, annual_discount_pct: float
) -> dict[str, Any]:
    """Calculate present-value customer lifetime value adjusted for capital cost."""
    gm = monthly_arpa * (gross_margin_pct / 100.0)
    c = monthly_churn_pct / 100.0
    d_m = ((1.0 + annual_discount_pct / 100.0) ** (1.0 / 12.0)) - 1.0
    undisc = gm / c
    disc = (gm * (1.0 - c)) / (c + d_m)
    return {"discounted_ltv": round(disc, 2), "undiscounted_ltv": round(undisc, 2)}


@capability_tool({
    "tool_id": "business.invoicing.early_payment_apr_equivalent",
    "name": "B2B Trade Credit Early-Payment Discount APR Analyzer",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "invoicing_ops",
    "description": "Calculate effective annualized APR of foregoing trade credit early-payment terms (e.g. 2/10 net 30).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Corporate Treasury Trade Credit Cost Formula"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["discount_pct", "discount_days", "net_days"],
        "properties": {
            "discount_pct": {"type": "number", "minimum": 0.1, "maximum": 30},
            "discount_days": {"type": "integer", "minimum": 1},
            "net_days": {"type": "integer", "minimum": 2},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["implied_apr_pct", "ear_pct", "take_discount_recommended"],
        "properties": {"implied_apr_pct": {"type": "number"}, "ear_pct": {"type": "number"}, "take_discount_recommended": {"type": "boolean"}},
    },
})
def early_payment_apr_equivalent(discount_pct: float, discount_days: int, net_days: int) -> dict[str, Any]:
    """Evaluate annualized trade-credit cost of missing an invoice discount."""
    diff_days = net_days - discount_days
    if diff_days <= 0:
        raise ValueError("net_days must exceed discount_days.")
    d = discount_pct / 100.0
    period_rate = d / (1.0 - d)
    periods = 365.0 / diff_days
    apr = period_rate * periods * 100.0
    ear = (((1.0 + period_rate) ** periods) - 1.0) * 100.0
    return {"implied_apr_pct": round(apr, 2), "ear_pct": round(ear, 2), "take_discount_recommended": apr >= 10.0}


@capability_tool({
    "tool_id": "business.planning.capacity_hiring_ramp",
    "name": "Quarterly New-Hire Onboarding Ramp Effective FTE Projector",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "planning_analytics",
    "description": "Project effective ramped sales/engineering FTE across future quarters factoring multi-quarter ramp productivity.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Cohort Onboarding Productivity Ramp Modeling"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["hires_per_quarter", "ramp_weights"],
        "properties": {
            "hires_per_quarter": {"type": "array", "minItems": 1, "items": {"type": "integer", "minimum": 0}},
            "ramp_weights": {"type": "array", "minItems": 1, "items": {"type": "number", "minimum": 0, "maximum": 1}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["effective_fte_by_quarter", "final_quarter_fte"],
        "properties": {"effective_fte_by_quarter": {"type": "array"}, "final_quarter_fte": {"type": "number"}},
    },
})
def capacity_hiring_ramp(hires_per_quarter: list[int], ramp_weights: list[float]) -> dict[str, Any]:
    """Compute effective productive FTEs per quarter via ramp convolution."""
    eff: list[float] = []
    for q in range(len(hires_per_quarter)):
        tot = 0.0
        for hq in range(q + 1):
            age = q - hq
            w = ramp_weights[age] if age < len(ramp_weights) else 1.0
            tot += hires_per_quarter[hq] * w
        eff.append(round(tot, 2))
    return {"effective_fte_by_quarter": eff, "final_quarter_fte": eff[-1]}
