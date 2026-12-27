"""Communication and Accessibility Phase 2 capabilities (SMOG/Coleman-Liau, alt-text, ARIA, sentences, ICU i18n)."""

from __future__ import annotations

import math
import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "communication.readability.smog_coleman_liau",
    "name": "SMOG & Coleman-Liau Readability Grade Calculator",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "readability_clarity",
    "description": "Compute Coleman-Liau Index and SMOG readability grade levels from character, word, and sentence counts.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Coleman & Liau 1975", "McLaughlin 1969 SMOG"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text"],
        "properties": {"text": {"type": "string", "minLength": 10}},
    },
    "output_schema": {
        "type": "object",
        "required": ["coleman_liau_grade", "smog_grade", "polysyllable_count"],
        "properties": {
            "coleman_liau_grade": {"type": "number"},
            "smog_grade": {"type": "number"},
            "polysyllable_count": {"type": "integer"},
        },
    },
})
def smog_coleman_liau(text: str) -> dict[str, Any]:
    sentences = max(1, len([s for s in re.split(r"[.!?]+", text) if s.strip()]))
    words = re.findall(r"[A-Za-z]+", text)
    wc = max(1, len(words))
    letters = sum(len(w) for w in words)
    L = (letters / wc) * 100.0
    S = (sentences / wc) * 100.0
    cli = 0.0588 * L - 0.296 * S - 15.8

    polys = 0
    for w in words:
        groups = re.findall(r"[aeiouy]{1,2}", re.sub(r"(?:es|ed|e)$", "", w.lower()))
        if len(groups) >= 3:
            polys += 1
    smog = 1.0430 * math.sqrt(polys * (30.0 / sentences)) + 3.1291
    return {
        "coleman_liau_grade": round(cli, 2),
        "smog_grade": round(smog, 2),
        "polysyllable_count": polys,
    }


@capability_tool({
    "tool_id": "communication.a11y.alt_text_lint",
    "name": "Image Alt-Text Quality Auditor",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "accessibility_structure",
    "description": "Audit image alt texts for redundant 'image of'/'picture of' prefixes, raw filenames, and excessive length (>125 chars).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["WAI Alt Text Decision Tree"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["alt_texts"],
        "properties": {"alt_texts": {"type": "array", "items": {"type": "string"}, "minItems": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["issues", "passed"],
        "properties": {"issues": {"type": "array"}, "passed": {"type": "boolean"}},
    },
})
def alt_text_lint(alt_texts: list[str]) -> dict[str, Any]:
    issues: list[dict[str, str]] = []
    for idx, alt in enumerate(alt_texts):
        s = alt.strip()
        if re.match(r"^(image|picture|photo|graphic)\s+of\b", s, re.IGNORECASE):
            issues.append({"index": str(idx), "issue": "Avoid redundant 'image/picture of' prefix."})
        if re.search(r"\.(png|jpe?g|webp|gif|svg)$", s, re.IGNORECASE):
            issues.append({"index": str(idx), "issue": "Alt text looks like a raw filename."})
        if len(s) > 125:
            issues.append({"index": str(idx), "issue": "Alt text exceeds 125 characters; consider longdesc/caption."})
    return {"issues": issues, "passed": len(issues) == 0}


@capability_tool({
    "tool_id": "communication.a11y.aria_role_validate",
    "name": "WAI-ARIA Role & Required Attribute Validator",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "accessibility_structure",
    "description": "Validate HTML element ARIA role names and required attributes (e.g. checkbox->aria-checked, slider->aria-valuenow).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["W3C WAI-ARIA 1.2"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["role", "attributes"],
        "properties": {
            "role": {"type": "string", "minLength": 1},
            "attributes": {"type": "array", "items": {"type": "string"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["valid", "missing_attributes", "known_role"],
        "properties": {
            "valid": {"type": "boolean"},
            "missing_attributes": {"type": "array"},
            "known_role": {"type": "boolean"},
        },
    },
})
def aria_role_validate(role: str, attributes: list[str]) -> dict[str, Any]:
    required_map = {
        "button": [],
        "dialog": [],
        "tablist": [],
        "tab": [],
        "tabpanel": [],
        "checkbox": ["aria-checked"],
        "switch": ["aria-checked"],
        "slider": ["aria-valuenow", "aria-valuemin", "aria-valuemax"],
        "combobox": ["aria-expanded"],
    }
    rl = role.strip().lower()
    if rl not in required_map:
        return {"valid": False, "missing_attributes": [], "known_role": False}
    attrs = {a.lower() for a in attributes}
    missing = [req for req in required_map[rl] if req not in attrs]
    return {"valid": len(missing) == 0, "missing_attributes": missing, "known_role": True}


@capability_tool({
    "tool_id": "communication.text.sentence_split_stats",
    "name": "Abbreviation-Aware Sentence Segmenter",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "readability_clarity",
    "description": "Segment prose into sentences while respecting common abbreviations (Dr., Mr., e.g., i.e.) and compute length stats.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Abbreviation-protected sentence boundary detection"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text"],
        "properties": {"text": {"type": "string", "minLength": 2}},
    },
    "output_schema": {
        "type": "object",
        "required": ["sentences", "sentence_count", "avg_words_per_sentence"],
        "properties": {
            "sentences": {"type": "array"},
            "sentence_count": {"type": "integer"},
            "avg_words_per_sentence": {"type": "number"},
        },
    },
})
def sentence_split_stats(text: str) -> dict[str, Any]:
    protected = re.sub(r"\b(Dr|Mr|Mrs|Ms|Prof|e\.g|i\.e|vs)\.", r"\1<DOT>", text)
    parts = [p.replace("<DOT>", ".").strip() for p in re.split(r"(?<=[.!?])\s+", protected.strip()) if p.strip()]
    wc_sum = sum(len(p.split()) for p in parts)
    avg = round(wc_sum / len(parts), 2) if parts else 0.0
    return {"sentences": parts, "sentence_count": len(parts), "avg_words_per_sentence": avg}


@capability_tool({
    "tool_id": "communication.localization.icu_placeholder_check",
    "name": "i18n Translation Placeholder Parity Checker",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "readability_clarity",
    "description": "Verify that translated UI/localization strings preserve the exact set of {variable} placeholders from the source string.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["ICU MessageFormat / gettext variable parity"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["source_text", "translated_text"],
        "properties": {"source_text": {"type": "string"}, "translated_text": {"type": "string"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["valid", "missing_placeholders", "extra_placeholders"],
        "properties": {
            "valid": {"type": "boolean"},
            "missing_placeholders": {"type": "array"},
            "extra_placeholders": {"type": "array"},
        },
    },
})
def icu_placeholder_check(source_text: str, translated_text: str) -> dict[str, Any]:
    src = set(re.findall(r"\{([A-Za-z0-9_]+)", source_text))
    dst = set(re.findall(r"\{([A-Za-z0-9_]+)", translated_text))
    missing = sorted(src - dst)
    extra = sorted(dst - src)
    return {"valid": not missing and not extra, "missing_placeholders": missing, "extra_placeholders": extra}
