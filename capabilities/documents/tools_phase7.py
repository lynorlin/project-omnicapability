"""Phase 7 expanded verified capabilities for Documents & Files."""

from __future__ import annotations

import io
import re
import zipfile
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "documents.markdown.table_column_align_check",
    "name": "Markdown Pipe Table Column Count Consistency Auditor",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Audit GFM Markdown pipe tables to ensure header, delimiter, and every data row have equal column counts.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["GitHub Flavored Markdown Table Specification"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["markdown"],
        "properties": {"markdown": {"type": "string", "minLength": 8}},
    },
    "output_schema": {
        "type": "object",
        "required": ["expected_columns", "mismatched_lines", "valid"],
        "properties": {"expected_columns": {"type": "integer"}, "mismatched_lines": {"type": "array"}, "valid": {"type": "boolean"}},
    },
})
def table_column_align_check(markdown: str) -> dict[str, Any]:
    """Validate GFM Markdown table column parity across all pipe rows."""
    rows = [(idx + 1, ln.strip()) for idx, ln in enumerate(markdown.splitlines()) if "|" in ln]
    if len(rows) < 2:
        raise ValueError("Input must contain at least a header and separator pipe row.")

    def _cols(line: str) -> int:
        s = line.strip("|")
        return len(s.split("|"))

    expected = _cols(rows[0][1])
    bad = [ln_no for ln_no, ln in rows if _cols(ln) != expected]
    return {"expected_columns": expected, "mismatched_lines": bad, "valid": len(bad) == 0}


@capability_tool({
    "tool_id": "documents.markdown.frontmatter_tag_normalize",
    "name": "Markdown Frontmatter Tag Slugger & Deduplicator",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Normalize mixed-case or space-separated frontmatter document tags into unique sorted lowercase kebab slugs.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Obsidian / Static-Site Tag Canonicalization"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["tags"],
        "properties": {"tags": {"type": "array", "minItems": 1, "items": {"type": "string"}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["normalized_tags", "deduplicated_count"],
        "properties": {"normalized_tags": {"type": "array"}, "deduplicated_count": {"type": "integer"}},
    },
})
def frontmatter_tag_normalize(tags: list[str]) -> dict[str, Any]:
    """Canonicalize note/document tags cleanly without duplicates."""
    slugs = sorted({re.sub(r"[^a-z0-9]+", "-", t.strip().lstrip("#").lower()).strip("-") for t in tags if t.strip()})
    slugs = [s for s in slugs if s]
    if not slugs:
        raise ValueError("No valid tag strings supplied.")
    return {"normalized_tags": slugs, "deduplicated_count": len(slugs)}


@capability_tool({
    "tool_id": "documents.archives.zip_slip_safety_audit",
    "name": "ZIP Archive Path-Traversal (Zip Slip) Inspector",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "archives_hashing",
    "description": "Inspect a base64/raw-bytes ZIP archive directory listing without extraction to flag '..' or rooted Zip-Slip paths.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Snyk Zip Slip Vulnerability Archive Member Validation"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["zip_hex"],
        "properties": {"zip_hex": {"type": "string", "minLength": 20}},
    },
    "output_schema": {
        "type": "object",
        "required": ["member_count", "unsafe_members", "safe_to_extract"],
        "properties": {"member_count": {"type": "integer"}, "unsafe_members": {"type": "array"}, "safe_to_extract": {"type": "boolean"}},
    },
})
def zip_slip_safety_audit(zip_hex: str) -> dict[str, Any]:
    """Audit in-memory ZIP archive filenames for Zip-Slip path escapes."""
    raw = bytes.fromhex(zip_hex.strip())
    with zipfile.ZipFile(io.BytesIO(raw), "r") as zf:
        names = zf.namelist()
    unsafe = []
    for name in names:
        norm = name.replace("\\", "/")
        if norm.startswith("/") or ".." in norm.split("/") or (len(norm) >= 2 and norm[1] == ":"):
            unsafe.append(name)
    return {"member_count": len(names), "unsafe_members": unsafe, "safe_to_extract": len(unsafe) == 0}


@capability_tool({
    "tool_id": "documents.text.reading_level_word_stats",
    "name": "Markdown Structural Element Density Counter",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Count headings, fenced code blocks, inline links, and non-empty paragraphs cleanly inside a Markdown document.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Structured Markdown Document Composition Metrics"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["markdown"],
        "properties": {"markdown": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["heading_count", "code_fence_count", "link_count", "paragraph_count"],
        "properties": {
            "heading_count": {"type": "integer"},
            "code_fence_count": {"type": "integer"},
            "link_count": {"type": "integer"},
            "paragraph_count": {"type": "integer"},
        },
    },
})
def reading_level_word_stats(markdown: str) -> dict[str, Any]:
    """Extract structural Markdown composition metrics cleanly."""
    headings = len(re.findall(r"^#{1,6}\s+.+$", markdown, re.MULTILINE))
    fences = len(re.findall(r"^```", markdown, re.MULTILINE)) // 2
    links = len(re.findall(r"\[[^\]]+\]\([^)]+\)", markdown))
    blocks = [b.strip() for b in re.split(r"\n\s*\n", markdown) if b.strip()]
    return {
        "heading_count": headings,
        "code_fence_count": fences,
        "link_count": links,
        "paragraph_count": len(blocks),
    }
