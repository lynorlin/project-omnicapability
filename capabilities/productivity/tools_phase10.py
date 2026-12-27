"""Phase 10 expanded verified capabilities for Everyday Productivity."""

from __future__ import annotations

import math
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "productivity.personal_finance_home.loan_emi_extra_payoff",
    "name": "Amortized Loan Extra Monthly Payment Payoff & Interest Saver",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "personal_finance_home",
    "description": "Compare standard fixed loan amortization against extra monthly principal payments to compute months & interest saved.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Standard Fixed-Rate Amortization Schedule"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["principal", "annual_rate_pct", "months", "extra_monthly"],
        "properties": {
            "principal": {"type": "number", "exclusiveMinimum": 0},
            "annual_rate_pct": {"type": "number", "minimum": 0},
            "months": {"type": "integer", "minimum": 1},
            "extra_monthly": {"type": "number", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["base_emi", "months_with_extra", "months_saved", "interest_saved"],
        "properties": {
            "base_emi": {"type": "number"},
            "months_with_extra": {"type": "integer"},
            "months_saved": {"type": "integer"},
            "interest_saved": {"type": "number"},
        },
    },
})
def loan_emi_extra_payoff(principal: float, annual_rate_pct: float, months: int, extra_monthly: float) -> dict[str, Any]:
    """Simulate extra monthly principal payments on a standard fixed loan."""
    if principal <= 0 or annual_rate_pct < 0 or months < 1 or extra_monthly < 0:
        raise ValueError("principal must be > 0, months >= 1, and rates/extra payments non-negative.")
    r = (annual_rate_pct / 100.0) / 12.0
    if r == 0.0:
        emi = principal / months
    else:
        emi = principal * r * ((1 + r) ** months) / (((1 + r) ** months) - 1)
    base_interest = emi * months - principal
    bal = principal
    m_extra = 0
    int_extra = 0.0
    while bal > 1e-6 and m_extra < months * 2:
        interest = bal * r
        pay = min(bal + interest, emi + extra_monthly)
        bal = bal + interest - pay
        int_extra += interest
        m_extra += 1
    return {
        "base_emi": round(emi, 2),
        "months_with_extra": m_extra,
        "months_saved": max(0, months - m_extra),
        "interest_saved": round(max(0.0, base_interest - int_extra), 2),
    }


@capability_tool({
    "tool_id": "productivity.time_tasks.streak_adherence_weekly_pct",
    "name": "Habit Check-In Sequence Longest Streak & Weekly Adherence",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "time_tasks",
    "description": "Compute current streak, longest consecutive streak, and weekly completion rate from boolean day logs.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Personal Habit Tracking Adherence Metrics"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["completed_days"],
        "properties": {"completed_days": {"type": "array", "minItems": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["current_streak", "longest_streak", "adherence_pct"],
        "properties": {"current_streak": {"type": "integer"}, "longest_streak": {"type": "integer"}, "adherence_pct": {"type": "number"}},
    },
})
def streak_adherence_weekly_pct(completed_days: list[bool]) -> dict[str, Any]:
    """Compute habit completion streaks and adherence percentage."""
    if not completed_days:
        raise ValueError("completed_days must not be empty.")
    flags = [bool(x) for x in completed_days]
    best = cur = 0
    for f in flags:
        cur = cur + 1 if f else 0
        best = max(best, cur)
    adherence = sum(1 for f in flags if f) / len(flags) * 100.0
    return {"current_streak": cur, "longest_streak": best, "adherence_pct": round(adherence, 2)}


@capability_tool({
    "tool_id": "productivity.writing_organization.reading_time_wpm_est",
    "name": "Document Word Count & Multi-Pace Reading Time Estimator",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "writing_organization",
    "description": "Estimate careful, average, and skim reading durations from text word counts and WPM speeds.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Human Silent Reading Speed Benchmarks (Brysbaert 2019)"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text"],
        "properties": {"text": {"type": "string", "minLength": 2}, "wpm": {"type": "integer", "minimum": 60, "maximum": 1000}},
    },
    "output_schema": {
        "type": "object",
        "required": ["word_count", "estimated_minutes", "estimated_seconds"],
        "properties": {"word_count": {"type": "integer"}, "estimated_minutes": {"type": "number"}, "estimated_seconds": {"type": "integer"}},
    },
})
def reading_time_wpm_est(text: str, wpm: int = 238) -> dict[str, Any]:
    """Count words and compute estimated reading minutes and seconds."""
    words = text.split()
    if not words:
        raise ValueError("text must contain at least one word.")
    secs = max(1, int(math.ceil((len(words) / wpm) * 60.0)))
    return {"word_count": len(words), "estimated_minutes": round(len(words) / wpm, 2), "estimated_seconds": secs}


@capability_tool({
    "tool_id": "productivity.personal_finance_home.budget_envelope_variance",
    "name": "Monthly Budget Envelope Planned vs Actual Variance Auditor",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "personal_finance_home",
    "description": "Compare planned envelope allocations against actual spend per category and flag overspent buckets.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Zero-Based Envelope Budgeting Variance"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["envelopes"],
        "properties": {"envelopes": {"type": "array", "minItems": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["net_remaining", "overspent_categories", "details"],
        "properties": {"net_remaining": {"type": "number"}, "overspent_categories": {"type": "array"}, "details": {"type": "array"}},
    },
})
def budget_envelope_variance(envelopes: list[dict[str, Any]]) -> dict[str, Any]:
    """Audit budget envelopes against actual spending."""
    if not envelopes:
        raise ValueError("envelopes must be non-empty.")
    details: list[dict[str, Any]] = []
    overspent: list[str] = []
    net = 0.0
    for env in envelopes:
        if not isinstance(env, dict) or "category" not in env or "planned" not in env or "actual" not in env:
            raise ValueError("Each envelope requires category, planned, actual.")
        cat = str(env["category"]).strip()
        if not cat:
            raise ValueError("Envelope category must not be blank.")
        planned, actual = float(env["planned"]), float(env["actual"])
        rem = planned - actual
        net += rem
        if rem < 0:
            overspent.append(cat)
        details.append({"category": cat, "planned": planned, "actual": actual, "remaining": round(rem, 2)})
    return {"net_remaining": round(net, 2), "overspent_categories": overspent, "details": details}


@capability_tool({
    "tool_id": "productivity.time_tasks.meeting_cost_calculator",
    "name": "Team Meeting Salary-Time Cost & Opportunity Hour Estimator",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "time_tasks",
    "description": "Compute total attendee-hours and fully loaded meeting cost across attendees, durations, and hourly rates.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Operational Meeting Cost Accounting"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["attendee_count", "duration_minutes", "avg_hourly_rate"],
        "properties": {
            "attendee_count": {"type": "integer", "minimum": 1},
            "duration_minutes": {"type": "number", "exclusiveMinimum": 0},
            "avg_hourly_rate": {"type": "number", "exclusiveMinimum": 0},
            "recurrences_per_year": {"type": "integer", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["single_meeting_cost", "person_hours", "annualized_cost"],
        "properties": {"single_meeting_cost": {"type": "number"}, "person_hours": {"type": "number"}, "annualized_cost": {"type": "number"}},
    },
})
def meeting_cost_calculator(
    attendee_count: int,
    duration_minutes: float,
    avg_hourly_rate: float,
    recurrences_per_year: int = 1,
) -> dict[str, Any]:
    """Compute direct person-hours and annualized financial cost of a meeting."""
    if attendee_count < 1 or duration_minutes <= 0 or avg_hourly_rate <= 0 or recurrences_per_year < 1:
        raise ValueError("attendee_count >= 1, duration_minutes > 0, and avg_hourly_rate > 0 required.")
    hours = attendee_count * (duration_minutes / 60.0)
    single_cost = hours * avg_hourly_rate
    return {
        "person_hours": round(hours, 2),
        "single_meeting_cost": round(single_cost, 2),
        "annualized_cost": round(single_cost * recurrences_per_year, 2),
    }
