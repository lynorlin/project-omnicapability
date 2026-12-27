"""Communication and Accessibility department capabilities."""

from __future__ import annotations

import re
from collections import Counter
from typing import Any

from core.runtime.engine import capability_tool


def _count_syllables(word: str) -> int:
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 0
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w)
    w = re.sub(r"^y", "", w)
    groups = re.findall(r"[aeiouy]{1,2}", w)
    return max(1, len(groups))


@capability_tool({
    "tool_id": "communication.readability.flesch_kincaid",
    "name": "Flesch-Kincaid Readability Analyzer",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "readability_clarity",
    "description": "Compute Flesch Reading Ease, Flesch-Kincaid Grade Level, average sentence length, and syllable density.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Kincaid et al. 1975 Readability Formulas"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text"],
        "properties": {"text": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["flesch_reading_ease", "fk_grade_level", "word_count", "sentence_count"],
        "properties": {
            "flesch_reading_ease": {"type": "number"},
            "fk_grade_level": {"type": "number"},
            "word_count": {"type": "integer"},
            "sentence_count": {"type": "integer"},
        },
    },
})
def flesch_kincaid(text: str) -> dict[str, Any]:
    sentences = [s for s in re.split(r"[.!?]+", text) if s.strip()]
    words = re.findall(r"[A-Za-z]+", text)
    sc = max(1, len(sentences))
    wc = max(1, len(words))
    sylls = sum(_count_syllables(w) for w in words)
    ease = 206.835 - 1.015 * (wc / sc) - 84.6 * (sylls / wc)
    grade = 0.39 * (wc / sc) + 11.8 * (sylls / wc) - 15.59
    return {
        "flesch_reading_ease": round(ease, 2),
        "fk_grade_level": round(grade, 2),
        "word_count": len(words),
        "sentence_count": len(sentences),
    }


@capability_tool({
    "tool_id": "communication.language.script_detect",
    "name": "Unicode Writing Script & Character Detector",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "readability_clarity",
    "description": "Classify text character distributions across Unicode scripts (Latin, Cyrillic, Arabic, Devanagari, CJK, Hangul).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Unicode Block Ranges"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text"],
        "properties": {"text": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["primary_script", "script_counts"],
        "properties": {"primary_script": {"type": "string"}, "script_counts": {"type": "object"}},
    },
})
def script_detect(text: str) -> dict[str, Any]:
    counts: Counter[str] = Counter()
    for ch in text:
        if not ch.isalpha():
            continue
        cp = ord(ch)
        if 0x0041 <= cp <= 0x024F:
            counts["Latin"] += 1
        elif 0x0400 <= cp <= 0x04FF:
            counts["Cyrillic"] += 1
        elif 0x0600 <= cp <= 0x06FF:
            counts["Arabic"] += 1
        elif 0x0900 <= cp <= 0x097F:
            counts["Devanagari"] += 1
        elif 0x4E00 <= cp <= 0x9FFF:
            counts["CJK"] += 1
        elif 0xAC00 <= cp <= 0xD7AF:
            counts["Hangul"] += 1
        else:
            counts["Other"] += 1
    primary = counts.most_common(1)[0][0] if counts else "Unknown"
    return {"primary_script": primary, "script_counts": dict(counts)}


@capability_tool({
    "tool_id": "communication.clarity.jargon_passive_audit",
    "name": "Plain-Language Jargon & Sentence-Length Auditor",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "readability_clarity",
    "description": "Flag overly long sentences (>28 words) and corporate/AI cliché phrases to improve clarity.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["PlainLanguage.gov Federal Plain Language Guidelines"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text"],
        "properties": {"text": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["long_sentences", "cliches_found", "clarity_ok"],
        "properties": {
            "long_sentences": {"type": "array"},
            "cliches_found": {"type": "array"},
            "clarity_ok": {"type": "boolean"},
        },
    },
})
def jargon_passive_audit(text: str) -> dict[str, Any]:
    cliches = ("synergy", "leverage", "delve", "game-changer", "seamless", "elevate", "unleash", "paradigm shift")
    sents = [s.strip() for s in re.split(r"[.!?]+", text) if s.strip()]
    long_sents = [s for s in sents if len(s.split()) > 28]
    low = text.lower()
    found = [c for c in cliches if c in low]
    return {"long_sentences": long_sents, "cliches_found": found, "clarity_ok": not long_sents and not found}


@capability_tool({
    "tool_id": "communication.a11y.heading_outline_check",
    "name": "Document Heading Outline Hierarchy Validator",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "accessibility_structure",
    "description": "Verify that a document's heading levels (1..6) start at H1, avoid multiple H1s, and never skip levels.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["WCAG 1.3.1 / 2.4.6 Headings"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["levels"],
        "properties": {"levels": {"type": "array", "items": {"type": "integer", "minimum": 1, "maximum": 6}, "minItems": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["valid", "issues"],
        "properties": {"valid": {"type": "boolean"}, "issues": {"type": "array"}},
    },
})
def heading_outline_check(levels: list[int]) -> dict[str, Any]:
    issues: list[str] = []
    if levels[0] != 1:
        issues.append(f"Outline starts with h{levels[0]} instead of h1.")
    if levels.count(1) > 1:
        issues.append(f"Found {levels.count(1)} H1 headings; prefer a single primary H1.")
    for i in range(1, len(levels)):
        if levels[i] - levels[i - 1] > 1:
            issues.append(f"Skipped heading level at index {i}: h{levels[i-1]} -> h{levels[i]}.")
    return {"valid": len(issues) == 0, "issues": issues}


@capability_tool({
    "tool_id": "communication.a11y.keyboard_tabindex_audit",
    "name": "Keyboard Focus & Tabindex Accessibility Auditor",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "accessibility_structure",
    "description": "Detect positive tabindex (>0) anti-patterns and clickable non-semantic div/span elements in HTML.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["WCAG 2.1.1 Keyboard & 2.4.3 Focus Order"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["html"],
        "properties": {"html": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["issues", "accessible"],
        "properties": {"issues": {"type": "array"}, "accessible": {"type": "boolean"}},
    },
})
def keyboard_tabindex_audit(html: str) -> dict[str, Any]:
    issues: list[str] = []
    for m in re.finditer(r'tabindex=["\']?(\d+)', html, re.IGNORECASE):
        if int(m.group(1)) > 0:
            issues.append(f"Positive tabindex={m.group(1)} disrupts natural DOM focus order.")
    for m in re.finditer(r"<(div|span)\b([^>]*onclick=[^>]*)>", html, re.IGNORECASE):
        attrs = m.group(2)
        if "role=" not in attrs.lower() or "tabindex=" not in attrs.lower():
            issues.append(f"Interactive <{m.group(1)}> with onclick lacks semantic role or tabindex='0'.")
    return {"issues": issues, "accessible": len(issues) == 0}


@capability_tool({
    "tool_id": "communication.summary.meeting_action_extract",
    "name": "Meeting Notes Action-Item Extractor",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "readability_clarity",
    "description": "Extract explicit action items, owners (@mentions), and checklists from raw meeting notes.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Deterministic action marker parsing"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["notes"],
        "properties": {"notes": {"type": "string", "minLength": 3}},
    },
    "output_schema": {
        "type": "object",
        "required": ["action_items", "count"],
        "properties": {"action_items": {"type": "array"}, "count": {"type": "integer"}},
    },
})
def meeting_action_extract(notes: str) -> dict[str, Any]:
    items = []
    for ln in notes.splitlines():
        clean = ln.strip()
        if re.match(r"^(?:[-*]\s*\[\s*\]|ACTION:|TODO:)", clean, re.IGNORECASE):
            owners = re.findall(r"@([A-Za-z0-9_-]+)", clean)
            items.append({"text": clean, "owners": owners})
    return {"action_items": items, "count": len(items)}


@capability_tool({
    "tool_id": "communication.text.plain_language_metrics",
    "name": "Lexical Diversity & Reading-Time Estimator",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "readability_clarity",
    "description": "Compute word count, unique words, type-token ratio, and estimated silent reading / speaking durations.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Type-Token Ratio lexical statistics"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text"],
        "properties": {"text": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["word_count", "unique_words", "type_token_ratio", "speaking_minutes"],
        "properties": {
            "word_count": {"type": "integer"},
            "unique_words": {"type": "integer"},
            "type_token_ratio": {"type": "number"},
            "speaking_minutes": {"type": "number"},
        },
    },
})
def plain_language_metrics(text: str) -> dict[str, Any]:
    words = [w.lower() for w in re.findall(r"[A-Za-z0-9']+", text)]
    uniq = len(set(words))
    ttr = round(uniq / len(words), 4) if words else 0.0
    return {
        "word_count": len(words),
        "unique_words": uniq,
        "type_token_ratio": ttr,
        "speaking_minutes": round(len(words) / 135.0, 2),
    }
