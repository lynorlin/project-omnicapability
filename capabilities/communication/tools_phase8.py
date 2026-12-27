"""Phase 8 expanded verified capabilities for Communication & Accessibility."""

from __future__ import annotations

import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "communication.readability_clarity.flesch_reading_ease_grade",
    "name": "Flesch Reading Ease Score & Comprehension Band Classifier",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "readability_clarity",
    "description": "Calculate Flesch Reading Ease (0-100 scale) and plain-language audience readability band for English prose.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Flesch (1948) Reading Ease Formula"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text"],
        "properties": {"text": {"type": "string", "minLength": 10}},
    },
    "output_schema": {
        "type": "object",
        "required": ["reading_ease", "band"],
        "properties": {"reading_ease": {"type": "number"}, "band": {"type": "string"}},
    },
})
def flesch_reading_ease_grade(text: str) -> dict[str, Any]:
    """Compute Flesch Reading Ease readability score cleanly."""
    sents = [s for s in re.split(r"[.!?]+", text) if s.strip()]
    words = re.findall(r"[A-Za-z']+", text)
    if not sents or not words:
        raise ValueError("Input must contain English words and sentences.")

    def _syl(w: str) -> int:
        groups = re.findall(r"[aeiouy]+", w.lower().rstrip("e"))
        return max(1, len(groups))

    syllables = sum(_syl(w) for w in words)
    ease = 206.835 - 1.015 * (len(words) / len(sents)) - 84.6 * (syllables / len(words))
    band = "very_easy" if ease >= 80 else ("plain_english" if ease >= 60 else ("fairly_difficult" if ease >= 40 else "academic"))
    return {"reading_ease": round(ease, 2), "band": band}


@capability_tool({
    "tool_id": "communication.readability_clarity.jargon_acronym_first_use",
    "name": "Undefined Technical Acronym First-Use Style Auditor",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "readability_clarity",
    "description": "Scan documents for uppercase acronyms (e.g. RBAC, MTTR) appearing without a parenthetical '(ACR)' definition.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Plain-Language Technical Documentation Acronym Rule"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text"],
        "properties": {"text": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["undefined_acronyms", "defined_acronyms"],
        "properties": {"undefined_acronyms": {"type": "array"}, "defined_acronyms": {"type": "array"}},
    },
})
def jargon_acronym_first_use(text: str) -> dict[str, Any]:
    """Identify uppercase acronyms lacking inline '(ACR)' expansion."""
    acros = sorted(set(re.findall(r"\b[A-Z]{2,6}\b", text)))
    if not acros:
        raise ValueError("No uppercase acronyms detected in text.")
    defined = [a for a in acros if f"({a})" in text]
    undef = [a for a in acros if a not in defined]
    return {"undefined_acronyms": undef, "defined_acronyms": defined}


@capability_tool({
    "tool_id": "communication.accessibility_structure.img_decorative_alt_audit",
    "name": "HTML <img> Missing-Alt vs Explicit Decorative Alt='' Classifier",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "accessibility_structure",
    "description": "Classify all HTML <img> tags into informative_ok, decorative_ok (alt=''), or missing_alt_violation per WCAG 1.1.1.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["WCAG 2.2 SC 1.1.1 Non-Text Content"],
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
        "required": ["informative_count", "decorative_count", "missing_alt_srcs", "compliant"],
        "properties": {"informative_count": {"type": "integer"}, "decorative_count": {"type": "integer"}, "missing_alt_srcs": {"type": "array"}, "compliant": {"type": "boolean"}},
    },
})
def img_decorative_alt_audit(html: str) -> dict[str, Any]:
    """Audit HTML image alt attributes cleanly via lxml."""
    from lxml import html as lxml_html

    doc = lxml_html.fromstring(html)
    imgs = doc.xpath("//img")
    if not imgs:
        raise ValueError("No <img> tags found in HTML snippet.")
    inf = dec = 0
    missing: list[str] = []
    for im in imgs:
        if "alt" not in im.attrib:
            missing.append(im.attrib.get("src", "<unnamed>"))
        elif im.attrib["alt"].strip() == "":
            dec += 1
        else:
            inf += 1
    return {"informative_count": inf, "decorative_count": dec, "missing_alt_srcs": missing, "compliant": len(missing) == 0}


@capability_tool({
    "tool_id": "communication.accessibility_structure.video_caption_track_check",
    "name": "HTML5 <video> Captions Track Accessibility Auditor",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "accessibility_structure",
    "description": "Verify HTML5 <video> elements include child <track kind='captions'> tracks per WCAG 1.2.2.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["WCAG 2.2 SC 1.2.2 Synchronized Video Captions"],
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
        "required": ["video_count", "uncaptioned_count", "compliant"],
        "properties": {"video_count": {"type": "integer"}, "uncaptioned_count": {"type": "integer"}, "compliant": {"type": "boolean"}},
    },
})
def video_caption_track_check(html: str) -> dict[str, Any]:
    """Audit <video> markup for accessible caption track children."""
    from lxml import html as lxml_html

    doc = lxml_html.fromstring(html)
    vids = doc.xpath("//video")
    if not vids:
        raise ValueError("No <video> elements present in HTML.")
    uncaptioned = sum(1 for v in vids if not v.xpath("./track[@kind='captions' or @kind='subtitles']"))
    return {"video_count": len(vids), "uncaptioned_count": uncaptioned, "compliant": uncaptioned == 0}
