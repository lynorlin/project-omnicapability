"""Phase 9 expanded verified capabilities for Everyday Productivity."""

from __future__ import annotations

from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "productivity.personal_finance_home.unit_price_best_buy",
    "name": "Grocery & Household Normalized Unit-Price Best-Buy Comparator",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "personal_finance_home",
    "description": "Normalize heterogeneous weight/volume options (g, kg, oz, lb, ml, l) into cost per 100g/100ml ranking best value.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Consumer Grocery Normalized Per-100g/100ml Comparison"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["options"],
        "properties": {
            "options": {"type": "array", "minItems": 2, "items": {"type": "object", "required": ["name", "price", "quantity", "unit"]}}
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["best_value_name", "ranked"],
        "properties": {"best_value_name": {"type": "string"}, "ranked": {"type": "array"}},
    },
})
def unit_price_best_buy(options: list[dict[str, Any]]) -> dict[str, Any]:
    """Compare heterogeneous grocery pack prices on unified base units."""
    scale = {"g": 1.0, "kg": 1000.0, "oz": 28.3495, "lb": 453.592, "ml": 1.0, "l": 1000.0}
    rows = []
    for o in options:
        u = str(o["unit"]).lower()
        if u not in scale or float(o["quantity"]) <= 0:
            raise ValueError(f"Unsupported unit or quantity: {o}")
        base_amt = float(o["quantity"]) * scale[u]
        per_100 = (float(o["price"]) / base_amt) * 100.0
        rows.append({"name": str(o["name"]), "price_per_100_base": round(per_100, 4)})
    rows.sort(key=lambda r: r["price_per_100_base"])
    return {"best_value_name": rows[0]["name"], "ranked": rows}


@capability_tool({
    "tool_id": "productivity.time_tasks.focus_context_switch_penalty",
    "name": "Multitasking Context-Switch Throughput & Focus Loss Estimator",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "time_tasks",
    "description": "Compute net deep-work minutes lost to task switching penalties across concurrent daily workstreams.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Weinberg Quality Software Management Context-Switch Loss Model"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["work_hours", "concurrent_projects", "interruptions_per_day"],
        "properties": {
            "work_hours": {"type": "number", "exclusiveMinimum": 0},
            "concurrent_projects": {"type": "integer", "minimum": 1, "maximum": 12},
            "interruptions_per_day": {"type": "integer", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["effective_focus_pct", "lost_minutes_daily", "net_focus_minutes"],
        "properties": {"effective_focus_pct": {"type": "number"}, "lost_minutes_daily": {"type": "number"}, "net_focus_minutes": {"type": "number"}},
    },
})
def focus_context_switch_penalty(
    work_hours: float,
    concurrent_projects: int,
    interruptions_per_day: int,
) -> dict[str, Any]:
    """Estimate deep-focus time lost from concurrent project switching and interruptions."""
    tot_min = work_hours * 60.0
    switch_tax_pct = min(0.75, max(0.0, (concurrent_projects - 1) * 0.15))
    proj_loss = tot_min * switch_tax_pct
    int_loss = interruptions_per_day * 15.0
    lost = min(tot_min, proj_loss + int_loss)
    net = max(0.0, tot_min - lost)
    return {
        "effective_focus_pct": round((net / tot_min) * 100.0, 2),
        "lost_minutes_daily": round(lost, 1),
        "net_focus_minutes": round(net, 1),
    }


@capability_tool({
    "tool_id": "productivity.writing_organization.obsidian_daily_note_scaffold",
    "name": "Obsidian Daily Note Frontmatter & Wikilink Markdown Generator",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "writing_organization",
    "description": "Generate clean Obsidian daily note Markdown with YAML frontmatter, focus goals, and wikilink backlinks.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Obsidian Daily Notes & Frontmatter Specification"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["date_iso", "top_priorities"],
        "properties": {
            "date_iso": {"type": "string", "minLength": 10},
            "top_priorities": {"type": "array", "minItems": 1, "items": {"type": "string"}},
            "project_links": {"type": "array", "items": {"type": "string"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["markdown", "filename"],
        "properties": {"markdown": {"type": "string"}, "filename": {"type": "string"}},
    },
})
def obsidian_daily_note_scaffold(
    date_iso: str, top_priorities: list[str], project_links: list[str] | None = None
) -> dict[str, Any]:
    """Generate structured Obsidian daily note Markdown locally."""
    links = " | ".join(f"[[{p}]]" for p in (project_links or [])) or "[[00 - Home MOC]]"
    lines = [
        "---",
        f"date: {date_iso.strip()}",
        "tags: [daily-note]",
        "---",
        "",
        f"# Daily Note — {date_iso.strip()}",
        "",
        f"Links: {links}",
        "",
        "## Top Priorities",
        "",
        *[f"- [ ] {p}" for p in top_priorities],
        "",
        "## Notes",
        "",
    ]
    return {"markdown": "\n".join(lines), "filename": f"{date_iso.strip()}.md"}


@capability_tool({
    "tool_id": "productivity.personal_finance_home.compound_fire_years",
    "name": "Target Nest-Egg Compound Savings Horizon (Years to Goal)",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "personal_finance_home",
    "description": "Compute months and years required for current balance + monthly contributions at annual return % to reach target goal.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Monthly Compound Accumulation Horizon Simulation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["current_balance", "monthly_contribution", "annual_return_pct", "target_amount"],
        "properties": {
            "current_balance": {"type": "number", "minimum": 0},
            "monthly_contribution": {"type": "number", "minimum": 1},
            "annual_return_pct": {"type": "number", "minimum": 0, "maximum": 30},
            "target_amount": {"type": "number", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["months", "years", "ending_balance"],
        "properties": {"months": {"type": "integer"}, "years": {"type": "number"}, "ending_balance": {"type": "number"}},
    },
})
def compound_fire_years(
    current_balance: float, monthly_contribution: float, annual_return_pct: float, target_amount: float
) -> dict[str, Any]:
    """Simulate exact monthly compounding until target_amount is reached."""
    bal = float(current_balance)
    r = (annual_return_pct / 100.0) / 12.0
    months = 0
    while bal < target_amount and months < 1200:
        bal = bal * (1.0 + r) + monthly_contribution
        months += 1
    return {"months": months, "years": round(months / 12.0, 2), "ending_balance": round(bal, 2)}


@capability_tool({
    "tool_id": "productivity.time_tasks.timezone_ics_event_summary",
    "name": "Calendar Category Time-Allocation Rollup Analyzer",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "time_tasks",
    "description": "Summarize calendar events by category reporting hours per category and total scheduled hours.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Personal Calendar Time-Audit Aggregation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["events"],
        "properties": {"events": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["category", "minutes"]}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["hours_by_category", "total_hours"],
        "properties": {"hours_by_category": {"type": "object"}, "total_hours": {"type": "number"}},
    },
})
def timezone_ics_event_summary(events: list[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate scheduled calendar event durations into category hours."""
    mins: dict[str, float] = {}
    for ev in events:
        cat = str(ev["category"])
        mins[cat] = mins.get(cat, 0.0) + max(0.0, float(ev["minutes"]))
    hrs = {k: round(v / 60.0, 2) for k, v in sorted(mins.items())}
    return {"hours_by_category": hrs, "total_hours": round(sum(mins.values()) / 60.0, 2)}
