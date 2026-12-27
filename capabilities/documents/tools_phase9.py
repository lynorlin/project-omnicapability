"""Phase 9 expanded verified capabilities for Documents & Files."""

from __future__ import annotations

import csv
import io
import re
import zlib
from pathlib import Path
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "documents.markdown_html_text.heading_hierarchy_skip_lint",
    "name": "Markdown Heading Level Hierarchy Skip Auditor",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Scan Markdown ATX headers (#..######) ensuring levels never skip upward (e.g. H1 -> H3) cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["markdownlint MD001 Heading Increment Validation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["markdown"],
        "properties": {"markdown": {"type": "string", "minLength": 3}},
    },
    "output_schema": {
        "type": "object",
        "required": ["skipped_lines", "valid"],
        "properties": {"skipped_lines": {"type": "array"}, "valid": {"type": "boolean"}},
    },
})
def heading_hierarchy_skip_lint(markdown: str) -> dict[str, Any]:
    """Check Markdown header depths for non-sequential upward jumps."""
    prev: int | None = None
    skips: list[int] = []
    for idx, line in enumerate(markdown.splitlines(), start=1):
        m = re.match(r"^(#{1,6})\s+.+", line.strip())
        if not m:
            continue
        lvl = len(m.group(1))
        if prev is not None and lvl > prev + 1:
            skips.append(idx)
        prev = lvl
    if prev is None:
        raise ValueError("No Markdown headings detected.")
    return {"skipped_lines": skips, "valid": len(skips) == 0}


@capability_tool({
    "tool_id": "documents.archives_hashing.csv_duplicate_row_prune",
    "name": "RFC-4180 CSV Exact Duplicate Row Detector & Deduplicator",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "archives_hashing",
    "description": "Detect exact repeated data rows in CSV text while preserving header and first-seen order cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Deterministic CSV Row Deduplication"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["csv_text"],
        "properties": {"csv_text": {"type": "string", "minLength": 3}},
    },
    "output_schema": {
        "type": "object",
        "required": ["deduplicated_csv", "duplicates_removed"],
        "properties": {"deduplicated_csv": {"type": "string"}, "duplicates_removed": {"type": "integer"}},
    },
})
def csv_duplicate_row_prune(csv_text: str) -> dict[str, Any]:
    """Deduplicate identical CSV rows while keeping header intact."""
    if not csv_text.strip():
        raise ValueError("csv_text must not be blank.")
    rows = list(csv.reader(io.StringIO(csv_text.strip())))
    if len(rows) < 2:
        raise ValueError("Expected CSV header plus at least one data row.")
    header, body = rows[0], rows[1:]
    seen: set[tuple[str, ...]] = set()
    kept = [header]
    dups = 0
    for r in body:
        t = tuple(r)
        if t in seen:
            dups += 1
        else:
            seen.add(t)
            kept.append(r)
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(kept)
    return {"deduplicated_csv": buf.getvalue(), "duplicates_removed": dups}


@capability_tool({
    "tool_id": "documents.markdown_html_text.relative_link_target_lint",
    "name": "Read-Only Workspace Relative Markdown Link Existence Checker",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Extract local relative Markdown links [text](rel/path) and verify target existence under base_dir read-only.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Static Documentation Broken Relative Link Audit"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["markdown", "base_dir"],
        "properties": {"markdown": {"type": "string", "minLength": 5}, "base_dir": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["broken_links", "checked_count", "all_valid"],
        "properties": {"broken_links": {"type": "array"}, "checked_count": {"type": "integer"}, "all_valid": {"type": "boolean"}},
    },
})
def relative_link_target_lint(markdown: str, base_dir: str) -> dict[str, Any]:
    """Check Markdown relative file link targets on disk cleanly."""
    if not base_dir.strip():
        raise ValueError("base_dir must not be blank.")
    base = Path(base_dir).resolve()
    if not base.is_dir():
        raise FileNotFoundError(f"Directory not found: {base_dir}")
    links = [
        t.split("#", 1)[0]
        for t in re.findall(r"\[[^\]]+\]\(([^)]+)\)", markdown)
        if not t.startswith(("http://", "https://", "#", "mailto:"))
    ]
    broken = [t for t in links if t and not (base / t).exists()]
    return {"broken_links": broken, "checked_count": len(links), "all_valid": len(broken) == 0}


@capability_tool({
    "tool_id": "documents.archives_hashing.crc32_adler32_file_hash",
    "name": "Dual IEEE CRC32 & RFC 1950 Adler32 Payload Checksum Utility",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "archives_hashing",
    "description": "Compute unsigned 32-bit hex CRC32 (ISO 3309) and Adler32 checksums cleanly for UTF-8 strings.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Python zlib.crc32 & zlib.adler32 Checksums"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["payload"],
        "properties": {"payload": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["crc32_hex", "adler32_hex"],
        "properties": {"crc32_hex": {"type": "string"}, "adler32_hex": {"type": "string"}},
    },
})
def crc32_adler32_file_hash(payload: str) -> dict[str, Any]:
    """Compute exact 32-bit CRC32 and Adler32 digests for UTF-8 text."""
    b = payload.encode("utf-8")
    return {
        "crc32_hex": f"{zlib.crc32(b) & 0xFFFFFFFF:08x}",
        "adler32_hex": f"{zlib.adler32(b) & 0xFFFFFFFF:08x}",
    }


@capability_tool({
    "tool_id": "documents.markdown_html_text.blockquote_callout_extract",
    "name": "Obsidian / GFM Admonition Callout Block Extractor",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Extract > [!NOTE] / [!WARNING] / [!TIP] / [!IMPORTANT] admonition callout blocks into typed records.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["GFM Alerts & Obsidian Callouts Markdown Syntax"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["markdown"],
        "properties": {"markdown": {"type": "string", "minLength": 8}},
    },
    "output_schema": {
        "type": "object",
        "required": ["callouts", "callout_count"],
        "properties": {"callouts": {"type": "array"}, "callout_count": {"type": "integer"}},
    },
})
def blockquote_callout_extract(markdown: str) -> dict[str, Any]:
    """Parse Obsidian/GitHub blockquote alert headers into structured items."""
    found = []
    for idx, line in enumerate(markdown.splitlines(), start=1):
        m = re.match(r"^\s*>\s*\[!([A-Za-z]+)\]\s*(.*)$", line)
        if m:
            found.append({"kind": m.group(1).upper(), "title": m.group(2).strip(), "line": idx})
    if not found:
        raise ValueError("No > [!KIND] callout headers detected.")
    return {"callouts": found, "callout_count": len(found)}
