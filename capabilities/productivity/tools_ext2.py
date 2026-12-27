"""Everyday Productivity Phase 2C capabilities (checklists, timezone math, reading pace, expense split)."""

from __future__ import annotations

import math
import re
from datetime import datetime, timedelta, timezone
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "productivity.tasks.markdown_checklist_stats",
    "name": "Markdown Task Checklist Progress Counter",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "time_tasks",
    "description": "Parse Markdown '- [ ]' and '- [x]' task items and compute completion count, open items, and completion percentage.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["GFM Task List Items"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["markdown"],
        "properties": {"markdown": {"type": "string"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["completed", "pending", "completion_pct"],
        "properties": {"completed": {"type": "integer"}, "pending": {"type": "integer"}, "completion_pct": {"type": "number"}},
    },
})
def markdown_checklist_stats(markdown: str) -> dict[str, Any]:
    done = len(re.findall(r"^\s*[-*]\s+\[[xX]\]", markdown, re.MULTILINE))
    todo = len(re.findall(r"^\s*[-*]\s+\[\s\]", markdown, re.MULTILINE))
    tot = done + todo
    pct = round((done / tot) * 100.0, 2) if tot else 0.0
    return {"completed": done, "pending": todo, "completion_pct": pct}


@capability_tool({
    "tool_id": "productivity.schedule.timezone_offset_convert",
    "name": "UTC Offset Timestamp Converter",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "time_tasks",
    "description": "Convert an ISO timestamp from source UTC hour offset to target UTC hour offset without external tzdata dependencies.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["ISO 8601 Fixed-Offset Time Conversion"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["iso_time", "from_offset_hours", "to_offset_hours"],
        "properties": {
            "iso_time": {"type": "string"},
            "from_offset_hours": {"type": "number", "minimum": -12, "maximum": 14},
            "to_offset_hours": {"type": "number", "minimum": -12, "maximum": 14},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["converted_iso"],
        "properties": {"converted_iso": {"type": "string"}},
    },
})
def timezone_offset_convert(iso_time: str, from_offset_hours: float, to_offset_hours: float) -> dict[str, Any]:
    src_tz = timezone(timedelta(hours=from_offset_hours))
    dst_tz = timezone(timedelta(hours=to_offset_hours))
    dt = datetime.fromisoformat(iso_time)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=src_tz)
    return {"converted_iso": dt.astimezone(dst_tz).isoformat()}


@capability_tool({
    "tool_id": "productivity.study.reading_pace_plan",
    "name": "Book / Course Reading Pace Planner",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "time_tasks",
    "description": "Calculate daily pages/chapters required and estimated daily minutes to finish reading material by a target day count.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Study pacing math"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["total_pages", "days"],
        "properties": {
            "total_pages": {"type": "integer", "minimum": 1},
            "days": {"type": "integer", "minimum": 1},
            "minutes_per_page": {"type": "number", "exclusiveMinimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["pages_per_day", "minutes_per_day"],
        "properties": {"pages_per_day": {"type": "integer"}, "minutes_per_day": {"type": "number"}},
    },
})
def reading_pace_plan(total_pages: int, days: int, minutes_per_page: float = 2.0) -> dict[str, Any]:
    ppd = math.ceil(total_pages / days)
    return {"pages_per_day": ppd, "minutes_per_day": round(ppd * minutes_per_page, 1)}


@capability_tool({
    "tool_id": "productivity.finance.expense_split_settle",
    "name": "Group Expense Equal-Split Settlement Solver",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "personal_finance_home",
    "description": "Compute fair per-person share and minimal debtor->creditor transfer instructions for shared group expenses.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Greedy minimum-cash-flow expense settlement"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["paid_by_person"],
        "properties": {
            "paid_by_person": {"type": "object", "additionalProperties": {"type": "number", "minimum": 0}}
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["per_person_share", "transfers"],
        "properties": {"per_person_share": {"type": "number"}, "transfers": {"type": "array"}},
    },
})
def expense_split_settle(paid_by_person: dict[str, float]) -> dict[str, Any]:
    if not paid_by_person:
        raise ValueError("paid_by_person must not be empty.")
    total = sum(float(v) for v in paid_by_person.values())
    share = total / len(paid_by_person)
    debtors = sorted([[p, share - float(v)] for p, v in paid_by_person.items() if share - float(v) > 1e-6])
    creditors = sorted([[p, float(v) - share] for p, v in paid_by_person.items() if float(v) - share > 1e-6])
    transfers = []
    i, j = 0, 0
    while i < len(debtors) and j < len(creditors):
        amt = min(debtors[i][1], creditors[j][1])
        transfers.append({"from": debtors[i][0], "to": creditors[j][0], "amount": round(amt, 2)})
        debtors[i][1] -= amt
        creditors[j][1] -= amt
        if debtors[i][1] < 1e-6:
            i += 1
        if creditors[j][1] < 1e-6:
            j += 1
    return {"per_person_share": round(share, 2), "transfers": transfers}
