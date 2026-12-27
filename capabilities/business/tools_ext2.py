"""Business and Finance Phase 2C capabilities (payback period, weighted pipeline, volume discounts, unit price)."""

from __future__ import annotations

from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "business.finance.payback_period",
    "name": "Investment Payback Period Calculator",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "financial_modeling",
    "description": "Compute exact fractional payback period in periods from an initial outlay and periodic cash inflows.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Capital budgeting payback period"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["initial_investment", "cash_inflows"],
        "properties": {
            "initial_investment": {"type": "number", "exclusiveMinimum": 0},
            "cash_inflows": {"type": "array", "items": {"type": "number"}, "minItems": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["recovered", "payback_periods"],
        "properties": {"recovered": {"type": "boolean"}, "payback_periods": {"type": ["number", "null"]}},
    },
})
def payback_period(initial_investment: float, cash_inflows: list[float]) -> dict[str, Any]:
    rem = float(initial_investment)
    for idx, cf in enumerate(cash_inflows):
        if cf >= rem and cf > 0:
            frac = rem / cf
            return {"recovered": True, "payback_periods": round(idx + frac, 4)}
        rem -= cf
    return {"recovered": False, "payback_periods": None}


@capability_tool({
    "tool_id": "business.sales.weighted_pipeline_forecast",
    "name": "Weighted Sales Pipeline Revenue Forecaster",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "planning_analytics",
    "description": "Calculate stage-probability-weighted expected revenue and unweighted pipeline total across deals.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Expected value sales pipeline forecasting"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["deals"],
        "properties": {
            "deals": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "required": ["name", "amount", "probability"],
                    "properties": {
                        "name": {"type": "string"},
                        "amount": {"type": "number", "minimum": 0},
                        "probability": {"type": "number", "minimum": 0, "maximum": 1},
                    },
                },
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["total_pipeline", "weighted_forecast"],
        "properties": {"total_pipeline": {"type": "number"}, "weighted_forecast": {"type": "number"}},
    },
})
def weighted_pipeline_forecast(deals: list[dict[str, Any]]) -> dict[str, Any]:
    tot = sum(float(d["amount"]) for d in deals)
    weighted = sum(float(d["amount"]) * float(d["probability"]) for d in deals)
    return {"total_pipeline": round(tot, 2), "weighted_forecast": round(weighted, 2)}


@capability_tool({
    "tool_id": "business.ops.tiered_volume_pricing",
    "name": "Graduated Volume Tier Pricing Calculator",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "invoicing_ops",
    "description": "Compute total order cost and effective unit price across graduated quantity pricing tiers.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Graduated tier pricing arithmetic"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["units", "tiers"],
        "properties": {
            "units": {"type": "integer", "minimum": 1},
            "tiers": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "required": ["up_to", "unit_price"],
                    "properties": {"up_to": {"type": ["integer", "null"]}, "unit_price": {"type": "number", "minimum": 0}},
                },
            },
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["total_cost", "effective_unit_price"],
        "properties": {"total_cost": {"type": "number"}, "effective_unit_price": {"type": "number"}},
    },
})
def tiered_volume_pricing(units: int, tiers: list[dict[str, Any]]) -> dict[str, Any]:
    rem = units
    prev_cap = 0
    total = 0.0
    for t in tiers:
        if rem <= 0:
            break
        cap = t["up_to"]
        span = rem if cap is None else min(rem, max(0, int(cap) - prev_cap))
        total += span * float(t["unit_price"])
        rem -= span
        if cap is not None:
            prev_cap = int(cap)
    return {"total_cost": round(total, 2), "effective_unit_price": round(total / units, 4)}


@capability_tool({
    "tool_id": "business.ops.unit_price_compare",
    "name": "Procurement Vendor Unit-Cost Comparator",
    "version": "1.0.0",
    "category": "business",
    "subcategory": "invoicing_ops",
    "description": "Normalize vendor quotes across different pack quantities and shipping fees to rank lowest effective unit cost.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Procurement unit-cost normalization"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["quotes"],
        "properties": {
            "quotes": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "required": ["vendor", "price", "units"],
                    "properties": {
                        "vendor": {"type": "string"},
                        "price": {"type": "number", "minimum": 0},
                        "shipping": {"type": "number", "minimum": 0},
                        "units": {"type": "number", "exclusiveMinimum": 0},
                    },
                },
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["ranked", "best_vendor"],
        "properties": {"ranked": {"type": "array"}, "best_vendor": {"type": "string"}},
    },
})
def unit_price_compare(quotes: list[dict[str, Any]]) -> dict[str, Any]:
    ranked = []
    for q in quotes:
        tot = float(q["price"]) + float(q.get("shipping", 0.0))
        ranked.append({"vendor": q["vendor"], "unit_cost": round(tot / float(q["units"]), 4), "total": round(tot, 2)})
    ranked.sort(key=lambda x: x["unit_cost"])
    return {"ranked": ranked, "best_vendor": ranked[0]["vendor"]}
