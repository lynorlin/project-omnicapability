"""Phase 3 expanded verified capabilities for Business & Finance."""

from __future__ import annotations

import math
import random
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "business.finance.black_scholes_option",
    "name": "Black-Scholes European Option Pricer & Delta",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "financial_math",
    "description": "Compute exact Black-Scholes European Call and Put option prices and Delta Greeks using SciPy normal CDF.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Black & Scholes (1973) Option Pricing Model"],
    "dependencies": ["scipy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["spot", "strike", "time_years", "rate", "volatility"],
        "properties": {
            "spot": {"type": "number", "minimum": 0.01},
            "strike": {"type": "number", "minimum": 0.01},
            "time_years": {"type": "number", "minimum": 0.001},
            "rate": {"type": "number", "minimum": -0.1, "maximum": 0.5},
            "volatility": {"type": "number", "minimum": 0.001, "maximum": 5.0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["call_price", "put_price", "call_delta"],
        "properties": {"call_price": {"type": "number"}, "put_price": {"type": "number"}, "call_delta": {"type": "number"}},
    },
})
def black_scholes_option(
    spot: float, strike: float, time_years: float, rate: float, volatility: float
) -> dict[str, Any]:
    """Calculate analytical Black-Scholes call/put prices and call delta."""
    from scipy.stats import norm

    srt = volatility * math.sqrt(time_years)
    d1 = (math.log(spot / strike) + (rate + 0.5 * volatility * volatility) * time_years) / srt
    d2 = d1 - srt
    df = math.exp(-rate * time_years)
    call = spot * norm.cdf(d1) - strike * df * norm.cdf(d2)
    put = strike * df * norm.cdf(-d2) - spot * norm.cdf(-d1)
    return {
        "call_price": round(float(call), 4),
        "put_price": round(float(put), 4),
        "call_delta": round(float(norm.cdf(d1)), 4),
    }


@capability_tool({
    "tool_id": "business.analytics.ltv_cac_payback",
    "name": "SaaS Customer LTV, LTV:CAC & CAC Payback Calculator",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "analytics_crm",
    "description": "Calculate customer lifetime value, LTV:CAC multiple, and gross-margin-adjusted CAC payback months cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["B2B SaaS Unit Economics Standard"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["arpu_monthly", "gross_margin_pct", "monthly_churn_pct", "cac"],
        "properties": {
            "arpu_monthly": {"type": "number", "minimum": 0.01},
            "gross_margin_pct": {"type": "number", "minimum": 1, "maximum": 100},
            "monthly_churn_pct": {"type": "number", "minimum": 0.01, "maximum": 99},
            "cac": {"type": "number", "minimum": 0.01},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["ltv", "ltv_to_cac_ratio", "cac_payback_months"],
        "properties": {"ltv": {"type": "number"}, "ltv_to_cac_ratio": {"type": "number"}, "cac_payback_months": {"type": "number"}},
    },
})
def ltv_cac_payback(
    arpu_monthly: float, gross_margin_pct: float, monthly_churn_pct: float, cac: float
) -> dict[str, Any]:
    """Evaluate LTV, LTV:CAC ratio, and CAC payback period in months."""
    gm = gross_margin_pct / 100.0
    churn = monthly_churn_pct / 100.0
    monthly_gp = arpu_monthly * gm
    ltv = monthly_gp / churn
    return {
        "ltv": round(ltv, 2),
        "ltv_to_cac_ratio": round(ltv / cac, 2),
        "cac_payback_months": round(cac / monthly_gp, 2),
    }


@capability_tool({
    "tool_id": "business.ops.monte_carlo_runway",
    "name": "Monte Carlo Cash Runway & Survival Quantile Simulator",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "planning_ops",
    "description": "Simulate stochastic monthly cashflow trajectories over N trials to report P10, P50, P90 ending cash and survival rate.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Stochastic Treasury Runway Stress Testing"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["starting_cash", "mean_monthly_net", "std_monthly_net", "months"],
        "properties": {
            "starting_cash": {"type": "number", "minimum": 0},
            "mean_monthly_net": {"type": "number"},
            "std_monthly_net": {"type": "number", "minimum": 0},
            "months": {"type": "integer", "minimum": 1, "maximum": 60},
            "trials": {"type": "integer", "minimum": 20, "maximum": 2000},
            "seed": {"type": "integer"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["survival_rate_pct", "p10_ending_cash", "p50_ending_cash", "p90_ending_cash"],
        "properties": {
            "survival_rate_pct": {"type": "number"},
            "p10_ending_cash": {"type": "number"},
            "p50_ending_cash": {"type": "number"},
            "p90_ending_cash": {"type": "number"},
        },
    },
})
def monte_carlo_runway(
    starting_cash: float,
    mean_monthly_net: float,
    std_monthly_net: float,
    months: int,
    trials: int = 300,
    seed: int = 7,
) -> dict[str, Any]:
    """Run deterministic Monte Carlo simulations of cash runway survival."""
    rng = random.Random(seed)
    finals: list[float] = []
    survived = 0
    for _ in range(trials):
        cash = float(starting_cash)
        solvent = True
        for _m in range(months):
            cash += rng.gauss(mean_monthly_net, std_monthly_net)
            if cash <= 0.0:
                cash = 0.0
                solvent = False
                break
        if solvent:
            survived += 1
        finals.append(cash)
    finals.sort()
    n = len(finals)
    return {
        "survival_rate_pct": round((survived / trials) * 100.0, 2),
        "p10_ending_cash": round(finals[max(0, int(0.10 * (n - 1)))], 2),
        "p50_ending_cash": round(finals[n // 2], 2),
        "p90_ending_cash": round(finals[min(n - 1, int(0.90 * (n - 1)))], 2),
    }


@capability_tool({
    "tool_id": "business.finance.dcf_enterprise_value",
    "name": "Discounted Cash Flow (DCF) Terminal Valuation Model",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "financial_math",
    "description": "Compute PV of explicit free cash flows plus Gordon Growth terminal value discounted at WACC.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Corporate Finance DCF & Gordon Growth Terminal Value"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["fcfs", "wacc", "terminal_growth"],
        "properties": {
            "fcfs": {"type": "array", "minItems": 1, "items": {"type": "number"}},
            "wacc": {"type": "number", "minimum": 0.01, "maximum": 0.5},
            "terminal_growth": {"type": "number", "minimum": -0.05, "maximum": 0.2},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["pv_fcfs", "pv_terminal_value", "enterprise_value"],
        "properties": {"pv_fcfs": {"type": "number"}, "pv_terminal_value": {"type": "number"}, "enterprise_value": {"type": "number"}},
    },
})
def dcf_enterprise_value(fcfs: list[float], wacc: float, terminal_growth: float) -> dict[str, Any]:
    """Calculate enterprise value via explicit FCF discounting + terminal growth."""
    if wacc <= terminal_growth:
        raise ValueError("WACC must strictly exceed terminal_growth rate.")
    pv_fcfs = sum(f / ((1.0 + wacc) ** idx) for idx, f in enumerate(fcfs, start=1))
    tv = (fcfs[-1] * (1.0 + terminal_growth)) / (wacc - terminal_growth)
    pv_tv = tv / ((1.0 + wacc) ** len(fcfs))
    return {
        "pv_fcfs": round(pv_fcfs, 2),
        "pv_terminal_value": round(pv_tv, 2),
        "enterprise_value": round(pv_fcfs + pv_tv, 2),
    }


@capability_tool({
    "tool_id": "business.metrics.rule_of_40_score",
    "name": "SaaS Rule of 40 Growth + Profitability Evaluator",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "analytics_crm",
    "description": "Compute combined YoY revenue growth percentage plus operating margin percentage against the 40% SaaS benchmark.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SaaS Rule of 40 Efficiency Benchmark"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["revenue_growth_pct", "ebitda_margin_pct"],
        "properties": {"revenue_growth_pct": {"type": "number"}, "ebitda_margin_pct": {"type": "number"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["rule_of_40_score", "meets_benchmark"],
        "properties": {"rule_of_40_score": {"type": "number"}, "meets_benchmark": {"type": "boolean"}},
    },
})
def rule_of_40_score(revenue_growth_pct: float, ebitda_margin_pct: float) -> dict[str, Any]:
    """Score SaaS efficiency via Rule of 40."""
    score = round(revenue_growth_pct + ebitda_margin_pct, 2)
    return {"rule_of_40_score": score, "meets_benchmark": score >= 40.0}
