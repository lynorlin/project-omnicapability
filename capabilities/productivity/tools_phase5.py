"""Phase 5 expanded verified capabilities for Everyday Productivity."""

from __future__ import annotations

import re
from datetime import datetime
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "productivity.study.gpa_weighted_calc",
    "name": "Credit-Weighted Term & Cumulative GPA Calculator",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "scheduling",
    "description": "Compute 4.0-scale weighted GPA across course credit hours and letter grades (A through F).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Standard 4.0 University Credit-Weighted GPA"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["courses"],
        "properties": {
            "courses": {
                "type": "array",
                "minItems": 1,
                "items": {"type": "object", "required": ["name", "credits", "grade"]},
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["gpa", "total_credits", "quality_points"],
        "properties": {"gpa": {"type": "number"}, "total_credits": {"type": "number"}, "quality_points": {"type": "number"}},
    },
})
def gpa_weighted_calc(courses: list[dict[str, Any]]) -> dict[str, Any]:
    """Calculate exact credit-weighted GPA."""
    scale = {
        "A+": 4.0, "A": 4.0, "A-": 3.7, "B+": 3.3, "B": 3.0, "B-": 2.7,
        "C+": 2.3, "C": 2.0, "C-": 1.7, "D+": 1.3, "D": 1.0, "F": 0.0,
    }
    tot_cr = 0.0
    qp = 0.0
    for c in courses:
        g = str(c["grade"]).strip().upper()
        if g not in scale:
            raise ValueError(f"Unsupported letter grade: {g!r}")
        cr = float(c["credits"])
        tot_cr += cr
        qp += cr * scale[g]
    if tot_cr <= 0:
        raise ValueError("Total credit hours must be positive.")
    return {"gpa": round(qp / tot_cr, 3), "total_credits": round(tot_cr, 2), "quality_points": round(qp, 2)}


@capability_tool({
    "tool_id": "productivity.schedule.ics_event_duration",
    "name": "iCalendar (.ics) Meeting Hours Time Auditor",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "scheduling",
    "description": "Parse VEVENT DTSTART and DTEND timestamps from .ics iCalendar text to sum scheduled meeting hours.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RFC 5545 iCalendar VEVENT Timing"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["ics_text"],
        "properties": {"ics_text": {"type": "string", "minLength": 15}},
    },
    "output_schema": {
        "type": "object",
        "required": ["event_count", "total_minutes", "total_hours"],
        "properties": {"event_count": {"type": "integer"}, "total_minutes": {"type": "number"}, "total_hours": {"type": "number"}},
    },
})
def ics_event_duration(ics_text: str) -> dict[str, Any]:
    """Sum event durations across VEVENT blocks in iCalendar text."""
    blocks = re.findall(r"BEGIN:VEVENT(.*?)END:VEVENT", ics_text, re.DOTALL)
    if not blocks:
        raise ValueError("No BEGIN:VEVENT blocks found.")
    tot_min = 0.0
    for blk in blocks:
        m_s = re.search(r"DTSTART(?:;[^:]+)?:(\d{8}T\d{6})", blk)
        m_e = re.search(r"DTEND(?:;[^:]+)?:(\d{8}T\d{6})", blk)
        if m_s and m_e:
            ts = datetime.strptime(m_s.group(1), "%Y%m%dT%H%M%S")
            te = datetime.strptime(m_e.group(1), "%Y%m%dT%H%M%S")
            tot_min += max(0.0, (te - ts).total_seconds() / 60.0)
    return {"event_count": len(blocks), "total_minutes": round(tot_min, 2), "total_hours": round(tot_min / 60.0, 2)}


@capability_tool({
    "tool_id": "productivity.finance.mortgage_extra_payment",
    "name": "Mortgage Prepayment Months & Interest Savings Simulator",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "personal_finance",
    "description": "Simulate base amortization vs extra monthly principal payments to calculate interest saved and months shortened.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Fixed-Rate Loan Extra-Principal Amortization"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["principal", "apr_pct", "years", "extra_monthly"],
        "properties": {
            "principal": {"type": "number", "minimum": 100},
            "apr_pct": {"type": "number", "minimum": 0.1},
            "years": {"type": "integer", "minimum": 1, "maximum": 50},
            "extra_monthly": {"type": "number", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["months_saved", "interest_saved", "new_payoff_months"],
        "properties": {"months_saved": {"type": "integer"}, "interest_saved": {"type": "number"}, "new_payoff_months": {"type": "integer"}},
    },
})
def mortgage_extra_payment(principal: float, apr_pct: float, years: int, extra_monthly: float) -> dict[str, Any]:
    """Compare loan payoff with and without extra monthly principal payments."""
    r = (apr_pct / 100.0) / 12.0
    n = years * 12
    base_pmt = principal * (r * ((1 + r) ** n)) / (((1 + r) ** n) - 1)

    def _sim(extra: float) -> tuple[int, float]:
        bal = float(principal)
        tot_int = 0.0
        m = 0
        while bal > 1e-4 and m < n + 12:
            m += 1
            intr = bal * r
            tot_int += intr
            pay = min(bal + intr, base_pmt + extra)
            bal = bal + intr - pay
        return m, tot_int

    m0, i0 = _sim(0.0)
    m1, i1 = _sim(extra_monthly)
    return {"months_saved": max(0, m0 - m1), "interest_saved": round(max(0.0, i0 - i1), 2), "new_payoff_months": m1}
