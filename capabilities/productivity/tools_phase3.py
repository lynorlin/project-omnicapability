"""Phase 3 expanded verified capabilities for Everyday Productivity."""

from __future__ import annotations

import math
import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "productivity.meetings.agenda_timebox",
    "name": "Proportional Meeting Agenda Timebox Scheduler",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "scheduling",
    "description": "Distribute total meeting minutes across weighted agenda topics with minute offsets.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Structured Timeboxed Meeting Facilitation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["total_minutes", "topics"],
        "properties": {
            "total_minutes": {"type": "integer", "minimum": 5},
            "topics": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["title", "weight"]}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["schedule", "allocated_minutes"],
        "properties": {"schedule": {"type": "array"}, "allocated_minutes": {"type": "integer"}},
    },
})
def agenda_timebox(total_minutes: int, topics: list[dict[str, Any]]) -> dict[str, Any]:
    """Allocate integer meeting minutes proportionally across agenda topics."""
    tot_w = sum(max(0.1, float(t["weight"])) for t in topics)
    allocs = [max(1, round((max(0.1, float(t["weight"])) / tot_w) * total_minutes)) for t in topics]
    diff = total_minutes - sum(allocs)
    if allocs:
        allocs[0] = max(1, allocs[0] + diff)
    cursor = 0
    sched = []
    for t, mins in zip(topics, allocs):
        sched.append({"title": t["title"], "minutes": mins, "start_min": cursor, "end_min": cursor + mins})
        cursor += mins
    return {"schedule": sched, "allocated_minutes": cursor}


@capability_tool({
    "tool_id": "productivity.finance.debt_avalanche_plan",
    "name": "Debt Avalanche vs Snowball Interest Comparison",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "personal_finance",
    "description": "Compare total months and total interest paid under Avalanche (highest APR first) vs Snowball (lowest balance first).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Consumer Debt Amortization Optimization"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["debts", "monthly_budget"],
        "properties": {
            "debts": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["name", "balance", "apr_pct", "min_payment"]}},
            "monthly_budget": {"type": "number", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["avalanche_months", "avalanche_interest", "snowball_interest", "interest_saved"],
        "properties": {
            "avalanche_months": {"type": "integer"},
            "avalanche_interest": {"type": "number"},
            "snowball_interest": {"type": "number"},
            "interest_saved": {"type": "number"},
        },
    },
})
def debt_avalanche_plan(debts: list[dict[str, Any]], monthly_budget: float) -> dict[str, Any]:
    """Simulate exact monthly debt payoff comparing avalanche and snowball orders."""
    min_sum = sum(float(d["min_payment"]) for d in debts)
    if monthly_budget < min_sum:
        raise ValueError("monthly_budget must at least cover the sum of minimum payments.")

    def _sim(order_by: str) -> tuple[int, float]:
        state = [dict(d, bal=float(d["balance"])) for d in debts]
        tot_interest = 0.0
        months = 0
        while any(s["bal"] > 1e-4 for s in state) and months < 600:
            months += 1
            for s in state:
                if s["bal"] > 0:
                    intr = s["bal"] * (float(s["apr_pct"]) / 100.0 / 12.0)
                    s["bal"] += intr
                    tot_interest += intr
            rem = monthly_budget
            for s in state:
                if s["bal"] > 0:
                    pay = min(s["bal"], float(s["min_payment"]))
                    s["bal"] -= pay
                    rem -= pay
            ordered = sorted(
                (s for s in state if s["bal"] > 1e-4),
                key=(lambda s: -float(s["apr_pct"])) if order_by == "avalanche" else (lambda s: s["bal"]),
            )
            for s in ordered:
                if rem <= 1e-4:
                    break
                pay = min(s["bal"], rem)
                s["bal"] -= pay
                rem -= pay
        return months, round(tot_interest, 2)

    av_m, av_i = _sim("avalanche")
    _, sn_i = _sim("snowball")
    return {
        "avalanche_months": av_m,
        "avalanche_interest": av_i,
        "snowball_interest": sn_i,
        "interest_saved": round(sn_i - av_i, 2),
    }


@capability_tool({
    "tool_id": "productivity.writing.reading_time_stats",
    "name": "Document Reading & Speaking Duration Estimator",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "notes_writing",
    "description": "Compute exact word count, silent reading minutes (238 WPM), spoken talk minutes (135 WPM), and paragraph count.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Brysbaert (2019) Silent Reading Speed Meta-Analysis"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text"],
        "properties": {"text": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["word_count", "reading_minutes", "speaking_minutes", "paragraph_count"],
        "properties": {"word_count": {"type": "integer"}, "reading_minutes": {"type": "number"}, "speaking_minutes": {"type": "number"}, "paragraph_count": {"type": "integer"}},
    },
})
def reading_time_stats(text: str) -> dict[str, Any]:
    """Estimate reading and presentation speaking durations cleanly."""
    words = re.findall(r"\b[\w'-]+\b", text)
    paras = [p for p in re.split(r"\r?\n\s*\r?\n", text.strip()) if p.strip()]
    wc = len(words)
    return {
        "word_count": wc,
        "reading_minutes": round(wc / 238.0, 2),
        "speaking_minutes": round(wc / 135.0, 2),
        "paragraph_count": len(paras),
    }


@capability_tool({
    "tool_id": "productivity.tasks.eisenhower_prioritize",
    "name": "Eisenhower Matrix Task Quadrant Classifier",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "scheduling",
    "description": "Classify backlog tasks into Do First, Schedule, Delegate, or Eliminate buckets by urgency and importance.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Eisenhower Decision Matrix Prioritization"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["tasks"],
        "properties": {
            "tasks": {
                "type": "array",
                "minItems": 1,
                "items": {"type": "object", "required": ["title", "urgent", "important"], "properties": {"title": {"type": "string"}, "urgent": {"type": "boolean"}, "important": {"type": "boolean"}}},
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["do_first", "schedule", "delegate", "eliminate"],
        "properties": {
            "do_first": {"type": "array", "items": {"type": "string"}},
            "schedule": {"type": "array", "items": {"type": "string"}},
            "delegate": {"type": "array", "items": {"type": "string"}},
            "eliminate": {"type": "array", "items": {"type": "string"}},
        },
    },
})
def eisenhower_prioritize(tasks: list[dict[str, Any]]) -> dict[str, Any]:
    """Bucket tasks into the four Eisenhower priority quadrants."""
    do_first, schedule, delegate, eliminate = [], [], [], []
    for t in tasks:
        title = str(t["title"])
        u, imp = bool(t["urgent"]), bool(t["important"])
        if u and imp:
            do_first.append(title)
        elif imp and not u:
            schedule.append(title)
        elif u and not imp:
            delegate.append(title)
        else:
            eliminate.append(title)
    return {"do_first": do_first, "schedule": schedule, "delegate": delegate, "eliminate": eliminate}


@capability_tool({
    "tool_id": "productivity.notes.wikilink_graph_audit",
    "name": "Obsidian Markdown Wikilink Broken-Link Auditor",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "notes_writing",
    "description": "Scan a mapping of Obsidian note names -> Markdown bodies to find unresolved [[wikilinks]] and orphan notes.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Obsidian Flavored Markdown Wikilink Graph Audit"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["notes"],
        "properties": {"notes": {"type": "object"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["note_count", "broken_links", "orphan_notes"],
        "properties": {"note_count": {"type": "integer"}, "broken_links": {"type": "array"}, "orphan_notes": {"type": "array"}},
    },
})
def wikilink_graph_audit(notes: dict[str, str]) -> dict[str, Any]:
    """Verify internal [[Note]] wikilinks across Markdown notes."""
    if not notes:
        raise ValueError("notes mapping must not be empty.")
    known = set(notes.keys())
    inbound: set[str] = set()
    broken: list[str] = []
    pat = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]+)?(?:\|[^\]]+)?\]\]")
    for note_name, body in notes.items():
        for target in pat.findall(str(body)):
            clean = target.strip()
            if clean in known:
                inbound.add(clean)
            else:
                broken.append(f"{note_name} -> [[{clean}]]")
    orphans = sorted(known - inbound)
    return {"note_count": len(known), "broken_links": broken, "orphan_notes": orphans}


@capability_tool({
    "tool_id": "productivity.health.ergonomic_break_plan",
    "name": "Workday Eye & Movement Break Scheduler",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "scheduling",
    "description": "Generate 20-20-20 eye micro-breaks and hourly stretch intervals across a deep-work session.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["AOA 20-20-20 Ergonomic Workday Cadence"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["session_minutes"],
        "properties": {"session_minutes": {"type": "integer", "minimum": 20, "maximum": 720}},
    },
    "output_schema": {
        "type": "object",
        "required": ["eye_breaks", "stretch_breaks"],
        "properties": {"eye_breaks": {"type": "array", "items": {"type": "integer"}}, "stretch_breaks": {"type": "array", "items": {"type": "integer"}}},
    },
})
def ergonomic_break_plan(session_minutes: int) -> dict[str, Any]:
    """Schedule 20-minute micro-breaks and 60-minute movement breaks cleanly."""
    return {
        "eye_breaks": list(range(20, session_minutes + 1, 20)),
        "stretch_breaks": list(range(60, session_minutes + 1, 60)),
    }
