"""Phase 6 expanded verified capabilities for Everyday Productivity."""

from __future__ import annotations

import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "productivity.finance.subscription_annual_rollup",
    "name": "Mixed-Cadence Recurring Subscription Spend Rollup",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "personal_finance",
    "description": "Normalize weekly, monthly, quarterly, and annual subscriptions into total yearly cost and monthly equivalent.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Personal Cashflow Annualized Subscription Accounting"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["subscriptions"],
        "properties": {
            "subscriptions": {
                "type": "array",
                "minItems": 1,
                "items": {"type": "object", "required": ["name", "amount", "cadence"]},
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["total_annual_cost", "monthly_equivalent", "most_expensive"],
        "properties": {"total_annual_cost": {"type": "number"}, "monthly_equivalent": {"type": "number"}, "most_expensive": {"type": "string"}},
    },
})
def subscription_annual_rollup(subscriptions: list[dict[str, Any]]) -> dict[str, Any]:
    """Annualize mixed-frequency subscription charges cleanly."""
    mult = {"weekly": 52.0, "monthly": 12.0, "quarterly": 4.0, "annual": 1.0}
    annual_items = []
    for s in subscriptions:
        cad = str(s["cadence"]).lower()
        if cad not in mult:
            raise ValueError(f"Unsupported cadence: {cad!r}")
        annual_items.append((float(s["amount"]) * mult[cad], str(s["name"])))
    tot = sum(a for a, _ in annual_items)
    top_name = max(annual_items, key=lambda x: x[0])[1]
    return {"total_annual_cost": round(tot, 2), "monthly_equivalent": round(tot / 12.0, 2), "most_expensive": top_name}


@capability_tool({
    "tool_id": "productivity.schedule.pomodoro_block_pack",
    "name": "Pomodoro Deep-Work Session & Break Timeline Builder",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "scheduling",
    "description": "Generate alternating 25-min focus and 5-min short / 15-min long break blocks starting at a given minute.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Cirillo Pomodoro Technique Timing Structure"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["cycles", "start_hour_min"],
        "properties": {
            "cycles": {"type": "integer", "minimum": 1, "maximum": 12},
            "start_hour_min": {"type": "string", "minLength": 4},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["blocks", "total_focus_minutes"],
        "properties": {"blocks": {"type": "array"}, "total_focus_minutes": {"type": "integer"}},
    },
})
def pomodoro_block_pack(cycles: int, start_hour_min: str) -> dict[str, Any]:
    """Schedule exact Pomodoro focus/break intervals cleanly."""
    h, m = [int(x) for x in start_hour_min.strip().split(":")]
    cur = h * 60 + m

    def _fmt(mins: int) -> str:
        hh, mm = divmod(mins % 1440, 60)
        return f"{hh:02d}:{mm:02d}"

    blocks = []
    for c in range(1, cycles + 1):
        blocks.append({"kind": "focus", "cycle": c, "start": _fmt(cur), "end": _fmt(cur + 25)})
        cur += 25
        if c < cycles:
            brk = 15 if c % 4 == 0 else 5
            blocks.append({"kind": "long_break" if brk == 15 else "short_break", "start": _fmt(cur), "end": _fmt(cur + brk)})
            cur += brk
    return {"blocks": blocks, "total_focus_minutes": cycles * 25}


@capability_tool({
    "tool_id": "productivity.travel.timezone_meeting_overlap",
    "name": "Multi-Timezone Working-Hours Meeting Overlap Finder",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "scheduling",
    "description": "Find overlapping UTC hours during which all global participants fall inside [work_start..work_end] local hours.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Distributed Team UTC Working-Hour Intersection"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["utc_offsets_hours"],
        "properties": {
            "utc_offsets_hours": {"type": "array", "minItems": 2, "items": {"type": "number", "minimum": -12, "maximum": 14}},
            "work_start_hour": {"type": "integer", "minimum": 0, "maximum": 23},
            "work_end_hour": {"type": "integer", "minimum": 1, "maximum": 23},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["overlap_utc_hours", "has_overlap"],
        "properties": {"overlap_utc_hours": {"type": "array", "items": {"type": "integer"}}, "has_overlap": {"type": "boolean"}},
    },
})
def timezone_meeting_overlap(
    utc_offsets_hours: list[float], work_start_hour: int = 9, work_end_hour: int = 18
) -> dict[str, Any]:
    """Compute common working UTC hours across distributed timezones."""
    shared = []
    for utc_h in range(24):
        if all(work_start_hour <= ((utc_h + off) % 24) < work_end_hour for off in utc_offsets_hours):
            shared.append(utc_h)
    return {"overlap_utc_hours": shared, "has_overlap": len(shared) > 0}


@capability_tool({
    "tool_id": "productivity.notes.action_item_extract",
    "name": "Markdown Open Task & Owner Action Extractor",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "notes_writing",
    "description": "Extract unchecked Markdown '- [ ]' items along with inline @owner tags into structured action records.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Meeting Notes Markdown Task Extraction"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["markdown"],
        "properties": {"markdown": {"type": "string", "minLength": 4}},
    },
    "output_schema": {
        "type": "object",
        "required": ["open_count", "action_items"],
        "properties": {"open_count": {"type": "integer"}, "action_items": {"type": "array"}},
    },
})
def action_item_extract(markdown: str) -> dict[str, Any]:
    """Parse open Markdown checkboxes and @owner mentions cleanly."""
    items = []
    for line in markdown.splitlines():
        m = re.match(r"^\s*[-*]\s+\[\s\]\s+(.+)$", line)
        if m:
            body = m.group(1).strip()
            owners = re.findall(r"@([A-Za-z0-9_.-]+)", body)
            items.append({"text": body, "owners": owners})
    return {"open_count": len(items), "action_items": items}
