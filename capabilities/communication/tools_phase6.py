"""Phase 6 expanded verified capabilities for Communication & Accessibility."""

from __future__ import annotations

import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "communication.readability.type_token_lexical_richness",
    "name": "Text Type-Token Ratio (TTR) & Root TTR Lexical Diversity",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "writing_clarity",
    "description": "Compute unique vocabulary count, raw Type-Token Ratio, and Guiraud's Root TTR length-invariant richness.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Guiraud (1954) Root Type-Token Lexical Diversity"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text"],
        "properties": {"text": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["total_tokens", "unique_types", "ttr", "root_ttr"],
        "properties": {"total_tokens": {"type": "integer"}, "unique_types": {"type": "integer"}, "ttr": {"type": "number"}, "root_ttr": {"type": "number"}},
    },
})
def type_token_lexical_richness(text: str) -> dict[str, Any]:
    """Measure prose vocabulary diversity cleanly via TTR & Root-TTR."""
    toks = re.findall(r"[a-z0-9']+", text.lower())
    if not toks:
        raise ValueError("Input must contain at least one word token.")
    uniq = len(set(toks))
    n = len(toks)
    return {
        "total_tokens": n,
        "unique_types": uniq,
        "ttr": round(uniq / n, 4),
        "root_ttr": round(uniq / (n ** 0.5), 4),
    }


@capability_tool({
    "tool_id": "communication.a11y.form_label_association",
    "name": "HTML Form Control Accessible Label (WCAG 1.3.1 / 3.3.2) Auditor",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "accessibility",
    "description": "Check HTML <input>, <select>, and <textarea> controls for explicit <label for=id> bindings or aria-label.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["WCAG 2.2 SC 1.3.1 & 3.3.2 Form Labeling"],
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
        "required": ["control_count", "unlabeled_controls", "compliant"],
        "properties": {"control_count": {"type": "integer"}, "unlabeled_controls": {"type": "array"}, "compliant": {"type": "boolean"}},
    },
})
def form_label_association(html: str) -> dict[str, Any]:
    """Audit form controls for explicit label association."""
    from lxml import html as lxml_html

    doc = lxml_html.fromstring(html)
    label_fors = {el.attrib.get("for", "") for el in doc.xpath("//label[@for]") if el.attrib.get("for")}
    controls = doc.xpath("//input[@type!='hidden' and @type!='submit'] | //select | //textarea")
    unlabeled: list[str] = []
    for c in controls:
        cid = c.attrib.get("id", "")
        has_aria = bool(c.attrib.get("aria-label") or c.attrib.get("aria-labelledby"))
        if not has_aria and (not cid or cid not in label_fors):
            unlabeled.append(c.attrib.get("name") or cid or c.tag)
    return {"control_count": len(controls), "unlabeled_controls": unlabeled, "compliant": len(unlabeled) == 0}


@capability_tool({
    "tool_id": "communication.i18n.plural_rule_select",
    "name": "CLDR Cardinal Plural Form Classifier",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "translation_i18n",
    "description": "Select the Unicode CLDR cardinal plural category ('zero','one','two','few','many','other') for English, French, Russian, Japanese, or Arabic.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Unicode CLDR Cardinal Plural Rules"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["locale", "count"],
        "properties": {"locale": {"type": "string", "enum": ["en", "fr", "ru", "ja", "ar"]}, "count": {"type": "integer", "minimum": 0}},
    },
    "output_schema": {
        "type": "object",
        "required": ["category", "locale", "count"],
        "properties": {"category": {"type": "string"}, "locale": {"type": "string"}, "count": {"type": "integer"}},
    },
})
def plural_rule_select(locale: str, count: int) -> dict[str, Any]:
    """Compute CLDR integer cardinal plural rule form."""
    n = count
    if locale == "ja":
        cat = "other"
    elif locale == "en":
        cat = "one" if n == 1 else "other"
    elif locale == "fr":
        cat = "one" if n in (0, 1) else "other"
    elif locale == "ru":
        m10, m100 = n % 10, n % 100
        if m10 == 1 and m100 != 11:
            cat = "one"
        elif 2 <= m10 <= 4 and not (12 <= m100 <= 14):
            cat = "few"
        else:
            cat = "many"
    else:  # ar
        m100 = n % 100
        if n == 0:
            cat = "zero"
        elif n == 1:
            cat = "one"
        elif n == 2:
            cat = "two"
        elif 3 <= m100 <= 10:
            cat = "few"
        elif 11 <= m100 <= 99:
            cat = "many"
        else:
            cat = "other"
    return {"category": cat, "locale": locale, "count": count}


@capability_tool({
    "tool_id": "communication.text.release_brief_format",
    "name": "Structured Changelog Bullet Announcement Composer",
    "version": "1.0.0",
    "category": "communication",
    "subcategory": "writing_clarity",
    "description": "Format typed release highlights (version, added, fixed, breaking) into clear user-facing Markdown announcement prose.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Accessible Release Communication Format"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["version", "added", "fixed"],
        "properties": {
            "version": {"type": "string", "minLength": 1},
            "added": {"type": "array", "items": {"type": "string"}},
            "fixed": {"type": "array", "items": {"type": "string"}},
            "breaking": {"type": "array", "items": {"type": "string"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["markdown", "item_count"],
        "properties": {"markdown": {"type": "string"}, "item_count": {"type": "integer"}},
    },
})
def release_brief_format(
    version: str, added: list[str], fixed: list[str], breaking: list[str] | None = None
) -> dict[str, Any]:
    """Compose crisp accessible release notes without buzzwords."""
    brk = breaking or []
    lines = [f"# Release {version}", ""]
    for title, items in (("Added", added), ("Fixed", fixed), ("Breaking Changes", brk)):
        lines.append(f"## {title}")
        if items:
            lines.extend(f"- {it}" for it in items)
        else:
            lines.append("- None")
        lines.append("")
    return {"markdown": "\n".join(lines), "item_count": len(added) + len(fixed) + len(brk)}
