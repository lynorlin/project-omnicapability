"""Phase 11 expanded verified capabilities for Business & Finance."""

from __future__ import annotations

import math
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "business.financial_modeling.irr_newton_bisection_solve",
    "name": "Safeguarded Bisection Internal Rate of Return (IRR) Solver",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "financial_modeling",
    "description": "Compute exact annual Internal Rate of Return percentage over periodic cashflows using bracketed bisection.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Discounted Cash Flow Internal Rate of Return Numerical Root"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["cashflows"],
        "properties": {"cashflows": {"type": "array", "minItems": 2}},
    },
    "output_schema": {
        "type": "object",
        "required": ["irr_pct", "npv_at_irr"],
        "properties": {"irr_pct": {"type": "number"}, "npv_at_irr": {"type": "number"}},
    },
})
def irr_newton_bisection_solve(cashflows: list[float]) -> dict[str, Any]:
    """Solve IRR via safeguarded bisection on (-0.95, 5.0)."""
    cfs = [float(x) for x in cashflows]
    if not (any(c < 0 for c in cfs) and any(c > 0 for c in cfs)):
        raise ValueError("cashflows must include both negative outflows and positive inflows.")

    def _npv(r: float) -> float:
        return sum(c / ((1.0 + r) ** t) for t, c in enumerate(cfs))

    lo, hi = -0.95, 5.0
    f_lo, f_hi = _npv(lo), _npv(hi)
    if f_lo * f_hi > 0:
        raise ValueError("IRR root not bracketed within [-95%, +500%].")
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        fm = _npv(mid)
        if abs(fm) < 1e-8 or (hi - lo) < 1e-9:
            return {"irr_pct": round(mid * 100.0, 4), "npv_at_irr": round(fm, 6)}
        if f_lo * fm <= 0:
            hi, f_hi = mid, fm
        else:
            lo, f_lo = mid, fm
    mid = 0.5 * (lo + hi)
    return {"irr_pct": round(mid * 100.0, 4), "npv_at_irr": round(_npv(mid), 6)}


@capability_tool({
    "tool_id": "business.invoicing_ops.sales_tax_jurisdiction_split",
    "name": "Multi-Rate Line-Item Invoice Tax & Cent-Exact Split",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "invoicing_ops",
    "description": "Compute taxable vs exempt invoice line subtotals, jurisdiction tax totals, and cent-rounded grand totals.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["GAAP Invoice Line-Item Tax Liability Accounting"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["lines"],
        "properties": {"lines": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["qty", "unit_price", "tax_pct"]}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["subtotal", "tax_total", "grand_total"],
        "properties": {"subtotal": {"type": "number"}, "tax_total": {"type": "number"}, "grand_total": {"type": "number"}},
    },
})
def sales_tax_jurisdiction_split(lines: list[dict[str, float]]) -> dict[str, Any]:
    """Accumulate line-item subtotals and exact rounded tax liability."""
    if not lines:
        raise ValueError("lines must not be empty.")
    sub_cents = 0
    tax_cents = 0
    for ln in lines:
        amt = round(float(ln["qty"]) * float(ln["unit_price"]) * 100)
        tax = round(amt * (float(ln["tax_pct"]) / 100.0))
        sub_cents += amt
        tax_cents += tax
    return {
        "subtotal": round(sub_cents / 100.0, 2),
        "tax_total": round(tax_cents / 100.0, 2),
        "grand_total": round((sub_cents + tax_cents) / 100.0, 2),
    }


@capability_tool({
    "tool_id": "business.planning_analytics.deferred_revenue_asc606_schedule",
    "name": "ASC 606 Prepaid Contract Deferred-to-Recognized Revenue Schedule",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "planning_analytics",
    "description": "Compute monthly recognized SaaS revenue and ending deferred revenue liability over a prepaid contract term.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["FASB ASC 606 Ratable Performance-Obligation Revenue Recognition"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["contract_total_usd", "term_months", "elapsed_months"],
        "properties": {
            "contract_total_usd": {"type": "number", "exclusiveMinimum": 0},
            "term_months": {"type": "integer", "minimum": 1},
            "elapsed_months": {"type": "integer", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["monthly_recognized_usd", "cumulative_recognized_usd", "remaining_deferred_usd"],
        "properties": {
            "monthly_recognized_usd": {"type": "number"},
            "cumulative_recognized_usd": {"type": "number"},
            "remaining_deferred_usd": {"type": "number"},
        },
    },
})
def deferred_revenue_asc606_schedule(
    contract_total_usd: float,
    term_months: int,
    elapsed_months: int,
) -> dict[str, Any]:
    """Compute ratable ASC 606 recognized vs remaining deferred revenue balances."""
    if elapsed_months > term_months:
        raise ValueError("elapsed_months cannot exceed term_months.")
    monthly = contract_total_usd / term_months
    recognized = min(contract_total_usd, monthly * elapsed_months)
    deferred = max(0.0, contract_total_usd - recognized)
    return {
        "monthly_recognized_usd": round(monthly, 2),
        "cumulative_recognized_usd": round(recognized, 2),
        "remaining_deferred_usd": round(deferred, 2),
    }


@capability_tool({
    "tool_id": "business.financial_modeling.working_capital_runway_delta",
    "name": "Receivables DSO & Payables DPO Working-Capital Cash Unlock Model",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "financial_modeling",
    "description": "Quantify one-time cash unlocked by shortening Accounts Receivable collection days and optimizing AP timing.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Working Capital DSO/DPO Cash Unlock Formula"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["annual_revenue", "annual_cogs", "dso_reduction_days", "dpo_extension_days"],
        "properties": {
            "annual_revenue": {"type": "number", "exclusiveMinimum": 0},
            "annual_cogs": {"type": "number", "exclusiveMinimum": 0},
            "dso_reduction_days": {"type": "number", "minimum": 0},
            "dpo_extension_days": {"type": "number", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["ar_cash_unlocked", "ap_cash_unlocked", "total_cash_unlocked"],
        "properties": {"ar_cash_unlocked": {"type": "number"}, "ap_cash_unlocked": {"type": "number"}, "total_cash_unlocked": {"type": "number"}},
    },
})
def working_capital_runway_delta(
    annual_revenue: float,
    annual_cogs: float,
    dso_reduction_days: float,
    dpo_extension_days: float,
) -> dict[str, Any]:
    """Compute working capital liquidity released from DSO and DPO changes."""
    ar_unlock = (annual_revenue / 365.0) * dso_reduction_days
    ap_unlock = (annual_cogs / 365.0) * dpo_extension_days
    return {
        "ar_cash_unlocked": round(ar_unlock, 2),
        "ap_cash_unlocked": round(ap_unlock, 2),
        "total_cash_unlocked": round(ar_unlock + ap_unlock, 2),
    }


@capability_tool({
    "tool_id": "business.planning_analytics.pricing_tier_anchor_spread",
    "name": "Good/Better/Best SaaS Tier Price Ratio & Decoy Gap Auditor",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "planning_analytics",
    "description": "Audit SaaS tier prices for monotonic upgrade progression and step-up multiples across Good/Better/Best plans.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SaaS Pricing Packaging Tier Step Multipliers"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["tier_prices"],
        "properties": {"tier_prices": {"type": "array", "minItems": 2}},
    },
    "output_schema": {
        "type": "object",
        "required": ["strictly_ascending", "step_multipliers", "high_to_low_ratio"],
        "properties": {"strictly_ascending": {"type": "boolean"}, "step_multipliers": {"type": "array"}, "high_to_low_ratio": {"type": "number"}},
    },
})
def pricing_tier_anchor_spread(tier_prices: list[float]) -> dict[str, Any]:
    """Analyze Good/Better/Best pricing tier progression ratios."""
    ps = [float(p) for p in tier_prices]
    if len(ps) < 2 or any(p <= 0 for p in ps):
        raise ValueError("tier_prices must have >= 2 positive prices.")
    asc = all(ps[i] < ps[i + 1] for i in range(len(ps) - 1))
    mults = [round(ps[i + 1] / ps[i], 3) for i in range(len(ps) - 1)]
    return {"strictly_ascending": asc, "step_multipliers": mults, "high_to_low_ratio": round(ps[-1] / ps[0], 3)}
