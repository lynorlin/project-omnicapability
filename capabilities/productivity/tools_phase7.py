"""Phase 7 expanded verified capabilities for Everyday Productivity."""

from __future__ import annotations

import re
from datetime import date, timedelta
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "productivity.time.workdays_between_dates",
    "name": "Business Workdays Counter with Holiday Exclusions",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "time_tasks",
    "description": "Count business weekdays cleanly between two ISO YYYY-MM-DD dates inclusive while excluding specified holidays.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Calendar Business-Day Counting Algorithm"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["start_date", "end_date"],
        "properties": {
            "start_date": {"type": "string", "minLength": 10},
            "end_date": {"type": "string", "minLength": 10},
            "holidays": {"type": "array", "items": {"type": "string"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["workdays", "weekend_days", "total_calendar_days"],
        "properties": {"workdays": {"type": "integer"}, "weekend_days": {"type": "integer"}, "total_calendar_days": {"type": "integer"}},
    },
})
def workdays_between_dates(
    start_date: str, end_date: str, holidays: list[str] | None = None
) -> dict[str, Any]:
    """Count weekdays minus custom holiday list between two ISO dates."""
    d0 = date.fromisoformat(start_date.strip())
    d1 = date.fromisoformat(end_date.strip())
    if d1 < d0:
        raise ValueError("end_date must not precede start_date.")
    hol = {date.fromisoformat(h.strip()) for h in (holidays or [])}
    work = wknd = 0
    cur = d0
    tot = (d1 - d0).days + 1
    while cur <= d1:
        if cur.weekday() >= 5:
            wknd += 1
        elif cur not in hol:
            work += 1
        cur += timedelta(days=1)
    return {"workdays": work, "weekend_days": wknd, "total_calendar_days": tot}


@capability_tool({
    "tool_id": "productivity.finance.savings_goal_monthly_deposit",
    "name": "Target Savings Goal Monthly Deposit Solver",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "personal_finance_home",
    "description": "Solve exact monthly contribution needed to grow current balance to a target goal over N months at annual APR.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Future-Value Annuity Sinking-Fund Payment Formula"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["goal_amount", "current_balance", "apr_pct", "months"],
        "properties": {
            "goal_amount": {"type": "number", "minimum": 1},
            "current_balance": {"type": "number", "minimum": 0},
            "apr_pct": {"type": "number", "minimum": 0, "maximum": 40},
            "months": {"type": "integer", "minimum": 1, "maximum": 600},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["monthly_deposit", "total_principal_added", "projected_interest"],
        "properties": {"monthly_deposit": {"type": "number"}, "total_principal_added": {"type": "number"}, "projected_interest": {"type": "number"}},
    },
})
def savings_goal_monthly_deposit(
    goal_amount: float, current_balance: float, apr_pct: float, months: int
) -> dict[str, Any]:
    """Compute sinking-fund monthly savings deposit cleanly."""
    r = (apr_pct / 100.0) / 12.0
    if r == 0.0:
        dep = max(0.0, (goal_amount - current_balance) / months)
    else:
        fv_cur = current_balance * ((1.0 + r) ** months)
        rem = max(0.0, goal_amount - fv_cur)
        factor = (((1.0 + r) ** months) - 1.0) / r
        dep = rem / factor
    added = dep * months
    interest = max(0.0, goal_amount - current_balance - added)
    return {"monthly_deposit": round(dep, 2), "total_principal_added": round(added, 2), "projected_interest": round(interest, 2)}


@capability_tool({
    "tool_id": "productivity.writing.markdown_heading_slugs",
    "name": "GitHub-Style Unique Markdown Anchor Slug Generator",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "writing_organization",
    "description": "Extract Markdown headings and compute collision-deduplicated #anchor-1 GitHub-compatible TOC links cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["GitHub Markdown Heading Anchor Disambiguation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["markdown"],
        "properties": {"markdown": {"type": "string", "minLength": 3}},
    },
    "output_schema": {
        "type": "object",
        "required": ["headings", "count"],
        "properties": {"headings": {"type": "array"}, "count": {"type": "integer"}},
    },
})
def markdown_heading_slugs(markdown: str) -> dict[str, Any]:
    """Generate unique GitHub-style TOC slugs from Markdown headers."""
    seen: dict[str, int] = {}
    out = []
    for line in markdown.splitlines():
        m = re.match(r"^(#{1,6})\s+(.+?)\s*#*$", line.strip())
        if not m:
            continue
        lvl = len(m.group(1))
        text = m.group(2).strip()
        base = re.sub(r"[^a-z0-9 -]", "", text.lower()).replace(" ", "-")
        base = re.sub(r"-+", "-", base).strip("-") or "section"
        cnt = seen.get(base, 0)
        seen[base] = cnt + 1
        slug = base if cnt == 0 else f"{base}-{cnt}"
        out.append({"level": lvl, "title": text, "slug": f"#{slug}"})
    if not out:
        raise ValueError("No Markdown headings found.")
    return {"headings": out, "count": len(out)}


@capability_tool({
    "tool_id": "productivity.time.habit_streak_longest",
    "name": "Habit Log Consecutive Streak & Longest Run Analyzer",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "time_tasks",
    "description": "Analyze completed ISO dates to compute longest consecutive-day habit streak, current trailing streak, and total days.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Habit Tracker Consecutive-Day Streak Counting"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["completed_dates"],
        "properties": {"completed_dates": {"type": "array", "minItems": 1, "items": {"type": "string"}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["longest_streak", "latest_streak", "unique_days"],
        "properties": {"longest_streak": {"type": "integer"}, "latest_streak": {"type": "integer"}, "unique_days": {"type": "integer"}},
    },
})
def habit_streak_longest(completed_dates: list[str]) -> dict[str, Any]:
    """Compute consecutive-day streaks across deduplicated ISO completion dates."""
    days = sorted({date.fromisoformat(d.strip()) for d in completed_dates})
    best = cur = 1
    for i in range(1, len(days)):
        if (days[i] - days[i - 1]).days == 1:
            cur += 1
            best = max(best, cur)
        else:
            cur = 1
    return {"longest_streak": best, "latest_streak": cur, "unique_days": len(days)}
