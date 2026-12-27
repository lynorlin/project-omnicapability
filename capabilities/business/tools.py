"""Business and Finance department capabilities (deterministic calculations, not regulated financial advice)."""

from __future__ import annotations

import math
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "business.finance.npv_irr",
    "name": "NPV & Internal Rate of Return (IRR) Calculator",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "financial_modeling",
    "description": "Compute Net Present Value at a discount rate and solve Internal Rate of Return (IRR) via bisection over cash flows.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Discounted Cash Flow math"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "known_limitations": ["Deterministic mathematical computation; not regulated financial advice."],
    "input_schema": {
        "type": "object",
        "required": ["cash_flows", "discount_rate"],
        "properties": {
            "cash_flows": {"type": "array", "items": {"type": "number"}, "minItems": 2},
            "discount_rate": {"type": "number", "minimum": -0.5, "maximum": 5.0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["npv", "irr"],
        "properties": {"npv": {"type": "number"}, "irr": {"type": ["number", "null"]}},
    },
})
def npv_irr(cash_flows: list[float], discount_rate: float) -> dict[str, Any]:
    def npv_at(r: float) -> float:
        return sum(cf / ((1.0 + r) ** t) for t, cf in enumerate(cash_flows))

    npv = npv_at(discount_rate)
    irr = None
    if any(c < 0 for c in cash_flows) and any(c > 0 for c in cash_flows):
        lo, hi = -0.95, 5.0
        f_lo, f_hi = npv_at(lo), npv_at(hi)
        if f_lo * f_hi <= 0:
            for _ in range(80):
                mid = (lo + hi) / 2.0
                f_mid = npv_at(mid)
                if abs(f_mid) < 1e-7:
                    irr = mid
                    break
                if f_lo * f_mid <= 0:
                    hi, f_hi = mid, f_mid
                else:
                    lo, f_lo = mid, f_mid
            if irr is None:
                irr = (lo + hi) / 2.0
    return {"npv": round(npv, 2), "irr": round(irr, 6) if irr is not None else None}


@capability_tool({
    "tool_id": "business.finance.loan_amortization",
    "name": "Fixed-Rate Loan Amortization Schedule",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "financial_modeling",
    "description": "Compute monthly payment, total interest, and principal/interest amortization schedule for a fixed-rate loan.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Standard annuity amortization formula"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["principal", "annual_rate_pct", "months"],
        "properties": {
            "principal": {"type": "number", "exclusiveMinimum": 0},
            "annual_rate_pct": {"type": "number", "minimum": 0},
            "months": {"type": "integer", "minimum": 1, "maximum": 600},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["monthly_payment", "total_interest", "schedule_preview"],
        "properties": {
            "monthly_payment": {"type": "number"},
            "total_interest": {"type": "number"},
            "schedule_preview": {"type": "array"},
        },
    },
})
def loan_amortization(principal: float, annual_rate_pct: float, months: int) -> dict[str, Any]:
    r = (annual_rate_pct / 100.0) / 12.0
    if r == 0:
        pmt = principal / months
    else:
        pmt = principal * (r * (1 + r) ** months) / ((1 + r) ** months - 1)
    bal = principal
    total_int = 0.0
    preview = []
    for m in range(1, months + 1):
        interest = bal * r
        princ_paid = min(bal, pmt - interest)
        bal = max(0.0, bal - princ_paid)
        total_int += interest
        if m <= 12 or m == months:
            preview.append({
                "month": m,
                "payment": round(pmt, 2),
                "principal": round(princ_paid, 2),
                "interest": round(interest, 2),
                "balance": round(bal, 2),
            })
    return {"monthly_payment": round(pmt, 2), "total_interest": round(total_int, 2), "schedule_preview": preview}


@capability_tool({
    "tool_id": "business.finance.break_even",
    "name": "Break-Even Volume & Margin Calculator",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "financial_modeling",
    "description": "Calculate break-even units, break-even revenue, and unit contribution margin.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Cost-Volume-Profit analysis"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["fixed_costs", "unit_price", "unit_variable_cost"],
        "properties": {
            "fixed_costs": {"type": "number", "minimum": 0},
            "unit_price": {"type": "number", "exclusiveMinimum": 0},
            "unit_variable_cost": {"type": "number", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["unit_contribution_margin", "break_even_units", "break_even_revenue"],
        "properties": {
            "unit_contribution_margin": {"type": "number"},
            "break_even_units": {"type": "integer"},
            "break_even_revenue": {"type": "number"},
        },
    },
})
def break_even(fixed_costs: float, unit_price: float, unit_variable_cost: float) -> dict[str, Any]:
    margin = unit_price - unit_variable_cost
    if margin <= 0:
        raise ValueError("unit_price must exceed unit_variable_cost for break-even.")
    units = math.ceil(fixed_costs / margin)
    return {
        "unit_contribution_margin": round(margin, 2),
        "break_even_units": units,
        "break_even_revenue": round(units * unit_price, 2),
    }


@capability_tool({
    "tool_id": "business.finance.runway_burn",
    "name": "Cash Runway & Net Burn Modeler",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "financial_modeling",
    "description": "Simulate monthly cash balance and runway duration given starting cash, operating burn, revenue, and monthly revenue growth.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Operating cash runway projection"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["cash_balance", "monthly_burn", "monthly_revenue"],
        "properties": {
            "cash_balance": {"type": "number", "minimum": 0},
            "monthly_burn": {"type": "number", "exclusiveMinimum": 0},
            "monthly_revenue": {"type": "number", "minimum": 0},
            "monthly_rev_growth": {"type": "number", "minimum": 0, "maximum": 1.0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["runway_months", "cash_flow_positive_reached"],
        "properties": {"runway_months": {"type": "integer"}, "cash_flow_positive_reached": {"type": "boolean"}},
    },
})
def runway_burn(
    cash_balance: float, monthly_burn: float, monthly_revenue: float, monthly_rev_growth: float = 0.0
) -> dict[str, Any]:
    cash = float(cash_balance)
    rev = float(monthly_revenue)
    for m in range(1, 121):
        if rev >= monthly_burn:
            return {"runway_months": 120, "cash_flow_positive_reached": True}
        cash -= (monthly_burn - rev)
        if cash < 0:
            return {"runway_months": m - 1, "cash_flow_positive_reached": False}
        if cash == 0:
            return {"runway_months": m, "cash_flow_positive_reached": False}
        rev *= (1.0 + monthly_rev_growth)
    return {"runway_months": 120, "cash_flow_positive_reached": rev >= monthly_burn}


@capability_tool({
    "tool_id": "business.ops.invoice_calculate",
    "name": "Invoice Line-Item & Tax Calculator",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "invoicing_ops",
    "description": "Compute line-item totals, discount amount, sales tax/VAT, and invoice total from structured items.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Standard commercial invoice arithmetic"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["items"],
        "properties": {
            "items": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "required": ["description", "qty", "unit_price"],
                    "properties": {
                        "description": {"type": "string"},
                        "qty": {"type": "number", "exclusiveMinimum": 0},
                        "unit_price": {"type": "number", "minimum": 0},
                    },
                },
            },
            "discount_pct": {"type": "number", "minimum": 0, "maximum": 100},
            "tax_pct": {"type": "number", "minimum": 0, "maximum": 50},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["subtotal", "discount", "tax", "total"],
        "properties": {"subtotal": {"type": "number"}, "discount": {"type": "number"}, "tax": {"type": "number"}, "total": {"type": "number"}},
    },
})
def invoice_calculate(items: list[dict[str, Any]], discount_pct: float = 0.0, tax_pct: float = 0.0) -> dict[str, Any]:
    subtotal = sum(float(it["qty"]) * float(it["unit_price"]) for it in items)
    discount = subtotal * (discount_pct / 100.0)
    taxable = subtotal - discount
    tax = taxable * (tax_pct / 100.0)
    return {
        "subtotal": round(subtotal, 2),
        "discount": round(discount, 2),
        "tax": round(tax, 2),
        "total": round(taxable + tax, 2),
    }


@capability_tool({
    "tool_id": "business.ops.eoq_inventory",
    "name": "Economic Order Quantity (EOQ) Optimizer",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "invoicing_ops",
    "description": "Compute optimal Economic Order Quantity (EOQ), annual order count, and total inventory holding+ordering cost.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Harris-Wilson EOQ Model"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["annual_demand", "order_cost", "holding_cost_per_unit"],
        "properties": {
            "annual_demand": {"type": "number", "exclusiveMinimum": 0},
            "order_cost": {"type": "number", "exclusiveMinimum": 0},
            "holding_cost_per_unit": {"type": "number", "exclusiveMinimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["eoq_units", "orders_per_year", "total_annual_cost"],
        "properties": {"eoq_units": {"type": "number"}, "orders_per_year": {"type": "number"}, "total_annual_cost": {"type": "number"}},
    },
})
def eoq_inventory(annual_demand: float, order_cost: float, holding_cost_per_unit: float) -> dict[str, Any]:
    eoq = math.sqrt((2.0 * annual_demand * order_cost) / holding_cost_per_unit)
    orders = annual_demand / eoq
    total_cost = (orders * order_cost) + ((eoq / 2.0) * holding_cost_per_unit)
    return {
        "eoq_units": round(eoq, 2),
        "orders_per_year": round(orders, 2),
        "total_annual_cost": round(total_cost, 2),
    }


@capability_tool({
    "tool_id": "business.analytics.saas_unit_economics",
    "name": "SaaS Unit Economics (LTV, CAC, Payback) Calculator",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "planning_analytics",
    "description": "Compute customer Lifetime Value (LTV), LTV:CAC ratio, and CAC payback months from ARPU, gross margin, and churn.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SaaS financial unit economics"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["monthly_arpu", "gross_margin_pct", "monthly_churn_pct", "cac"],
        "properties": {
            "monthly_arpu": {"type": "number", "exclusiveMinimum": 0},
            "gross_margin_pct": {"type": "number", "exclusiveMinimum": 0, "maximum": 100},
            "monthly_churn_pct": {"type": "number", "exclusiveMinimum": 0, "maximum": 100},
            "cac": {"type": "number", "exclusiveMinimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["ltv", "ltv_cac_ratio", "payback_months"],
        "properties": {"ltv": {"type": "number"}, "ltv_cac_ratio": {"type": "number"}, "payback_months": {"type": "number"}},
    },
})
def saas_unit_economics(
    monthly_arpu: float, gross_margin_pct: float, monthly_churn_pct: float, cac: float
) -> dict[str, Any]:
    gm = gross_margin_pct / 100.0
    churn = monthly_churn_pct / 100.0
    monthly_gp = monthly_arpu * gm
    ltv = monthly_gp / churn
    return {
        "ltv": round(ltv, 2),
        "ltv_cac_ratio": round(ltv / cac, 2),
        "payback_months": round(cac / monthly_gp, 2),
    }
