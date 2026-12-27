"""Phase 4 expanded verified capabilities for Business & Finance."""

from __future__ import annotations

import math
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "business.pricing.van_westendorp_psm",
    "name": "Van Westendorp Price Sensitivity Meter Analyzer",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "analytics_crm",
    "description": "Compute median acceptable price band (PMC to PME) and Optimal Price Point (OPP) from Van Westendorp survey responses.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Van Westendorp (1976) Price Sensitivity Meter"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["too_cheap", "bargain", "expensive", "too_expensive"],
        "properties": {
            "too_cheap": {"type": "array", "minItems": 2, "items": {"type": "number", "minimum": 0}},
            "bargain": {"type": "array", "minItems": 2, "items": {"type": "number", "minimum": 0}},
            "expensive": {"type": "array", "minItems": 2, "items": {"type": "number", "minimum": 0}},
            "too_expensive": {"type": "array", "minItems": 2, "items": {"type": "number", "minimum": 0}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["lower_bound_pmc", "upper_bound_pme", "optimal_price_opp"],
        "properties": {"lower_bound_pmc": {"type": "number"}, "upper_bound_pme": {"type": "number"}, "optimal_price_opp": {"type": "number"}},
    },
})
def van_westendorp_psm(
    too_cheap: list[float], bargain: list[float], expensive: list[float], too_expensive: list[float]
) -> dict[str, Any]:
    """Summarize Van Westendorp PSM acceptable price corridor and optimal point."""
    def _med(xs: list[float]) -> float:
        s = sorted(xs)
        return s[len(s) // 2]

    pmc = (_med(too_cheap) + _med(bargain)) / 2.0
    pme = (_med(expensive) + _med(too_expensive)) / 2.0
    opp = (_med(too_cheap) + _med(too_expensive)) / 2.0
    return {"lower_bound_pmc": round(pmc, 2), "upper_bound_pme": round(pme, 2), "optimal_price_opp": round(opp, 2)}


@capability_tool({
    "tool_id": "business.finance.dupont_roe_decompose",
    "name": "3-Step DuPont Return-on-Equity (ROE) Decomposer",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "financial_math",
    "description": "Decompose Return on Equity into Net Profit Margin, Total Asset Turnover, and Financial Leverage multiplier.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Corporate Finance DuPont ROE Decomposition"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["net_income", "revenue", "avg_assets", "avg_equity"],
        "properties": {
            "net_income": {"type": "number"},
            "revenue": {"type": "number", "minimum": 0.01},
            "avg_assets": {"type": "number", "minimum": 0.01},
            "avg_equity": {"type": "number", "minimum": 0.01},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["net_margin_pct", "asset_turnover", "equity_multiplier", "roe_pct"],
        "properties": {
            "net_margin_pct": {"type": "number"},
            "asset_turnover": {"type": "number"},
            "equity_multiplier": {"type": "number"},
            "roe_pct": {"type": "number"},
        },
    },
})
def dupont_roe_decompose(net_income: float, revenue: float, avg_assets: float, avg_equity: float) -> dict[str, Any]:
    """Decompose ROE drivers via DuPont multiplicative identity."""
    margin = net_income / revenue
    turnover = revenue / avg_assets
    leverage = avg_assets / avg_equity
    roe = margin * turnover * leverage
    return {
        "net_margin_pct": round(margin * 100.0, 2),
        "asset_turnover": round(turnover, 4),
        "equity_multiplier": round(leverage, 4),
        "roe_pct": round(roe * 100.0, 2),
    }


@capability_tool({
    "tool_id": "business.ops.safety_stock_rop",
    "name": "Stochastic Inventory Safety Stock & Reorder Point",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "planning_ops",
    "description": "Calculate inventory Safety Stock and Reorder Point from daily demand std, lead time, and service level Z-score.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Operations Management Normal Demand Safety Stock"],
    "dependencies": ["scipy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["avg_daily_demand", "std_daily_demand", "lead_time_days", "service_level"],
        "properties": {
            "avg_daily_demand": {"type": "number", "minimum": 0.1},
            "std_daily_demand": {"type": "number", "minimum": 0.0},
            "lead_time_days": {"type": "number", "minimum": 0.5},
            "service_level": {"type": "number", "minimum": 0.5, "maximum": 0.999},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["z_score", "safety_stock", "reorder_point"],
        "properties": {"z_score": {"type": "number"}, "safety_stock": {"type": "number"}, "reorder_point": {"type": "number"}},
    },
})
def safety_stock_rop(
    avg_daily_demand: float, std_daily_demand: float, lead_time_days: float, service_level: float
) -> dict[str, Any]:
    """Compute exact Z-score Safety Stock and Reorder Point."""
    from scipy.stats import norm

    z = float(norm.ppf(service_level))
    ss = z * std_daily_demand * math.sqrt(lead_time_days)
    rop = avg_daily_demand * lead_time_days + ss
    return {"z_score": round(z, 4), "safety_stock": round(ss, 2), "reorder_point": round(rop, 2)}


@capability_tool({
    "tool_id": "business.sales.magic_number_saas",
    "name": "SaaS Go-to-Market Magic Number Efficiency Calculator",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "analytics_crm",
    "description": "Evaluate quarterly net new ARR growth divided by prior-quarter S&M spend to score GTM scalability.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["ScaleVP SaaS Magic Number Benchmark"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["current_q_arr", "prior_q_arr", "prior_q_sm_spend"],
        "properties": {
            "current_q_arr": {"type": "number", "minimum": 0},
            "prior_q_arr": {"type": "number", "minimum": 0},
            "prior_q_sm_spend": {"type": "number", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["magic_number", "efficiency_rating"],
        "properties": {"magic_number": {"type": "number"}, "efficiency_rating": {"type": "string"}},
    },
})
def magic_number_saas(current_q_arr: float, prior_q_arr: float, prior_q_sm_spend: float) -> dict[str, Any]:
    """Compute annualized SaaS sales efficiency Magic Number."""
    magic = ((current_q_arr - prior_q_arr) * 4.0) / prior_q_sm_spend
    rating = "efficient_scale" if magic >= 0.75 else ("moderate" if magic >= 0.5 else "optimize_before_scaling")
    return {"magic_number": round(magic, 3), "efficiency_rating": rating}
