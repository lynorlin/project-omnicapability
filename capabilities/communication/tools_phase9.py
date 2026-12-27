"""Phase 9 expanded verified capabilities for Communication & Accessibility."""

from __future__ import annotations

import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "communication.readability_clarity.passive_voice_clause_scan",
    "name": "English Passive Voice Auxiliary+Participle Clause Locator",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "readability_clarity",
    "description": "Scan prose lines for common passive voice constructs (is/was/were/been/are + past participle) returning matches.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Plain-Language Active Voice Editorial Checker"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text"],
        "properties": {"text": {"type": "string", "minLength": 8}},
    },
    "output_schema": {
        "type": "object",
        "required": ["matches", "passive_count"],
        "properties": {"matches": {"type": "array"}, "passive_count": {"type": "integer"}},
    },
})
def passive_voice_clause_scan(text: str) -> dict[str, Any]:
    """Identify common passive voice verb phrases in English prose."""
    rx = re.compile(r"\b(?:is|are|was|were|be|been|being)\s+([a-z]+ed|written|built|sent|given|shown|taken|known)\b", re.IGNORECASE)
    hits = [m.group(0) for m in rx.finditer(text)]
    return {"matches": hits, "passive_count": len(hits)}


@capability_tool({
    "tool_id": "communication.accessibility_structure.aria_hidden_focus_check",
    "name": "HTML aria-hidden='true' Focusable Child Violation Auditor",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "accessibility_structure",
    "description": "Detect WCAG 4.1.2 violations where aria-hidden='true' hides elements containing focusable links, buttons, or inputs.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["WAI-ARIA Rule: aria-hidden-focus Conformance"],
    "dependencies": ["lxml"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["html"],
        "properties": {"html": {"type": "string", "minLength": 8}},
    },
    "output_schema": {
        "type": "object",
        "required": ["violation_count", "compliant"],
        "properties": {"violation_count": {"type": "integer"}, "compliant": {"type": "boolean"}},
    },
})
def aria_hidden_focus_check(html: str) -> dict[str, Any]:
    """Detect interactive controls trapped inside aria-hidden='true' containers."""
    from lxml import html as lxml_html

    doc = lxml_html.fromstring(html)
    containers = doc.xpath("//*[@aria-hidden='true']")
    viols = 0
    for c in containers:
        focusable = c.xpath(".//a[@href] | .//button[not(@disabled)] | .//input[@type!='hidden' and not(@disabled)] | .//*[@tabindex='0']")
        if focusable:
            viols += len(focusable)
    return {"violation_count": viols, "compliant": viols == 0}


@capability_tool({
    "tool_id": "communication.readability_clarity.hedging_weasel_word_audit",
    "name": "Vague Hedging & Weasel Qualifier Term Detector",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "readability_clarity",
    "description": "Flag ambiguous qualifier phrases ('very', 'maybe', 'perhaps', 'kind of', 'pretty much', 'simply') in specifications.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Technical Writing Precision & Hedge Removal Guide"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text"],
        "properties": {"text": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["flagged_terms", "clean"],
        "properties": {"flagged_terms": {"type": "array"}, "clean": {"type": "boolean"}},
    },
})
def hedging_weasel_word_audit(text: str) -> dict[str, Any]:
    """Scan specification prose for ambiguous hedging/filler qualifiers."""
    terms = ("maybe", "perhaps", "somewhat", "kind of", "sort of", "pretty much", "simply", "just")
    low = text.lower()
    found = [t for t in terms if re.search(rf"\b{re.escape(t)}\b", low)]
    return {"flagged_terms": found, "clean": len(found) == 0}


@capability_tool({
    "tool_id": "communication.accessibility_structure.table_caption_scope_check",
    "name": "HTML Accessible Data Table <caption> & Scope Auditor",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "accessibility_structure",
    "description": "Inspect HTML data <table> tags verifying non-empty <caption> elements and explicit <th scope> attributes.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["WCAG 2.2 SC 1.3.1 Accessible Data Table Structure"],
    "dependencies": ["lxml"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["html"],
        "properties": {"html": {"type": "string", "minLength": 10}},
    },
    "output_schema": {
        "type": "object",
        "required": ["has_caption", "th_missing_scope", "compliant"],
        "properties": {"has_caption": {"type": "boolean"}, "th_missing_scope": {"type": "integer"}, "compliant": {"type": "boolean"}},
    },
})
def table_caption_scope_check(html: str) -> dict[str, Any]:
    """Audit HTML tables for semantic caption and th[scope] attributes."""
    from lxml import html as lxml_html

    doc = lxml_html.fromstring(html)
    tables = doc.xpath("//table")
    if not tables:
        raise ValueError("No <table> elements found in HTML.")
    cap_ok = all(bool("".join(t.xpath("./caption//text()")).strip()) for t in tables)
    missing_scope = sum(1 for th in doc.xpath("//table//th") if th.attrib.get("scope") not in ("col", "row", "colgroup", "rowgroup"))
    return {"has_caption": cap_ok, "th_missing_scope": missing_scope, "compliant": cap_ok and missing_scope == 0}


@capability_tool({
    "tool_id": "communication.readability_clarity.word_syllable_breakdown",
    "name": "English Prose Polysyllable Density & Word Syllable Profiler",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "readability_clarity",
    "description": "Count heuristic syllables per word and share of complex >=3 syllable vocabulary cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Readability Syllable Heuristics"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text"],
        "properties": {"text": {"type": "string", "minLength": 4}},
    },
    "output_schema": {
        "type": "object",
        "required": ["word_count", "total_syllables", "polysyllabic_pct"],
        "properties": {"word_count": {"type": "integer"}, "total_syllables": {"type": "integer"}, "polysyllabic_pct": {"type": "number"}},
    },
})
def word_syllable_breakdown(text: str) -> dict[str, Any]:
    """Estimate total syllables and complex polysyllable word share."""
    words = re.findall(r"[A-Za-z']+", text)
    if not words:
        raise ValueError("No alphabetic words detected.")
    tot_s = poly = 0
    for w in words:
        cnt = max(1, len(re.findall(r"[aeiouy]+", w.lower().rstrip("e"))))
        tot_s += cnt
        if cnt >= 3:
            poly += 1
    return {"word_count": len(words), "total_syllables": tot_s, "polysyllabic_pct": round((poly / len(words)) * 100.0, 2)}
