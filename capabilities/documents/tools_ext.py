"""Documents and Files Phase 2 capabilities (patching, link audit, CSV->MD, redaction, dir tree)."""

from __future__ import annotations

import csv
import io
import re
from pathlib import Path
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "documents.text.line_patch_apply",
    "name": "Exact Multi-Hunk Text Patcher",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Apply exact target->replacement text hunks deterministically, aborting atomically if any target is missing.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Atomic search-replace patching"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["content", "edits"],
        "properties": {
            "content": {"type": "string"},
            "edits": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "required": ["target", "replacement"],
                    "properties": {"target": {"type": "string", "minLength": 1}, "replacement": {"type": "string"}},
                },
            },
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["patched_content", "applied_count"],
        "properties": {"patched_content": {"type": "string"}, "applied_count": {"type": "integer"}},
    },
})
def line_patch_apply(content: str, edits: list[dict[str, str]]) -> dict[str, Any]:
    for idx, ed in enumerate(edits):
        if ed["target"] not in content:
            raise ValueError(f"Hunk {idx} target not found in content.")
    result = content
    for ed in edits:
        result = result.replace(ed["target"], ed["replacement"], 1)
    return {"patched_content": result, "applied_count": len(edits)}


@capability_tool({
    "tool_id": "documents.markdown.link_audit",
    "name": "Markdown & Obsidian Wikilink Extractor",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Extract standard Markdown links [text](url) and Obsidian [[wikilinks]] from Markdown content.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["CommonMark & Obsidian Wikilink syntax"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["markdown"],
        "properties": {"markdown": {"type": "string"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["markdown_links", "wikilinks"],
        "properties": {"markdown_links": {"type": "array"}, "wikilinks": {"type": "array"}},
    },
})
def markdown_link_audit(markdown: str) -> dict[str, Any]:
    md_links = [{"text": m.group(1), "target": m.group(2)} for m in re.finditer(r"\[([^\]]+)\]\(([^)]+)\)", markdown)]
    wikis = [m.group(1).split("|", 1)[0].strip() for m in re.finditer(r"\[\[([^\]]+)\]\]", markdown)]
    return {"markdown_links": md_links, "wikilinks": wikis}


@capability_tool({
    "tool_id": "documents.data.csv_to_markdown_table",
    "name": "CSV to GitHub-Flavored Markdown Table",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Convert CSV rows into a clean, pipe-escaped GitHub-Flavored Markdown table.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["GFM Tables Specification"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["csv_text"],
        "properties": {"csv_text": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["markdown_table", "row_count"],
        "properties": {"markdown_table": {"type": "string"}, "row_count": {"type": "integer"}},
    },
})
def csv_to_markdown_table(csv_text: str) -> dict[str, Any]:
    rows = list(csv.reader(io.StringIO(csv_text.strip())))
    if not rows:
        raise ValueError("CSV input is empty.")
    headers = [c.replace("|", "\\|") for c in rows[0]]
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    for r in rows[1:]:
        padded = r + [""] * max(0, len(headers) - len(r))
        escaped = [c.replace("|", "\\|") for c in padded[: len(headers)]]
        lines.append("| " + " | ".join(escaped) + " |")
    return {"markdown_table": "\n".join(lines), "row_count": max(0, len(rows) - 1)}


@capability_tool({
    "tool_id": "documents.text.redact_terms",
    "name": "Deterministic Term & Pattern Document Redactor",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Mask specified sensitive terms in text with a replacement placeholder and report replacement counts.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Document sanitization"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text", "terms"],
        "properties": {
            "text": {"type": "string"},
            "terms": {"type": "array", "items": {"type": "string", "minLength": 1}, "minItems": 1},
            "mask": {"type": "string"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["redacted_text", "replacements"],
        "properties": {"redacted_text": {"type": "string"}, "replacements": {"type": "integer"}},
    },
})
def redact_terms(text: str, terms: list[str], mask: str = "[REDACTED]") -> dict[str, Any]:
    out = text
    total = 0
    for term in terms:
        out, n = re.subn(re.escape(term), mask, out, flags=re.IGNORECASE)
        total += n
    return {"redacted_text": out, "replacements": total}


@capability_tool({
    "tool_id": "documents.files.tree_snapshot",
    "name": "Directory Tree Snapshot Generator",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "archives_hashing",
    "description": "Render an ASCII directory tree up to max_depth while skipping .git and __pycache__ folders.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["POSIX tree directory listing"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["directory"],
        "properties": {
            "directory": {"type": "string", "minLength": 1},
            "max_depth": {"type": "integer", "minimum": 1, "maximum": 6},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["tree", "entry_count"],
        "properties": {"tree": {"type": "string"}, "entry_count": {"type": "integer"}},
    },
})
def directory_tree_snapshot(directory: str, max_depth: int = 3) -> dict[str, Any]:
    if not directory.strip():
        raise ValueError("directory must not be blank.")
    root = Path(directory).resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"Directory not found: {directory}")
    skip = {".git", "__pycache__", "node_modules", ".omni"}
    lines = [root.name + "/"]
    count = 0

    def walk(cur: Path, prefix: str, depth: int) -> None:
        nonlocal count
        if depth > max_depth:
            return
        items = [p for p in sorted(cur.iterdir(), key=lambda x: (x.is_file(), x.name.lower())) if p.name not in skip]
        for idx, item in enumerate(items):
            is_last = idx == len(items) - 1
            branch = "`-- " if is_last else "|-- "
            lines.append(f"{prefix}{branch}{item.name}{'/' if item.is_dir() else ''}")
            count += 1
            if item.is_dir():
                walk(item, prefix + ("    " if is_last else "|   "), depth + 1)

    walk(root, "", 1)
    return {"tree": "\n".join(lines), "entry_count": count}
