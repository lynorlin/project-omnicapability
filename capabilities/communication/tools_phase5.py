"""Phase 5 expanded verified capabilities for Communication & Accessibility."""

from __future__ import annotations

import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "communication.readability.gunning_fog_index",
    "name": "Gunning Fog Readability Grade Level Estimator",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "writing_clarity",
    "description": "Compute Gunning Fog Index (0.4 * (ASL + PHW)) estimating years of formal education required to read prose.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Gunning (1952) The Technique of Clear Writing"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text"],
        "properties": {"text": {"type": "string", "minLength": 10}},
    },
    "output_schema": {
        "type": "object",
        "required": ["fog_index", "complex_words", "avg_sentence_len"],
        "properties": {"fog_index": {"type": "number"}, "complex_words": {"type": "integer"}, "avg_sentence_len": {"type": "number"}},
    },
})
def gunning_fog_index(text: str) -> dict[str, Any]:
    """Calculate Gunning Fog grade readability index."""
    sents = [s for s in re.split(r"[.!?]+", text) if s.strip()]
    words = re.findall(r"[A-Za-z]+", text)
    if not sents or not words:
        raise ValueError("Text must contain sentences and words.")

    def _syllables(w: str) -> int:
        groups = re.findall(r"[aeiouy]+", w.lower().rstrip("e"))
        return max(1, len(groups))

    complex_cnt = sum(1 for w in words if _syllables(w) >= 3)
    asl = len(words) / len(sents)
    phw = (complex_cnt / len(words)) * 100.0
    fog = 0.4 * (asl + phw)
    return {"fog_index": round(fog, 2), "complex_words": complex_cnt, "avg_sentence_len": round(asl, 2)}


@capability_tool({
    "tool_id": "communication.a11y.skip_link_verify",
    "name": "HTML Keyboard Skip-to-Main-Content Link Verifier",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "accessibility",
    "description": "Verify HTML contains an early skip navigation link targeting an existing landmark element ID.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["WCAG 2.2 SC 2.4.1 Bypass Blocks"],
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
        "required": ["has_skip_link", "target_exists", "compliant"],
        "properties": {"has_skip_link": {"type": "boolean"}, "target_exists": {"type": "boolean"}, "compliant": {"type": "boolean"}},
    },
})
def skip_link_verify(html: str) -> dict[str, Any]:
    """Check HTML document for working skip-to-content bypass block."""
    from lxml import html as lxml_html

    doc = lxml_html.fromstring(html)
    links = doc.xpath("//a[starts-with(@href, '#')]")[:3]
    for a in links:
        txt = "".join(a.itertext()).strip().lower()
        if "skip" in txt or "content" in txt or "main" in txt:
            target_id = a.attrib["href"][1:]
            exists = bool(doc.xpath(f"//*[@id='{target_id}']"))
            return {"has_skip_link": True, "target_exists": exists, "compliant": exists}
    return {"has_skip_link": False, "target_exists": False, "compliant": False}


@capability_tool({
    "tool_id": "communication.text.markdown_outline_tree",
    "name": "Markdown Document Heading Depth & Skip Linter",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "accessibility",
    "description": "Extract H1-H6 headings from Markdown and flag skipped hierarchy levels (e.g. H1 -> H3).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Structured Document Outline Hierarchy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["markdown"],
        "properties": {"markdown": {"type": "string", "minLength": 2}},
    },
    "output_schema": {
        "type": "object",
        "required": ["headings", "skipped_levels", "well_structured"],
        "properties": {"headings": {"type": "array"}, "skipped_levels": {"type": "array"}, "well_structured": {"type": "boolean"}},
    },
})
def markdown_outline_tree(markdown: str) -> dict[str, Any]:
    """Audit Markdown heading level progression."""
    headings = []
    skips = []
    prev = 0
    for line in markdown.splitlines():
        m = re.match(r"^\s*(#{1,6})\s+(.+?)\s*$", line)
        if not m:
            continue
        lvl = len(m.group(1))
        title = m.group(2)
        if prev > 0 and lvl > prev + 1:
            skips.append(f"H{prev} -> H{lvl} at '{title}'")
        headings.append({"level": lvl, "title": title})
        prev = lvl
    return {"headings": headings, "skipped_levels": skips, "well_structured": len(headings) > 0 and len(skips) == 0}
