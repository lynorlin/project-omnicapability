"""Phase 11 expanded verified capabilities for Documents & Files."""

from __future__ import annotations

import re
import tomllib
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "documents.markdown_html_text.markdown_link_reference_audit",
    "name": "Markdown Reference-Style Link [label][ref] Definition Auditor",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Audit CommonMark reference links [label][ref] against [ref]: url definitions for missing or unused refs.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["CommonMark Link Reference Definitions"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["markdown"],
        "properties": {"markdown": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["missing_definitions", "unused_definitions", "clean"],
        "properties": {"missing_definitions": {"type": "array"}, "unused_definitions": {"type": "array"}, "clean": {"type": "boolean"}},
    },
})
def markdown_link_reference_audit(markdown: str) -> dict[str, Any]:
    """Compare Markdown reference link usages against reference definitions."""
    if not markdown.strip():
        raise ValueError("markdown must not be blank.")
    defs = {m.group(1).strip().lower() for m in re.finditer(r"^\s*\[([^\]]+)\]:\s+\S+", markdown, flags=re.MULTILINE)}
    uses = {m.group(1).strip().lower() for m in re.finditer(r"\[[^\]]+\]\[([^\]]+)\]", markdown)}
    missing = sorted(uses - defs)
    unused = sorted(defs - uses)
    return {"missing_definitions": missing, "unused_definitions": unused, "clean": not missing and not unused}


@capability_tool({
    "tool_id": "documents.archives_hashing.toml_dotted_key_syntax_lint",
    "name": "Python Stdlib tomllib TOML Validator & Top-Level Section Inspector",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "archives_hashing",
    "description": "Parse TOML manifests (pyproject.toml, Cargo.toml) using stdlib tomllib and summarize top-level keys.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["TOML v1.0.0 / Python PEP 680 tomllib"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["toml_text"],
        "properties": {"toml_text": {"type": "string", "minLength": 3}},
    },
    "output_schema": {
        "type": "object",
        "required": ["valid", "top_level_keys", "error"],
        "properties": {"valid": {"type": "boolean"}, "top_level_keys": {"type": "array"}, "error": {"type": "string"}},
    },
})
def toml_dotted_key_syntax_lint(toml_text: str) -> dict[str, Any]:
    """Validate TOML config syntax via Python tomllib."""
    if not toml_text.strip():
        raise ValueError("toml_text must not be blank.")
    try:
        parsed = tomllib.loads(toml_text)
        return {"valid": True, "top_level_keys": sorted(parsed.keys()), "error": ""}
    except tomllib.TOMLDecodeError as exc:
        return {"valid": False, "top_level_keys": [], "error": str(exc)}


@capability_tool({
    "tool_id": "documents.markdown_html_text.html_entity_unescape_ratio",
    "name": "HTML Text Node Bare Ampersand & Named Entity Auditor",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Scan stripped HTML text content for raw unescaped ampersands '&' not forming valid HTML character entities.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["WHATWG HTML Character References Validation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["html"],
        "properties": {"html": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["bare_ampersands", "entity_count", "clean"],
        "properties": {"bare_ampersands": {"type": "integer"}, "entity_count": {"type": "integer"}, "clean": {"type": "boolean"}},
    },
})
def html_entity_unescape_ratio(html: str) -> dict[str, Any]:
    """Detect bare ampersands in HTML text outside valid &entity; sequences."""
    if not html.strip():
        raise ValueError("html must not be blank.")
    text_only = re.sub(r"<[^>]+>", " ", html)
    entities = len(re.findall(r"&(?:[a-zA-Z][a-zA-Z0-9]+|#\d+|#x[0-9a-fA-F]+);", text_only))
    bare = len(re.findall(r"&(?!(?:[a-zA-Z][a-zA-Z0-9]+|#\d+|#x[0-9a-fA-F]+);)", text_only))
    return {"bare_ampersands": bare, "entity_count": entities, "clean": bare == 0}


@capability_tool({
    "tool_id": "documents.archives_hashing.csv_header_bom_whitespace_lint",
    "name": "CSV Header Row UTF-8 BOM, Duplicate & Whitespace Linter",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "archives_hashing",
    "description": "Audit CSV first header row for leading UTF-8 BOM, padded column names, blank columns, and duplicate headers.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RFC 4180 CSV Header Hygiene"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["csv_text"],
        "properties": {"csv_text": {"type": "string", "minLength": 3}},
    },
    "output_schema": {
        "type": "object",
        "required": ["has_bom", "duplicate_headers", "padded_headers", "clean"],
        "properties": {"has_bom": {"type": "boolean"}, "duplicate_headers": {"type": "array"}, "padded_headers": {"type": "array"}, "clean": {"type": "boolean"}},
    },
})
def csv_header_bom_whitespace_lint(csv_text: str) -> dict[str, Any]:
    """Check CSV header row for BOM, padding whitespace, and duplicates."""
    if not csv_text.strip():
        raise ValueError("csv_text must not be blank.")
    has_bom = csv_text.startswith("\ufeff")
    first_line = csv_text.lstrip("\ufeff").splitlines()[0]
    cols = [c for c in first_line.split(",")]
    padded = [c for c in cols if c != c.strip() or not c.strip()]
    seen: set[str] = set()
    dups: list[str] = []
    for c in cols:
        cn = c.strip()
        if cn in seen:
            dups.append(cn)
        seen.add(cn)
    return {
        "has_bom": has_bom,
        "duplicate_headers": dups,
        "padded_headers": padded,
        "clean": (not has_bom and not dups and not padded),
    }


@capability_tool({
    "tool_id": "documents.markdown_html_text.markdown_footnote_orphan_audit",
    "name": "GFM Markdown Footnote [^id] Reference vs Definition Parity",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Audit [^id] inline footnote citations against [^id]: footnote definitions for missing or unreferenced entries.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Pandoc / GitHub Flavored Markdown Footnotes"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["markdown"],
        "properties": {"markdown": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["missing_definitions", "unused_definitions", "clean"],
        "properties": {"missing_definitions": {"type": "array"}, "unused_definitions": {"type": "array"}, "clean": {"type": "boolean"}},
    },
})
def markdown_footnote_orphan_audit(markdown: str) -> dict[str, Any]:
    """Compare inline [^id] footnotes against [^id]: definitions."""
    if not markdown.strip():
        raise ValueError("markdown must not be blank.")
    defs = {m.group(1) for m in re.finditer(r"^\[\^([^\]]+)\]:", markdown, flags=re.MULTILINE)}
    uses = {m.group(1) for m in re.finditer(r"\[\^([^\]]+)\](?!:)", markdown)}
    missing = sorted(uses - defs)
    unused = sorted(defs - uses)
    return {"missing_definitions": missing, "unused_definitions": unused, "clean": not missing and not unused}
