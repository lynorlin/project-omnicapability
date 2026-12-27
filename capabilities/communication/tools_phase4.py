"""Phase 4 expanded verified capabilities for Communication & Accessibility."""

from __future__ import annotations

import re
from datetime import datetime
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "communication.a11y.link_purpose_audit",
    "name": "HTML Descriptive Link Text (WCAG 2.4.4) Auditor",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "accessibility",
    "description": "Audit HTML <a> anchor links for ambiguous generic text ('click here', 'read more', 'here') lacking aria-label.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["WCAG 2.2 SC 2.4.4 Link Purpose (In Context)"],
    "dependencies": ["lxml"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["html"],
        "properties": {"html": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["link_count", "ambiguous_links", "compliant"],
        "properties": {"link_count": {"type": "integer"}, "ambiguous_links": {"type": "array"}, "compliant": {"type": "boolean"}},
    },
})
def link_purpose_audit(html: str) -> dict[str, Any]:
    """Flag vague anchor text in HTML links."""
    from lxml import html as lxml_html

    doc = lxml_html.fromstring(html)
    vague = {"click here", "here", "read more", "more", "link", "learn more"}
    links = doc.xpath("self::a | .//a")
    bad = []
    for a in links:
        label = (a.attrib.get("aria-label") or "".join(a.itertext())).strip().lower()
        if not label or label in vague:
            bad.append(label or "<empty>")
    return {"link_count": len(links), "ambiguous_links": bad, "compliant": len(bad) == 0}


@capability_tool({
    "tool_id": "communication.readability.passive_ratio_score",
    "name": "English Passive-Voice Sentence Ratio Analyzer",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "writing_clarity",
    "description": "Estimate percentage of sentences containing auxiliary-be + past-participle passive constructions.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Plain Writing Passive Voice Heuristic"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text"],
        "properties": {"text": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["sentence_count", "passive_sentences", "passive_pct"],
        "properties": {"sentence_count": {"type": "integer"}, "passive_sentences": {"type": "integer"}, "passive_pct": {"type": "number"}},
    },
})
def passive_ratio_score(text: str) -> dict[str, Any]:
    """Measure passive voice prevalence across prose sentences."""
    sents = [s.strip() for s in re.split(r"[.!?]+", text) if s.strip()]
    if not sents:
        raise ValueError("Input must contain at least one sentence.")
    pat = re.compile(r"\b(?:am|is|are|was|were|be|been|being)\s+[a-z]+(?:ed|en|wn|pt|lt)\b", re.IGNORECASE)
    passive = sum(1 for s in sents if pat.search(s))
    return {
        "sentence_count": len(sents),
        "passive_sentences": passive,
        "passive_pct": round((passive / len(sents)) * 100.0, 2),
    }


@capability_tool({
    "tool_id": "communication.translation.date_locale_format",
    "name": "Multi-Locale ISO Date Localization Formatter",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "translation_i18n",
    "description": "Format a calendar ISO date (YYYY-MM-DD) into ISO-8601, US (MM/DD/YYYY), EU (DD.MM.YYYY), and JP display strings.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["CLDR / ISO 8601 Date Representation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["iso_date"],
        "properties": {"iso_date": {"type": "string", "minLength": 10}},
    },
    "output_schema": {
        "type": "object",
        "required": ["iso", "us", "eu", "jp"],
        "properties": {"iso": {"type": "string"}, "us": {"type": "string"}, "eu": {"type": "string"}, "jp": {"type": "string"}},
    },
})
def date_locale_format(iso_date: str) -> dict[str, Any]:
    """Convert YYYY-MM-DD date cleanly across standard regional conventions."""
    dt = datetime.strptime(iso_date.strip()[:10], "%Y-%m-%d").date()
    return {
        "iso": dt.strftime("%Y-%m-%d"),
        "us": dt.strftime("%m/%d/%Y"),
        "eu": dt.strftime("%d.%m.%Y"),
        "jp": f"{dt.year}年{dt.month:02d}月{dt.day:02d}日",
    }
