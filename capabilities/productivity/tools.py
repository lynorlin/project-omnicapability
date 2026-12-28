"""Everyday Productivity department capabilities (scheduling, iCal, budgeting, recipes, ATS, packing)."""

from __future__ import annotations

import re
from datetime import datetime, timedelta
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "productivity.schedule.timetable_pack",
    "name": "Priority Daily Timetable Scheduler",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "time_tasks",
    "description": "Pack prioritized tasks with durations into available daily time windows without overlaps.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Priority greedy interval packing"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["tasks", "start_hour", "end_hour"],
        "properties": {
            "tasks": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "required": ["title", "minutes"],
                    "properties": {
                        "title": {"type": "string"},
                        "minutes": {"type": "integer", "minimum": 5},
                        "priority": {"type": "integer"},
                    },
                },
            },
            "start_hour": {"type": "integer", "minimum": 0, "maximum": 23},
            "end_hour": {"type": "integer", "minimum": 1, "maximum": 24},
            "break_minutes": {"type": "integer", "minimum": 0, "maximum": 60},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["scheduled", "unscheduled"],
        "properties": {"scheduled": {"type": "array"}, "unscheduled": {"type": "array"}},
    },
})
def timetable_pack(
    tasks: list[dict[str, Any]],
    start_hour: int = 9,
    end_hour: int = 17,
    break_minutes: int = 10,
) -> dict[str, Any]:
    ordered = sorted(tasks, key=lambda t: (-int(t.get("priority", 1)), int(t["minutes"])))
    cur_min = start_hour * 60
    limit_min = end_hour * 60
    scheduled: list[dict[str, Any]] = []
    unscheduled: list[str] = []
    for t in ordered:
        dur = int(t["minutes"])
        if cur_min + dur <= limit_min:
            sh, sm = divmod(cur_min, 60)
            eh, em = divmod(cur_min + dur, 60)
            scheduled.append({"title": t["title"], "start": f"{sh:02d}:{sm:02d}", "end": f"{eh:02d}:{em:02d}"})
            cur_min += dur + break_minutes
        else:
            unscheduled.append(t["title"])
    return {"scheduled": scheduled, "unscheduled": unscheduled}


@capability_tool({
    "tool_id": "productivity.schedule.ical_generate",
    "name": "RFC 5545 iCalendar (.ics) Event Generator",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "time_tasks",
    "description": "Generate a standard RFC 5545 .ics calendar VEVENT block from event title, start ISO time, and duration.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RFC 5545 iCalendar"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["summary", "start_iso", "duration_minutes"],
        "properties": {
            "summary": {"type": "string", "minLength": 1},
            "start_iso": {"type": "string"},
            "duration_minutes": {"type": "integer", "minimum": 5},
            "location": {"type": "string"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["ics_content"],
        "properties": {"ics_content": {"type": "string"}},
    },
})
def ical_generate(summary: str, start_iso: str, duration_minutes: int, location: str = "") -> dict[str, Any]:
    dt_start = datetime.fromisoformat(start_iso)
    dt_end = dt_start + timedelta(minutes=duration_minutes)
    fmt = "%Y%m%dT%H%M%S"
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Project Omnicapability//EN",
        "BEGIN:VEVENT",
        f"SUMMARY:{summary}",
        f"DTSTART:{dt_start.strftime(fmt)}",
        f"DTEND:{dt_end.strftime(fmt)}",
    ]
    if location:
        lines.append(f"LOCATION:{location}")
    lines.extend(["END:VEVENT", "END:VCALENDAR"])
    return {"ics_content": "\r\n".join(lines)}


@capability_tool({
    "tool_id": "productivity.finance.budget_50_30_20",
    "name": "Personal Budget Analyzer (50/30/20)",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "personal_finance_home",
    "description": "Compare categorized personal expenses (needs, wants, savings) against income using the 50/30/20 rule.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Standard personal budgeting ratios"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["monthly_income", "needs", "wants", "savings"],
        "properties": {
            "monthly_income": {"type": "number", "exclusiveMinimum": 0},
            "needs": {"type": "number", "minimum": 0},
            "wants": {"type": "number", "minimum": 0},
            "savings": {"type": "number", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["actual_shares", "target_amounts", "surplus_or_deficit"],
        "properties": {
            "actual_shares": {"type": "object"},
            "target_amounts": {"type": "object"},
            "surplus_or_deficit": {"type": "number"},
        },
    },
})
def budget_50_30_20(monthly_income: float, needs: float, wants: float, savings: float) -> dict[str, Any]:
    total = needs + wants + savings
    return {
        "actual_shares": {
            "needs_pct": round(needs / monthly_income * 100, 2),
            "wants_pct": round(wants / monthly_income * 100, 2),
            "savings_pct": round(savings / monthly_income * 100, 2),
        },
        "target_amounts": {
            "needs": round(monthly_income * 0.50, 2),
            "wants": round(monthly_income * 0.30, 2),
            "savings": round(monthly_income * 0.20, 2),
        },
        "surplus_or_deficit": round(monthly_income - total, 2),
    }


@capability_tool({
    "tool_id": "productivity.finance.subscription_audit",
    "name": "Recurring Subscription Cost Auditor",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "personal_finance_home",
    "description": "Normalize recurring subscriptions across weekly, monthly, and annual billing cycles into annualized cost.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Personal cash-flow normalization"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["subscriptions"],
        "properties": {
            "subscriptions": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "required": ["name", "amount", "cycle"],
                    "properties": {
                        "name": {"type": "string"},
                        "amount": {"type": "number", "minimum": 0},
                        "cycle": {"type": "string", "enum": ["weekly", "monthly", "quarterly", "yearly"]},
                    },
                },
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["annual_total", "monthly_average", "items"],
        "properties": {"annual_total": {"type": "number"}, "monthly_average": {"type": "number"}, "items": {"type": "array"}},
    },
})
def subscription_audit(subscriptions: list[dict[str, Any]]) -> dict[str, Any]:
    mult = {"weekly": 52.0, "monthly": 12.0, "quarterly": 4.0, "yearly": 1.0}
    items = []
    annual_total = 0.0
    for s in subscriptions:
        ann = round(float(s["amount"]) * mult[s["cycle"]], 2)
        annual_total += ann
        items.append({"name": s["name"], "annual_cost": ann})
    items.sort(key=lambda x: -x["annual_cost"])
    return {
        "annual_total": round(annual_total, 2),
        "monthly_average": round(annual_total / 12.0, 2),
        "items": items,
    }


@capability_tool({
    "tool_id": "productivity.kitchen.recipe_scale",
    "name": "Recipe Ingredient Scaler",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "personal_finance_home",
    "description": "Scale recipe ingredient quantities proportionally from base servings to target servings.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Culinary ratio scaling"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["base_servings", "target_servings", "ingredients"],
        "properties": {
            "base_servings": {"type": "number", "exclusiveMinimum": 0},
            "target_servings": {"type": "number", "exclusiveMinimum": 0},
            "ingredients": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "required": ["name", "quantity", "unit"],
                    "properties": {
                        "name": {"type": "string"},
                        "quantity": {"type": "number", "minimum": 0},
                        "unit": {"type": "string"},
                    },
                },
            },
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["scale_factor", "scaled_ingredients"],
        "properties": {"scale_factor": {"type": "number"}, "scaled_ingredients": {"type": "array"}},
    },
})
def recipe_scale(base_servings: float, target_servings: float, ingredients: list[dict[str, Any]]) -> dict[str, Any]:
    factor = target_servings / base_servings
    scaled = [
        {"name": ing["name"], "quantity": round(float(ing["quantity"]) * factor, 3), "unit": ing["unit"]}
        for ing in ingredients
    ]
    return {"scale_factor": round(factor, 4), "scaled_ingredients": scaled}


@capability_tool({
    "tool_id": "productivity.writing.resume_ats_match",
    "name": "Resume-to-Job ATS Keyword Matcher",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "writing_organization",
    "description": "Compare resume text against a job description to compute keyword match percentage and missing target terms.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Information retrieval keyword overlap"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["resume_text", "job_description"],
        "properties": {
            "resume_text": {"type": "string", "minLength": 5},
            "job_description": {"type": "string", "minLength": 5},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["match_percent", "matched_keywords", "missing_keywords"],
        "properties": {
            "match_percent": {"type": "number"},
            "matched_keywords": {"type": "array"},
            "missing_keywords": {"type": "array"},
        },
    },
})
def resume_ats_match(resume_text: str, job_description: str) -> dict[str, Any]:
    stop = {"and", "the", "with", "for", "you", "are", "our", "will", "have", "that", "this", "from"}
    res_toks = {w for w in re.findall(r"[a-z0-9+#]{3,}", resume_text.lower()) if w not in stop}
    job_toks = {w for w in re.findall(r"[a-z0-9+#]{3,}", job_description.lower()) if w not in stop}
    matched = sorted(res_toks & job_toks)
    missing = sorted(job_toks - res_toks)
    pct = round((len(matched) / len(job_toks)) * 100.0, 2) if job_toks else 0.0
    return {"match_percent": pct, "matched_keywords": matched, "missing_keywords": missing[:25]}


@capability_tool({
    "tool_id": "productivity.travel.packing_checklist",
    "name": "Trip Packing Checklist Generator",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "personal_finance_home",
    "description": "Generate a deterministic packing checklist scaled by trip length, climate, and trip purpose.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Structured travel checklist rules"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["days", "climate"],
        "properties": {
            "days": {"type": "integer", "minimum": 1, "maximum": 60},
            "climate": {"type": "string", "enum": ["warm", "temperate", "cold", "rainy"]},
            "work_trip": {"type": "boolean"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["items", "total_items"],
        "properties": {"items": {"type": "array"}, "total_items": {"type": "integer"}},
    },
})
def packing_checklist(days: int, climate: str, work_trip: bool = False) -> dict[str, Any]:
    shirts = min(days + 1, 10)
    items = [
        {"category": "essentials", "item": "ID / Passport & Wallet", "qty": 1},
        {"category": "essentials", "item": "Phone + Charger", "qty": 1},
        {"category": "clothing", "item": "Tops / Shirts", "qty": shirts},
        {"category": "clothing", "item": "Undergarments & Socks", "qty": min(days + 1, 12)},
    ]
    if climate in ("cold", "rainy"):
        items.append({"category": "outerwear", "item": "Insulated or Waterproof Jacket", "qty": 1})
    if climate == "rainy":
        items.append({"category": "outerwear", "item": "Compact Umbrella", "qty": 1})
    if work_trip:
        items.append({"category": "work", "item": "Laptop + Power Adapter", "qty": 1})
    return {"items": items, "total_items": len(items)}


@capability_tool({
    "tool_id": "productivity.text.duplicate_lines",
    "name": "Order-Preserving Line Deduplicator",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "writing_organization",
    "description": "Remove duplicate lines from text while preserving first-seen order and reporting removed line counts.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Order-preserving set deduplication"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text"],
        "properties": {"text": {"type": "string"}, "case_sensitive": {"type": "boolean"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["cleaned_text", "unique_count", "removed_count"],
        "properties": {"cleaned_text": {"type": "string"}, "unique_count": {"type": "integer"}, "removed_count": {"type": "integer"}},
    },
})
def duplicate_lines(text: str, case_sensitive: bool = True) -> dict[str, Any]:
    seen: set[str] = set()
    kept: list[str] = []
    removed = 0
    for ln in text.splitlines():
        key = ln if case_sensitive else ln.lower()
        if key in seen:
            removed += 1
        else:
            seen.add(key)
            kept.append(ln)
    return {"cleaned_text": "\n".join(kept), "unique_count": len(kept), "removed_count": removed}
