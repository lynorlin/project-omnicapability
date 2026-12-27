"""Phase 5 expanded verified capabilities for Documents & Files."""

from __future__ import annotations

import csv
import fnmatch
import io
import textwrap
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "documents.text.word_wrap_columns",
    "name": "Paragraph Column Word-Wrapper",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Hard-wrap prose paragraphs cleanly to a target column width while preserving blank-line paragraph breaks.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Python textwrap Deterministic Line Wrapping"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text", "width"],
        "properties": {"text": {"type": "string", "minLength": 1}, "width": {"type": "integer", "minimum": 20, "maximum": 200}},
    },
    "output_schema": {
        "type": "object",
        "required": ["wrapped_text", "line_count"],
        "properties": {"wrapped_text": {"type": "string"}, "line_count": {"type": "integer"}},
    },
})
def word_wrap_columns(text: str, width: int) -> dict[str, Any]:
    """Wrap paragraphs cleanly without exceeding max column width."""
    paras = text.split("\n\n")
    wrapped_paras = [textwrap.fill(p.strip(), width=width) if p.strip() else "" for p in paras]
    out = "\n\n".join(wrapped_paras)
    return {"wrapped_text": out, "line_count": len(out.splitlines())}


@capability_tool({
    "tool_id": "documents.data.csv_column_reorder",
    "name": "CSV Column Projection & Rename Transformer",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Project, reorder, or rename columns in an RFC 4180 CSV document cleanly via stdlib csv.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RFC 4180 CSV Projection Transform"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["csv_text", "columns"],
        "properties": {
            "csv_text": {"type": "string", "minLength": 3},
            "columns": {"type": "array", "minItems": 1, "items": {"type": "string"}},
            "rename_map": {"type": "object"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["csv_text", "row_count", "output_columns"],
        "properties": {"csv_text": {"type": "string"}, "row_count": {"type": "integer"}, "output_columns": {"type": "array"}},
    },
})
def csv_column_reorder(
    csv_text: str, columns: list[str], rename_map: dict[str, str] | None = None
) -> dict[str, Any]:
    """Project and optionally rename CSV columns deterministically."""
    reader = csv.DictReader(io.StringIO(csv_text))
    if not reader.fieldnames:
        raise ValueError("CSV input missing header row.")
    for col in columns:
        if col not in reader.fieldnames:
            raise ValueError(f"Requested column '{col}' missing from CSV headers {reader.fieldnames}.")
    rmap = rename_map or {}
    out_cols = [rmap.get(c, c) for c in columns]
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=out_cols, lineterminator="\n")
    writer.writeheader()
    count = 0
    for row in reader:
        writer.writerow({rmap.get(c, c): row.get(c, "") for c in columns})
        count += 1
    return {"csv_text": buf.getvalue(), "row_count": count, "output_columns": out_cols}


@capability_tool({
    "tool_id": "documents.files.ignore_pattern_filter",
    "name": "Gitignore-Style Path Filter & Partitioner",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "file_hashing_dedup",
    "description": "Partition candidate file paths into kept vs ignored sets given .gitignore-style exclusion patterns.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["POSIX Glob & .gitignore Path Exclusion"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["paths", "ignore_patterns"],
        "properties": {
            "paths": {"type": "array", "minItems": 1, "items": {"type": "string"}},
            "ignore_patterns": {"type": "array", "items": {"type": "string"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["kept", "ignored"],
        "properties": {"kept": {"type": "array", "items": {"type": "string"}}, "ignored": {"type": "array", "items": {"type": "string"}}},
    },
})
def ignore_pattern_filter(paths: list[str], ignore_patterns: list[str]) -> dict[str, Any]:
    """Filter paths cleanly against ignore wildcard rules."""
    kept, ignored = [], []
    for p in paths:
        norm = p.replace("\\", "/")
        parts = norm.split("/")
        hit = any(
            fnmatch.fnmatch(norm, pat) or any(fnmatch.fnmatch(seg, pat.rstrip("/")) for seg in parts)
            for pat in ignore_patterns
        )
        (ignored if hit else kept).append(p)
    return {"kept": kept, "ignored": ignored}
