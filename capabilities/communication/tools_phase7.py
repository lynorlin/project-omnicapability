"""Phase 7 expanded verified capabilities for Communication & Accessibility."""

from __future__ import annotations

import math
import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "communication.readability.dale_chall_easy_ratio",
    "name": "Familiar-Word Coverage & Unfamiliar Token Ratio Scorer",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "readability_clarity",
    "description": "Compute share of prose words present in a caller-supplied familiar basic word list vs unfamiliar jargon/rare terms.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Vocabulary-List Familiarity Coverage Method"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text", "familiar_words"],
        "properties": {
            "text": {"type": "string", "minLength": 5},
            "familiar_words": {"type": "array", "minItems": 1, "items": {"type": "string"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["familiar_pct", "unfamiliar_words"],
        "properties": {"familiar_pct": {"type": "number"}, "unfamiliar_words": {"type": "array"}},
    },
})
def dale_chall_easy_ratio(text: str, familiar_words: list[str]) -> dict[str, Any]:
    """Compare document words against a target familiar-vocabulary list."""
    vocab = {w.strip().lower() for w in familiar_words if w.strip()}
    words = re.findall(r"[a-z']+", text.lower())
    if not words:
        raise ValueError("No alphabetic words found in input text.")
    unfamiliar = sorted({w for w in words if w not in vocab})
    fam_count = sum(1 for w in words if w in vocab)
    return {"familiar_pct": round((fam_count / len(words)) * 100.0, 2), "unfamiliar_words": unfamiliar}


@capability_tool({
    "tool_id": "communication.a11y.landmark_unique_labels",
    "name": "HTML Duplicate Landmark Aria-Label Distinguisher Audit",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "accessibility_structure",
    "description": "Verify HTML <nav> or <aside> landmarks occurring more than once carry unique aria-label attributes per WCAG 1.3.1.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["WAI-ARIA Authoring Practices Multiple Landmark Labeling"],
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
        "required": ["duplicate_unlabeled_tags", "compliant"],
        "properties": {"duplicate_unlabeled_tags": {"type": "array"}, "compliant": {"type": "boolean"}},
    },
})
def landmark_unique_labels(html: str) -> dict[str, Any]:
    """Audit repeated HTML landmarks for distinguishing accessible names."""
    from lxml import html as lxml_html

    doc = lxml_html.fromstring(html)
    issues: list[str] = []
    for tag in ("nav", "aside"):
        els = doc.xpath(f"//{tag}")
        if len(els) > 1:
            labels = [(e.attrib.get("aria-label") or e.attrib.get("aria-labelledby") or "").strip() for e in els]
            if any(not l for l in labels) or len(set(labels)) < len(labels):
                issues.append(tag)
    return {"duplicate_unlabeled_tags": issues, "compliant": len(issues) == 0}


@capability_tool({
    "tool_id": "communication.readability.sentence_length_variance",
    "name": "Prose Sentence-Length Rhythm & Pacing Variance Analyzer",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "readability_clarity",
    "description": "Compute mean, std-dev, min, and max words-per-sentence to evaluate syntactic rhythm variation cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Editorial Sentence Length Burstiness & Rhythm"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text"],
        "properties": {"text": {"type": "string", "minLength": 8}},
    },
    "output_schema": {
        "type": "object",
        "required": ["sentence_count", "mean_words", "stddev_words"],
        "properties": {"sentence_count": {"type": "integer"}, "mean_words": {"type": "number"}, "stddev_words": {"type": "number"}},
    },
})
def sentence_length_variance(text: str) -> dict[str, Any]:
    """Measure prose sentence-length distribution cleanly."""
    sents = [re.findall(r"\b\w+\b", s) for s in re.split(r"[.!?]+", text) if s.strip()]
    lengths = [len(s) for s in sents if s]
    if len(lengths) < 2:
        raise ValueError("Require at least 2 complete sentences.")
    mean = sum(lengths) / len(lengths)
    var = sum((l - mean) ** 2 for l in lengths) / len(lengths)
    return {"sentence_count": len(lengths), "mean_words": round(mean, 2), "stddev_words": round(math.sqrt(var), 2)}


@capability_tool({
    "tool_id": "communication.accessibility.link_new_tab_rel_audit",
    "name": "HTML target=_blank Tabnabbing & Screen-Reader Warning Auditor",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "accessibility_structure",
    "description": "Inspect <a target='_blank'> links for security rel='noopener' AND accessible new-window cue per WCAG G201.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["WCAG Technique G201 & Safe target=_blank Anchor Hygiene"],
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
        "required": ["blank_link_count", "unsafe_or_unannounced", "compliant"],
        "properties": {"blank_link_count": {"type": "integer"}, "unsafe_or_unannounced": {"type": "array"}, "compliant": {"type": "boolean"}},
    },
})
def link_new_tab_rel_audit(html: str) -> dict[str, Any]:
    """Audit external new-tab links for rel=noopener and accessible cue."""
    from lxml import html as lxml_html

    doc = lxml_html.fromstring(html)
    links = doc.xpath("//a[@target='_blank']")
    bad = []
    for a in links:
        rels = {r.lower() for r in a.attrib.get("rel", "").split()}
        txt = ("".join(a.itertext()) + " " + a.attrib.get("aria-label", "")).lower()
        has_rel = "noopener" in rels or "noreferrer" in rels
        has_cue = "new tab" in txt or "new window" in txt
        if not has_rel or not has_cue:
            bad.append({"href": a.attrib.get("href", ""), "missing_noopener": not has_rel, "missing_sr_cue": not has_cue})
    return {"blank_link_count": len(links), "unsafe_or_unannounced": bad, "compliant": len(bad) == 0}
