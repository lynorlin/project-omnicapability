"""Phase 8 expanded verified capabilities for Documents & Files."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "documents.markdown_html_text.codeblock_language_audit",
    "name": "Markdown Fenced Code Block Syntax-Tag Auditor",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Verify opening fenced code blocks (```) in Markdown declare an explicit syntax highlighting language tag.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["markdownlint MD040 Fenced Code Language Check"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["markdown"],
        "properties": {"markdown": {"type": "string", "minLength": 6}},
    },
    "output_schema": {
        "type": "object",
        "required": ["block_count", "untagged_lines", "clean"],
        "properties": {"block_count": {"type": "integer"}, "untagged_lines": {"type": "array"}, "clean": {"type": "boolean"}},
    },
})
def codeblock_language_audit(markdown: str) -> dict[str, Any]:
    """Check Markdown fenced code blocks for missing language annotations."""
    in_block = False
    blocks = 0
    untagged: list[int] = []
    for idx, raw in enumerate(markdown.splitlines(), start=1):
        s = raw.strip()
        if s.startswith("```"):
            if not in_block:
                blocks += 1
                if len(s[3:].strip()) == 0:
                    untagged.append(idx)
                in_block = True
            else:
                in_block = False
    if blocks == 0:
        raise ValueError("No fenced code blocks found in Markdown.")
    return {"block_count": blocks, "untagged_lines": untagged, "clean": len(untagged) == 0}


@capability_tool({
    "tool_id": "documents.archives_hashing.sha256_tree_manifest_build",
    "name": "Sorted Relative-Path SHA-256 Tree Release Manifest Builder",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "archives_hashing",
    "description": "Hash all regular files under root_path read-only into a reproducible sorted SHA256SUMS manifest dictionary.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Deterministic Release Artifact SHA256SUMS Generation"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["root_path"],
        "properties": {"root_path": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["file_count", "manifest"],
        "properties": {"file_count": {"type": "integer"}, "manifest": {"type": "object"}},
    },
})
def sha256_tree_manifest_build(root_path: str) -> dict[str, Any]:
    """Generate sorted relative-path SHA-256 file manifest read-only."""
    root = Path(root_path)
    if not root.is_dir():
        raise FileNotFoundError(f"Directory not found: {root_path}")
    manifest: dict[str, str] = {}
    for p in sorted(root.rglob("*")):
        if p.is_file():
            rel = str(p.relative_to(root)).replace("\\", "/")
            manifest[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    return {"file_count": len(manifest), "manifest": manifest}


@capability_tool({
    "tool_id": "documents.markdown_html_text.glossary_term_bold_lint",
    "name": "Technical Document Terminology Spelling & Casing Consistency Check",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Verify canonical technical product/term spellings appear with consistent case across Markdown prose.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Technical Editing Term Casing Enforcement"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text", "canonical_terms"],
        "properties": {
            "text": {"type": "string", "minLength": 5},
            "canonical_terms": {"type": "array", "minItems": 1, "items": {"type": "string"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["mismatches", "consistent"],
        "properties": {"mismatches": {"type": "array"}, "consistent": {"type": "boolean"}},
    },
})
def glossary_term_bold_lint(text: str, canonical_terms: list[str]) -> dict[str, Any]:
    """Detect inconsistent case variants of canonical domain terms."""
    mismatches = []
    for term in canonical_terms:
        rx = re.compile(rf"\b{re.escape(term)}\b", re.IGNORECASE)
        for m in rx.finditer(text):
            if m.group(0) != term:
                mismatches.append({"found": m.group(0), "expected": term})
    return {"mismatches": mismatches, "consistent": len(mismatches) == 0}


@capability_tool({
    "tool_id": "documents.archives_hashing.jsonl_line_schema_filter",
    "name": "NDJSON / JSONL Streaming Line Validator & Clean Row Filter",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "archives_hashing",
    "description": "Validate every non-empty line in JSON Lines text reporting malformed line numbers and clean parsed dict records.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["JSON Lines (NDJSON) Per-Record Structural Validation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["jsonl_text"],
        "properties": {"jsonl_text": {"type": "string", "minLength": 2}},
    },
    "output_schema": {
        "type": "object",
        "required": ["valid_count", "invalid_lines", "records"],
        "properties": {"valid_count": {"type": "integer"}, "invalid_lines": {"type": "array"}, "records": {"type": "array"}},
    },
})
def jsonl_line_schema_filter(jsonl_text: str) -> dict[str, Any]:
    """Validate NDJSON records line by line without crashing on bad lines."""
    lines = [ln for ln in jsonl_text.splitlines() if ln.strip()]
    if not lines:
        raise ValueError("jsonl_text contains no non-empty lines.")
    records = []
    bad: list[int] = []
    for idx, raw in enumerate(lines, start=1):
        try:
            obj = json.loads(raw)
            if isinstance(obj, dict):
                records.append(obj)
            else:
                bad.append(idx)
        except json.JSONDecodeError:
            bad.append(idx)
    if not records and bad:
        raise ValueError("No valid JSON objects parsed in jsonl_text.")
    return {"valid_count": len(records), "invalid_lines": bad, "records": records}
