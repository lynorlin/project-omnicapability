"""Phase 8 expanded verified capabilities for Everyday Productivity."""

from __future__ import annotations

from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "productivity.personal_finance_home.debt_snowball_vs_avalanche",
    "name": "Debt Snowball vs Avalanche Payoff Interest & Months Comparator",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "personal_finance_home",
    "description": "Simulate month-by-month debt payoff comparing smallest-balance Snowball vs highest-APR Avalanche total interest.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Consumer Debt Snowball vs Avalanche Amortization Simulation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["debts", "monthly_budget"],
        "properties": {
            "debts": {"type": "array", "minItems": 2, "items": {"type": "object", "required": ["name", "balance", "apr_pct", "min_payment"]}},
            "monthly_budget": {"type": "number", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["avalanche_interest", "snowball_interest", "avalanche_savings"],
        "properties": {"avalanche_interest": {"type": "number"}, "snowball_interest": {"type": "number"}, "avalanche_savings": {"type": "number"}},
    },
})
def debt_snowball_vs_avalanche(debts: list[dict[str, Any]], monthly_budget: float) -> dict[str, Any]:
    """Compare total interest paid under Avalanche vs Snowball strategies."""
    min_sum = sum(float(d["min_payment"]) for d in debts)
    if monthly_budget < min_sum:
        raise ValueError("monthly_budget is below total minimum payments.")

    def _sim(key_fn) -> float:
        state = [{"bal": float(d["balance"]), "r": float(d["apr_pct"]) / 1200.0, "min": float(d["min_payment"])} for d in debts]
        tot_int = 0.0
        for _ in range(600):
            active = [s for s in state if s["bal"] > 1e-6]
            if not active:
                break
            budget = monthly_budget
            for s in active:
                intr = s["bal"] * s["r"]
                tot_int += intr
                s["bal"] += intr
            for s in active:
                pay = min(s["bal"], s["min"])
                s["bal"] -= pay
                budget -= pay
            rem = [s for s in active if s["bal"] > 1e-6]
            rem.sort(key=key_fn)
            for s in rem:
                if budget <= 1e-9:
                    break
                extra = min(s["bal"], budget)
                s["bal"] -= extra
                budget -= extra
        return tot_int

    av = _sim(lambda s: -s["r"])
    sn = _sim(lambda s: s["bal"])
    return {
        "avalanche_interest": round(av, 2),
        "snowball_interest": round(sn, 2),
        "avalanche_savings": round(max(0.0, sn - av), 2),
    }


@capability_tool({
    "tool_id": "productivity.time_tasks.timeblock_utilization_audit",
    "name": "Calendar Deep-Work Focus vs Meeting Fragmentation Audit",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "time_tasks",
    "description": "Summarize daily calendar blocks into deep_work vs meeting minutes and flag maker-schedule focus share %.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Maker Schedule Deep-Work Time Allocation Audit"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["blocks", "workday_minutes"],
        "properties": {
            "blocks": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["kind", "minutes"]}},
            "workday_minutes": {"type": "integer", "minimum": 60},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["deep_work_pct", "meeting_pct", "unscheduled_minutes"],
        "properties": {"deep_work_pct": {"type": "number"}, "meeting_pct": {"type": "number"}, "unscheduled_minutes": {"type": "number"}},
    },
})
def timeblock_utilization_audit(blocks: list[dict[str, Any]], workday_minutes: int) -> dict[str, Any]:
    """Compute deep-work focus share vs meeting fragmentation percentage."""
    deep = sum(float(b["minutes"]) for b in blocks if b["kind"] == "deep_work")
    meet = sum(float(b["minutes"]) for b in blocks if b["kind"] == "meeting")
    rem = max(0.0, workday_minutes - deep - meet)
    return {
        "deep_work_pct": round((deep / workday_minutes) * 100.0, 2),
        "meeting_pct": round((meet / workday_minutes) * 100.0, 2),
        "unscheduled_minutes": round(rem, 1),
    }


@capability_tool({
    "tool_id": "productivity.writing_organization.kanban_wip_limit_check",
    "name": "Kanban Column WIP Limit & Aging Stalled-Card Auditor",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "writing_organization",
    "description": "Audit Kanban board columns against WIP limits and flag in-progress cards aging past stale_days cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Kanban Work-In-Progress Limits & Little's Law Flow"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["columns", "stale_days"],
        "properties": {
            "columns": {"type": "object", "minProperties": 1},
            "stale_days": {"type": "integer", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["wip_breaches", "stalled_cards", "healthy_flow"],
        "properties": {"wip_breaches": {"type": "array"}, "stalled_cards": {"type": "array"}, "healthy_flow": {"type": "boolean"}},
    },
})
def kanban_wip_limit_check(columns: dict[str, dict[str, Any]], stale_days: int) -> dict[str, Any]:
    """Check Kanban column WIP caps and flag aged stalled tasks."""
    if not columns:
        raise ValueError("Kanban columns mapping must not be empty.")
    wip_breaches: list[str] = []
    stalled: list[str] = []
    for cname, spec in sorted(columns.items()):
        cards = spec.get("cards", [])
        limit = spec.get("wip_limit")
        if limit is not None and len(cards) > int(limit):
            wip_breaches.append(cname)
        for c in cards:
            if int(c.get("age_days", 0)) >= stale_days:
                stalled.append(str(c["id"]))
    return {"wip_breaches": wip_breaches, "stalled_cards": stalled, "healthy_flow": not wip_breaches and not stalled}


@capability_tool({
    "tool_id": "productivity.personal_finance_home.tip_tax_bill_split_exact",
    "name": "Cent-Exact Tax+Tip Proportional Itemized Bill Splitter",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "personal_finance_home",
    "description": "Split tax and tip proportionally across participant subtotals using largest-remainder cent reconciliation so shares sum exactly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Hamilton Largest-Remainder Cent-Exact Bill Splitting"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["subtotals", "tax_amount", "tip_amount"],
        "properties": {
            "subtotals": {"type": "object", "minProperties": 1},
            "tax_amount": {"type": "number", "minimum": 0},
            "tip_amount": {"type": "number", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["shares", "grand_total"],
        "properties": {"shares": {"type": "object"}, "grand_total": {"type": "number"}},
    },
})
def tip_tax_bill_split_exact(
    subtotals: dict[str, float], tax_amount: float, tip_amount: float
) -> dict[str, Any]:
    """Allocate shared tax and tip proportionally with exact cent reconciliation."""
    base_sum = sum(float(v) for v in subtotals.values())
    if base_sum <= 0:
        raise ValueError("Participant subtotals sum must be positive.")
    total_cents = round((base_sum + tax_amount + tip_amount) * 100)
    raw = [(k, (float(v) / base_sum) * total_cents) for k, v in sorted(subtotals.items())]
    floored = {k: int(val) for k, val in raw}
    rem = total_cents - sum(floored.values())
    for k, _ in sorted(raw, key=lambda kv: kv[1] - int(kv[1]), reverse=True)[:rem]:
        floored[k] += 1
    return {"shares": {k: round(c / 100.0, 2) for k, c in floored.items()}, "grand_total": round(total_cents / 100.0, 2)}
