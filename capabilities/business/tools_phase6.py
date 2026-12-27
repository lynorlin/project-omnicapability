"""Phase 6 expanded verified capabilities for Business & Finance."""

from __future__ import annotations

from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "business.finance.bond_price_duration",
    "name": "Fixed-Income Bond Fair Price & Macaulay Duration",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "financial_math",
    "description": "Calculate present value price, Macaulay duration, and Modified duration for an annual coupon bond.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Fixed-Income Present Value & Macaulay Duration"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["face_value", "coupon_rate_pct", "ytm_pct", "years"],
        "properties": {
            "face_value": {"type": "number", "minimum": 1},
            "coupon_rate_pct": {"type": "number", "minimum": 0},
            "ytm_pct": {"type": "number", "minimum": 0.01},
            "years": {"type": "integer", "minimum": 1, "maximum": 100},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["bond_price", "macaulay_duration", "modified_duration"],
        "properties": {"bond_price": {"type": "number"}, "macaulay_duration": {"type": "number"}, "modified_duration": {"type": "number"}},
    },
})
def bond_price_duration(
    face_value: float, coupon_rate_pct: float, ytm_pct: float, years: int
) -> dict[str, Any]:
    """Compute analytical fixed-rate bond price and duration sensitivity."""
    c = face_value * (coupon_rate_pct / 100.0)
    y = ytm_pct / 100.0
    pv_total = 0.0
    weighted_t = 0.0
    for t in range(1, years + 1):
        cf = c + (face_value if t == years else 0.0)
        pv = cf / ((1.0 + y) ** t)
        pv_total += pv
        weighted_t += t * pv
    mac = weighted_t / pv_total
    mod = mac / (1.0 + y)
    return {"bond_price": round(pv_total, 2), "macaulay_duration": round(mac, 4), "modified_duration": round(mod, 4)}


@capability_tool({
    "tool_id": "business.finance.working_capital_ccc",
    "name": "Working Capital Cash Conversion Cycle (DIO/DSO/DPO) Analyzer",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "financial_math",
    "description": "Compute DIO, DSO, DPO, and net Cash Conversion Cycle (CCC = DIO + DSO - DPO) in days cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Corporate Working Capital Cash Conversion Cycle"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["revenue", "cogs", "avg_inventory", "avg_receivables", "avg_payables"],
        "properties": {
            "revenue": {"type": "number", "minimum": 1},
            "cogs": {"type": "number", "minimum": 1},
            "avg_inventory": {"type": "number", "minimum": 0},
            "avg_receivables": {"type": "number", "minimum": 0},
            "avg_payables": {"type": "number", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["dio_days", "dso_days", "dpo_days", "ccc_days"],
        "properties": {"dio_days": {"type": "number"}, "dso_days": {"type": "number"}, "dpo_days": {"type": "number"}, "ccc_days": {"type": "number"}},
    },
})
def working_capital_ccc(
    revenue: float, cogs: float, avg_inventory: float, avg_receivables: float, avg_payables: float
) -> dict[str, Any]:
    """Calculate working capital turnaround components in days."""
    dio = (avg_inventory / cogs) * 365.0
    dso = (avg_receivables / revenue) * 365.0
    dpo = (avg_payables / cogs) * 365.0
    return {
        "dio_days": round(dio, 2),
        "dso_days": round(dso, 2),
        "dpo_days": round(dpo, 2),
        "ccc_days": round(dio + dso - dpo, 2),
    }


@capability_tool({
    "tool_id": "business.analytics.churn_hazard_curve",
    "name": "Monthly Cohort Survival Curve & Half-Life Modeler",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "analytics_crm",
    "description": "Project geometric retention survival fractions across N months and compute cohort half-life.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Subscription Cohort Exponential Survival Curve"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["monthly_churn_pct", "months"],
        "properties": {
            "monthly_churn_pct": {"type": "number", "minimum": 0.1, "maximum": 99.0},
            "months": {"type": "integer", "minimum": 1, "maximum": 60},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["ending_retention_pct", "half_life_months", "curve"],
        "properties": {"ending_retention_pct": {"type": "number"}, "half_life_months": {"type": "number"}, "curve": {"type": "array"}},
    },
})
def churn_hazard_curve(monthly_churn_pct: float, months: int) -> dict[str, Any]:
    """Compute geometric cohort survival curve and exact customer half-life."""
    import math

    r = 1.0 - (monthly_churn_pct / 100.0)
    curve = [round((r ** m) * 100.0, 2) for m in range(1, months + 1)]
    half_life = math.log(0.5) / math.log(r)
    return {"ending_retention_pct": curve[-1], "half_life_months": round(half_life, 2), "curve": curve}


@capability_tool({
    "tool_id": "business.ops.sprint_capacity_plan",
    "name": "Engineering Team Effective Sprint Capacity Planner",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "planning_ops",
    "description": "Compute net deliverable team engineering hours subtracting PTO, ceremony overhead, and on-call reserve.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Agile Sprint Engineering Capacity Budgeting"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["team_size", "sprint_days", "pto_person_days", "focus_factor"],
        "properties": {
            "team_size": {"type": "integer", "minimum": 1},
            "sprint_days": {"type": "integer", "minimum": 1},
            "pto_person_days": {"type": "number", "minimum": 0},
            "focus_factor": {"type": "number", "minimum": 0.1, "maximum": 1.0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["gross_person_days", "net_focus_hours"],
        "properties": {"gross_person_days": {"type": "number"}, "net_focus_hours": {"type": "number"}},
    },
})
def sprint_capacity_plan(
    team_size: int, sprint_days: int, pto_person_days: float, focus_factor: float = 0.75
) -> dict[str, Any]:
    """Estimate realistic sprint delivery hours after overhead."""
    gross = max(0.0, team_size * sprint_days - pto_person_days)
    net_h = gross * 8.0 * focus_factor
    return {"gross_person_days": round(gross, 2), "net_focus_hours": round(net_h, 2)}
