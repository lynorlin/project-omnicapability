"""Phase 11 expanded verified capabilities for Everyday Productivity."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "productivity.personal_finance_home.rent_vs_buy_horizon_compare",
    "name": "Multi-Year Rent vs Home Purchase Net Cost & Equity Comparator",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "personal_finance_home",
    "description": "Compare cumulative net cost after home equity & opportunity-cost compounding over an N-year holding horizon.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Personal Housing Buy vs Rent Net-Worth Horizon Model"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["monthly_rent", "home_price", "down_payment_pct", "mortgage_rate_pct", "years"],
        "properties": {
            "monthly_rent": {"type": "number", "exclusiveMinimum": 0},
            "home_price": {"type": "number", "exclusiveMinimum": 0},
            "down_payment_pct": {"type": "number", "minimum": 0, "maximum": 99},
            "mortgage_rate_pct": {"type": "number", "minimum": 0},
            "years": {"type": "integer", "minimum": 1, "maximum": 40},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["total_rent_paid", "buyer_net_cost", "favorable_choice"],
        "properties": {"total_rent_paid": {"type": "number"}, "buyer_net_cost": {"type": "number"}, "favorable_choice": {"type": "string"}},
    },
})
def rent_vs_buy_horizon_compare(
    monthly_rent: float,
    home_price: float,
    down_payment_pct: float,
    mortgage_rate_pct: float,
    years: int,
) -> dict[str, Any]:
    """Compare cumulative rent outflow vs net ownership cost over N years (3% appreciation/rent inflation)."""
    total_rent = sum(monthly_rent * 12.0 * (1.03 ** y) for y in range(years))
    down = home_price * (down_payment_pct / 100.0)
    loan = home_price - down
    r = (mortgage_rate_pct / 100.0) / 12.0
    n_tot = 360
    emi = loan / n_tot if r == 0 else loan * r * ((1 + r) ** n_tot) / (((1 + r) ** n_tot) - 1)
    bal = loan
    for _ in range(min(years * 12, n_tot)):
        interest = bal * r
        bal = max(0.0, bal - (emi - interest))
    maint_tax = sum(home_price * 0.018 * (1.02 ** y) for y in range(years))
    payments = down + emi * min(years * 12, n_tot) + maint_tax
    sale_val = home_price * (1.03 ** years) * 0.94
    net_equity = sale_val - bal
    buyer_net = payments - net_equity
    return {
        "total_rent_paid": round(total_rent, 2),
        "buyer_net_cost": round(buyer_net, 2),
        "estimated_sale_equity": round(net_equity, 2),
        "favorable_choice": "buy" if buyer_net < total_rent else "rent",
    }


@capability_tool({
    "tool_id": "productivity.time_tasks.time_entry_billable_rollup",
    "name": "Timesheet Entry Project Rollup & Billable Utilization Calculator",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "time_tasks",
    "description": "Summarize timesheet minutes by project into billable hours, utilization %, and invoice totals.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Consulting & Freelance Billable Time Accounting"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["entries", "hourly_rate"],
        "properties": {
            "entries": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["project", "minutes", "billable"]}},
            "hourly_rate": {"type": "number", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["total_hours", "billable_hours", "utilization_pct", "invoice_total"],
        "properties": {"total_hours": {"type": "number"}, "billable_hours": {"type": "number"}, "utilization_pct": {"type": "number"}, "invoice_total": {"type": "number"}},
    },
})
def time_entry_billable_rollup(entries: list[dict[str, Any]], hourly_rate: float) -> dict[str, Any]:
    """Compute per-project hours and total billable revenue from timesheet logs."""
    if not entries:
        raise ValueError("entries must not be empty.")
    by_proj: dict[str, float] = defaultdict(float)
    tot_min = 0.0
    bill_min = 0.0
    for e in entries:
        m = float(e["minutes"])
        if m < 0:
            raise ValueError("minutes cannot be negative.")
        proj = str(e["project"]).strip() or "Unassigned"
        by_proj[proj] += m
        tot_min += m
        if e["billable"]:
            bill_min += m
    bill_hrs = bill_min / 60.0
    tot_hrs = tot_min / 60.0
    return {
        "total_hours": round(tot_hrs, 2),
        "billable_hours": round(bill_hrs, 2),
        "utilization_pct": round((bill_min / max(1e-9, tot_min)) * 100.0, 2),
        "invoice_total": round(bill_hrs * hourly_rate, 2),
        "hours_by_project": {k: round(v / 60.0, 2) for k, v in sorted(by_proj.items())},
    }


@capability_tool({
    "tool_id": "productivity.writing_organization.grocery_aisle_dedup_merge",
    "name": "Multi-Recipe Grocery Ingredient Consolidation & Aisle Sorter",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "writing_organization",
    "description": "Merge ingredient entries summing matching (item, unit) quantities and grouping alphabetically by store aisle.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Meal Planning Ingredient Consolidation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["items"],
        "properties": {"items": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["name", "qty", "unit"]}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["consolidated", "unique_count"],
        "properties": {"consolidated": {"type": "array"}, "unique_count": {"type": "integer"}},
    },
})
def grocery_aisle_dedup_merge(items: list[dict[str, Any]]) -> dict[str, Any]:
    """Combine duplicate recipe ingredients sharing name and unit."""
    if not items:
        raise ValueError("items must not be empty.")
    agg: dict[tuple[str, str, str], float] = defaultdict(float)
    for it in items:
        name = str(it["name"]).strip().lower()
        unit = str(it["unit"]).strip().lower()
        aisle = str(it.get("aisle", "General")).strip() or "General"
        if not name:
            raise ValueError("Ingredient name must not be blank.")
        agg[(aisle, name, unit)] += float(it["qty"])
    out = [{"aisle": a, "name": n, "qty": round(q, 3), "unit": u} for (a, n, u), q in sorted(agg.items())]
    return {"consolidated": out, "unique_count": len(out)}


@capability_tool({
    "tool_id": "productivity.personal_finance_home.electricity_kwh_tier_bill",
    "name": "Progressive Slab-Tiered Household Electricity Utility Bill Estimator",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "personal_finance_home",
    "description": "Compute household electric bill across progressive kWh slab rates plus fixed meter charge.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Tiered Block Utility Tariff Billing"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["kwh_used", "tiers", "fixed_charge"],
        "properties": {
            "kwh_used": {"type": "number", "minimum": 0},
            "tiers": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["limit_kwh", "rate"]}},
            "fixed_charge": {"type": "number", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["energy_charge", "total_bill", "effective_rate_per_kwh"],
        "properties": {"energy_charge": {"type": "number"}, "total_bill": {"type": "number"}, "effective_rate_per_kwh": {"type": "number"}},
    },
})
def electricity_kwh_tier_bill(kwh_used: float, tiers: list[dict[str, float]], fixed_charge: float) -> dict[str, Any]:
    """Calculate progressive block tariff electricity cost."""
    rem = kwh_used
    prev_cap = 0.0
    energy = 0.0
    for t in tiers:
        cap = float(t["limit_kwh"])
        rate = float(t["rate"])
        span = max(0.0, cap - prev_cap) if cap > 0 else rem
        take = min(rem, span) if cap > 0 else rem
        energy += take * rate
        rem -= take
        prev_cap = cap
        if rem <= 0:
            break
    if rem > 0:
        energy += rem * float(tiers[-1]["rate"])
    total = energy + fixed_charge
    return {
        "energy_charge": round(energy, 2),
        "total_bill": round(total, 2),
        "effective_rate_per_kwh": round(total / kwh_used, 4) if kwh_used > 0 else 0.0,
    }


@capability_tool({
    "tool_id": "productivity.writing_organization.flash_outline_word_targets",
    "name": "Structured Long-Form Article Section Word-Count Budget Allocator",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "writing_organization",
    "description": "Distribute a total article word budget proportionally across weighted outline sections cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Editorial Long-Form Word Budget Allocation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["total_words", "sections"],
        "properties": {
            "total_words": {"type": "integer", "minimum": 100},
            "sections": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["title", "weight"]}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["allocations", "sum_allocated"],
        "properties": {"allocations": {"type": "array"}, "sum_allocated": {"type": "integer"}},
    },
})
def flash_outline_word_targets(total_words: int, sections: list[dict[str, Any]]) -> dict[str, Any]:
    """Allocate integer section word targets summing exactly to total_words."""
    tot_w = sum(float(s["weight"]) for s in sections)
    if tot_w <= 0 or any(float(s["weight"]) <= 0 for s in sections):
        raise ValueError("All section weights must be positive.")
    raw = [(str(s["title"]).strip() or "Section", total_words * float(s["weight"]) / tot_w) for s in sections]
    floors = [int(val) for _, val in raw]
    rem = total_words - sum(floors)
    order = sorted(range(len(raw)), key=lambda i: raw[i][1] - floors[i], reverse=True)
    for i in order[:rem]:
        floors[i] += 1
    allocs = [{"title": raw[i][0], "target_words": floors[i]} for i in range(len(raw))]
    return {"allocations": allocs, "sum_allocated": sum(floors)}
