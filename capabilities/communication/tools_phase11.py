"""Phase 11 expanded verified capabilities for Communication & Accessibility."""

from __future__ import annotations

import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "communication.readability_clarity.nom_verb_nominalization_audit",
    "name": "Bureaucratic Zombie-Noun Nominalization Detector (-tion/-ment)",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "readability_clarity",
    "description": "Flag heavy nominalizations ('implementation', 'utilization', 'facilitation', 'achievement') that weaken action prose.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["PlainLanguage.gov Active Verbs Over Hidden Nominalizations"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text"],
        "properties": {"text": {"type": "string", "minLength": 10}},
    },
    "output_schema": {
        "type": "object",
        "required": ["nominalizations", "clean"],
        "properties": {"nominalizations": {"type": "array"}, "clean": {"type": "boolean"}},
    },
})
def nom_verb_nominalization_audit(text: str) -> dict[str, Any]:
    """Identify multi-syllable -tion/-sion/-ment nominalization words."""
    if not text.strip():
        raise ValueError("text must not be blank.")
    hits = sorted({m.lower() for m in re.findall(r"\b[a-zA-Z]{5,}(?:tion|sion|ment)\b", text)})
    return {"nominalizations": hits, "clean": len(hits) == 0}


@capability_tool({
    "tool_id": "communication.accessibility_structure.contrast_focus_outline_css_lint",
    "name": "CSS Accessible Keyboard Focus-Ring Suppression Auditor",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "accessibility_structure",
    "description": "Detect CSS rules suppressing browser outlines ('outline: none' / 'outline: 0') without explicit :focus-visible styling.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["WCAG 2.2 SC 2.4.7 Focus Visible / SC 2.4.13 Focus Appearance"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["css"],
        "properties": {"css": {"type": "string", "minLength": 8}},
    },
    "output_schema": {
        "type": "object",
        "required": ["suppressed_outline_hits", "has_focus_visible", "accessible"],
        "properties": {"suppressed_outline_hits": {"type": "integer"}, "has_focus_visible": {"type": "boolean"}, "accessible": {"type": "boolean"}},
    },
})
def contrast_focus_outline_css_lint(css: str) -> dict[str, Any]:
    """Audit CSS stylesheets for unsafe outline:none without :focus-visible replacement."""
    if not css.strip():
        raise ValueError("css must not be blank.")
    suppressed = len(re.findall(r"outline\s*:\s*(?:none|0)\b", css, flags=re.IGNORECASE))
    has_fv = ":focus-visible" in css.lower()
    return {"suppressed_outline_hits": suppressed, "has_focus_visible": has_fv, "accessible": suppressed == 0 or has_fv}


@capability_tool({
    "tool_id": "communication.readability_clarity.paragraph_sentence_density_audit",
    "name": "Wall-of-Text Paragraph Word & Sentence Density Auditor",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "readability_clarity",
    "description": "Measure per-paragraph word counts across multi-paragraph prose and flag walls of text exceeding max_words.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Web Scannability & Editorial Paragraph Length Guidelines"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text"],
        "properties": {"text": {"type": "string", "minLength": 10}, "max_words_per_para": {"type": "integer", "minimum": 20}},
    },
    "output_schema": {
        "type": "object",
        "required": ["paragraph_count", "overlong_indices", "scannable"],
        "properties": {"paragraph_count": {"type": "integer"}, "overlong_indices": {"type": "array"}, "scannable": {"type": "boolean"}},
    },
})
def paragraph_sentence_density_audit(text: str, max_words_per_para: int = 80) -> dict[str, Any]:
    """Check paragraph word counts against scannable threshold."""
    paras = [p.strip() for p in re.split(r"\r?\n\r?\n", text.strip()) if p.strip()]
    if not paras:
        raise ValueError("text must contain at least one paragraph.")
    overlong = [idx for idx, p in enumerate(paras) if len(p.split()) > max_words_per_para]
    return {"paragraph_count": len(paras), "overlong_indices": overlong, "scannable": len(overlong) == 0}


@capability_tool({
    "tool_id": "communication.accessibility_structure.bcp47_lang_tag_normalize",
    "name": "RFC 5646 BCP-47 Language & Region Tag Validator/Normalizer",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "accessibility_structure",
    "description": "Validate and normalize BCP-47 language subtag casing ('en-us' -> 'en-US', 'zh-hans-cn' -> 'zh-Hans-CN').",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["IETF BCP 47 / RFC 5646 Tags for Identifying Languages"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["tag"],
        "properties": {"tag": {"type": "string", "minLength": 2}},
    },
    "output_schema": {
        "type": "object",
        "required": ["canonical_tag", "language", "valid"],
        "properties": {"canonical_tag": {"type": "string"}, "language": {"type": "string"}, "valid": {"type": "boolean"}},
    },
})
def bcp47_lang_tag_normalize(tag: str) -> dict[str, Any]:
    """Canonicalize BCP-47 language, script, and region casing."""
    raw = tag.strip().replace("_", "-")
    parts = [p for p in raw.split("-") if p]
    if not parts or not re.fullmatch(r"[A-Za-z]{2,3}", parts[0]):
        raise ValueError(f"Invalid primary language subtag in {tag!r}")
    out = [parts[0].lower()]
    for seg in parts[1:]:
        if len(seg) == 4 and seg.isalpha():
            out.append(seg.capitalize())
        elif len(seg) == 2 and seg.isalpha():
            out.append(seg.upper())
        elif re.fullmatch(r"[0-9A-Za-z]{2,8}", seg):
            out.append(seg.lower())
        else:
            raise ValueError(f"Invalid BCP-47 subtag {seg!r}")
    return {"canonical_tag": "-".join(out), "language": out[0], "valid": True}


@capability_tool({
    "tool_id": "communication.readability_clarity.duplicate_adjacent_word_scan",
    "name": "Copy-Edit Consecutive Duplicate Word Detector ('the the')",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "readability_clarity",
    "description": "Scan prose or Markdown for accidental immediately repeated adjacent alphabetic words.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Editorial Copy-Editing Dittography Scan"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text"],
        "properties": {"text": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["repeats", "clean"],
        "properties": {"repeats": {"type": "array"}, "clean": {"type": "boolean"}},
    },
})
def duplicate_adjacent_word_scan(text: str) -> dict[str, Any]:
    """Detect immediately adjacent case-insensitive duplicate words."""
    if not text.strip():
        raise ValueError("text must not be blank.")
    hits = [m.group(1) for m in re.finditer(r"\b([A-Za-z]+)\s+\1\b", text, flags=re.IGNORECASE)]
    return {"repeats": hits, "clean": len(hits) == 0}
