"""Business and Finance Phase 2 capabilities (cohort retention, RFM, OKRs, margin/markup, CAGR)."""

from __future__ import annotations

from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "business.analytics.cohort_retention",
    "name": "Cohort Retention Percentage Matrix",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "planning_analytics",
    "description": "Compute normalized percentage retention curves and period averages across user cohorts.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SaaS cohort retention analytics"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["cohorts"],
        "properties": {
            "cohorts": {
                "type": "object",
                "minProperties": 1,
                "additionalProperties": {"type": "array", "items": {"type": "number", "minimum": 0}, "minItems": 1},
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["retention_pct", "avg_period_1_pct"],
        "properties": {"retention_pct": {"type": "object"}, "avg_period_1_pct": {"type": ["number", "null"]}},
    },
})
def cohort_retention(cohorts: dict[str, list[float]]) -> dict[str, Any]:
    pcts: dict[str, list[float]] = {}
    p1_vals: list[float] = []
    for name, counts in cohorts.items():
        base = float(counts[0])
        if base <= 0:
            raise ValueError(f"Cohort '{name}' period 0 count must be > 0.")
        row = [round((float(c) / base) * 100.0, 2) for c in counts]
        pcts[name] = row
        if len(row) > 1:
            p1_vals.append(row[1])
    avg_p1 = round(sum(p1_vals) / len(p1_vals), 2) if p1_vals else None
    return {"retention_pct": pcts, "avg_period_1_pct": avg_p1}


@capability_tool({
    "tool_id": "business.analytics.rfm_segment",
    "name": "Customer RFM Segmentation Scorer",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "planning_analytics",
    "description": "Score customers by Recency (lower days = better), Frequency, and Monetary spend into actionable segments.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RFM Customer Value Segmentation"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["customers"],
        "properties": {
            "customers": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "required": ["id", "recency_days", "frequency", "monetary"],
                    "properties": {
                        "id": {"type": "string"},
                        "recency_days": {"type": "number", "minimum": 0},
                        "frequency": {"type": "number", "minimum": 0},
                        "monetary": {"type": "number", "minimum": 0},
                    },
                },
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["segments"],
        "properties": {"segments": {"type": "array"}},
    },
})
def rfm_segment(customers: list[dict[str, Any]]) -> dict[str, Any]:
    out = []
    for c in customers:
        r_score = 3 if c["recency_days"] <= 30 else (2 if c["recency_days"] <= 90 else 1)
        f_score = 3 if c["frequency"] >= 10 else (2 if c["frequency"] >= 3 else 1)
        m_score = 3 if c["monetary"] >= 500 else (2 if c["monetary"] >= 100 else 1)
        tot = r_score + f_score + m_score
        seg = "Champion" if tot >= 8 else ("Loyal" if tot >= 6 else ("At Risk" if r_score == 1 else "Developing"))
        out.append({"id": c["id"], "rfm": f"{r_score}{f_score}{m_score}", "segment": seg})
    return {"segments": out}


@capability_tool({
    "tool_id": "business.planning.okr_progress",
    "name": "OKR Objective & Key-Result Rollup Scorer",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "planning_analytics",
    "description": "Compute normalized [0.0..1.0] progress for each Key Result, weighted Objective score, and at-risk KRs.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["OKR Objective Scoring"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["key_results"],
        "properties": {
            "key_results": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "required": ["name", "current", "target"],
                    "properties": {
                        "name": {"type": "string"},
                        "start": {"type": "number"},
                        "current": {"type": "number"},
                        "target": {"type": "number"},
                        "weight": {"type": "number", "exclusiveMinimum": 0},
                    },
                },
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["objective_score", "kr_scores", "at_risk"],
        "properties": {
            "objective_score": {"type": "number"},
            "kr_scores": {"type": "array"},
            "at_risk": {"type": "array"},
        },
    },
})
def okr_progress(key_results: list[dict[str, Any]]) -> dict[str, Any]:
    kr_scores = []
    at_risk = []
    w_sum = 0.0
    weighted_tot = 0.0
    for kr in key_results:
        start = float(kr.get("start", 0.0))
        target = float(kr["target"])
        cur = float(kr["current"])
        denom = target - start
        raw = (cur - start) / denom if denom != 0 else 1.0
        clamped = max(0.0, min(1.0, raw))
        w = float(kr.get("weight", 1.0))
        w_sum += w
        weighted_tot += clamped * w
        kr_scores.append({"name": kr["name"], "score": round(clamped, 4)})
        if clamped < 0.4:
            at_risk.append(kr["name"])
    return {
        "objective_score": round(weighted_tot / w_sum, 4) if w_sum else 0.0,
        "kr_scores": kr_scores,
        "at_risk": at_risk,
    }


@capability_tool({
    "tool_id": "business.finance.margin_markup_convert",
    "name": "Gross Margin <-> Markup Pricing Calculator",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "invoicing_ops",
    "description": "Compute selling price, profit, and markup percentage from unit cost and target gross margin percentage.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Commercial retail & SaaS margin arithmetic"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["cost", "target_margin_pct"],
        "properties": {
            "cost": {"type": "number", "minimum": 0},
            "target_margin_pct": {"type": "number", "minimum": 0, "maximum": 99.9},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["selling_price", "profit", "markup_pct"],
        "properties": {"selling_price": {"type": "number"}, "profit": {"type": "number"}, "markup_pct": {"type": "number"}},
    },
})
def margin_markup_convert(cost: float, target_margin_pct: float) -> dict[str, Any]:
    m = target_margin_pct / 100.0
    price = cost / (1.0 - m)
    profit = price - cost
    markup = (profit / cost * 100.0) if cost > 0 else 0.0
    return {"selling_price": round(price, 2), "profit": round(profit, 2), "markup_pct": round(markup, 2)}


@capability_tool({
    "tool_id": "business.finance.cagr_calculate",
    "name": "Compound Annual Growth Rate (CAGR) Calculator",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "financial_modeling",
    "description": "Calculate Compound Annual Growth Rate (CAGR) percentage between starting and ending values over N years.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["CAGR financial growth formula"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["start_value", "end_value", "years"],
        "properties": {
            "start_value": {"type": "number", "exclusiveMinimum": 0},
            "end_value": {"type": "number", "minimum": 0},
            "years": {"type": "number", "exclusiveMinimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["cagr_pct"],
        "properties": {"cagr_pct": {"type": "number"}},
    },
})
def cagr_calculate(start_value: float, end_value: float, years: float) -> dict[str, Any]:
    cagr = ((end_value / start_value) ** (1.0 / years)) - 1.0
    return {"cagr_pct": round(cagr * 100.0, 4)}
