"""Phase 3 expanded verified capabilities for Documents & Files."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import zipfile
from html import escape
from pathlib import Path
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "documents.pdf.print_html_build",
    "name": "Print-Ready @page CSS HTML Document Generator",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Render structured sections into print-ready semantic HTML with A4/Letter @page margins and clean typography.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["CSS Paged Media Level 3 (@page Print Rules)"],
    "permissions": ["filesystem:write"],
    "cost_classification": "local_free",
    "security_classification": "workspace_write",
    "input_schema": {
        "type": "object",
        "required": ["output_path", "title", "sections"],
        "properties": {
            "output_path": {"type": "string", "minLength": 1},
            "title": {"type": "string", "minLength": 1},
            "sections": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["heading", "body"]}},
            "page_size": {"type": "string", "enum": ["A4", "Letter"]},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["output_path", "section_count", "bytes_written"],
        "properties": {"output_path": {"type": "string"}, "section_count": {"type": "integer"}, "bytes_written": {"type": "integer"}},
    },
})
def print_html_build(output_path: str, title: str, sections: list[dict[str, Any]], page_size: str = "A4") -> dict[str, Any]:
    """Generate a print-ready semantic HTML publication ready for browser PDF export."""
    blocks = []
    for sec in sections:
        blocks.append(
            f"<section><h2>{escape(str(sec['heading']))}</h2><p>{escape(str(sec['body']))}</p></section>"
        )
    html_doc = (
        "<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>"
        f"<title>{escape(title)}</title>"
        f"<style>@page{{size:{page_size};margin:18mm;}}body{{font-family:Georgia,serif;color:#1b1a17;line-height:1.55;max-width:740px;margin:2rem auto;}}h1{{border-bottom:1px solid #d8d5cc;padding-bottom:.4rem;}}h2{{margin-top:1.4rem;font-size:1.15rem;}}</style>"
        f"</head><body><h1>{escape(title)}</h1>{''.join(blocks)}</body></html>"
    )
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html_doc, encoding="utf-8")
    return {"output_path": str(out), "section_count": len(sections), "bytes_written": out.stat().st_size}


@capability_tool({
    "tool_id": "documents.spreadsheets.xlsx_inspect",
    "name": "OOXML Excel (.xlsx) Reader & Sheet Profiler",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Inspect real .xlsx workbook sheet names, shared strings, row counts, and first-sheet cell preview via OOXML XML parsing.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["ECMA-376 SpreadsheetML OOXML Standard"],
    "dependencies": ["lxml"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["xlsx_path"],
        "properties": {"xlsx_path": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["sheet_names", "first_sheet_rows", "preview_rows"],
        "properties": {"sheet_names": {"type": "array", "items": {"type": "string"}}, "first_sheet_rows": {"type": "integer"}, "preview_rows": {"type": "array"}},
    },
})
def xlsx_inspect(xlsx_path: str) -> dict[str, Any]:
    """Read sheet names and row previews from an .xlsx archive cleanly."""
    from lxml import etree

    p = Path(xlsx_path)
    if not p.exists():
        raise FileNotFoundError(f"Workbook not found: {xlsx_path}")
    with zipfile.ZipFile(p, "r") as zf:
        wb_xml = etree.fromstring(zf.read("xl/workbook.xml"))
        sheet_names = [el.attrib.get("name", "") for el in wb_xml.xpath(".//*[local-name()='sheet']")]
        shared: list[str] = []
        if "xl/sharedStrings.xml" in zf.namelist():
            ss_xml = etree.fromstring(zf.read("xl/sharedStrings.xml"))
            shared = ["".join(si.itertext()) for si in ss_xml.xpath(".//*[local-name()='si']")]
        sheet1_xml = etree.fromstring(zf.read("xl/worksheets/sheet1.xml"))
        rows_out: list[list[str]] = []
        xml_rows = sheet1_xml.xpath(".//*[local-name()='row']")
        for r in xml_rows[:5]:
            row_vals: list[str] = []
            for c in r.xpath("./*[local-name()='c']"):
                ctype = c.attrib.get("t", "")
                val_el = c.xpath("./*[local-name()='v']")
                inline_el = c.xpath("./*[local-name()='is']")
                if ctype == "s" and val_el:
                    idx = int(val_el[0].text or 0)
                    row_vals.append(shared[idx] if idx < len(shared) else "")
                elif inline_el:
                    row_vals.append("".join(inline_el[0].itertext()))
                elif val_el:
                    row_vals.append(val_el[0].text or "")
            rows_out.append(row_vals)
    return {"sheet_names": sheet_names, "first_sheet_rows": len(xml_rows), "preview_rows": rows_out}


@capability_tool({
    "tool_id": "documents.markdown.cross_ref_validate",
    "name": "Markdown Heading Anchor Cross-Reference Auditor",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Extract Markdown headings as GitHub-style #slug anchors and validate internal (#anchor) links.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["GitHub Flavored Markdown Heading Slug Rules"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["markdown"],
        "properties": {"markdown": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["anchors", "broken_anchors", "all_valid"],
        "properties": {"anchors": {"type": "array"}, "broken_anchors": {"type": "array"}, "all_valid": {"type": "boolean"}},
    },
})
def cross_ref_validate(markdown: str) -> dict[str, Any]:
    """Validate internal #heading-slug links in Markdown documents."""
    headings = re.findall(r"^\s*#{1,6}\s+(.+?)\s*$", markdown, re.MULTILINE)
    anchors = []
    for h in headings:
        slug = re.sub(r"[^\w\s-]", "", h.lower()).strip().replace(" ", "-")
        anchors.append(slug)
    anchor_set = set(anchors)
    links = re.findall(r"\[[^\]]+\]\(#([a-zA-Z0-9\-_]+)\)", markdown)
    broken = [l for l in links if l.lower() not in anchor_set]
    return {"anchors": anchors, "broken_anchors": broken, "all_valid": len(broken) == 0}


@capability_tool({
    "tool_id": "documents.data.jsonl_to_csv_convert",
    "name": "JSONL Records to Strict RFC-4180 CSV Converter",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Convert newline-delimited JSON objects into deterministic column-ordered RFC 4180 CSV text.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RFC 4180 Common Format for CSV"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["jsonl_text"],
        "properties": {"jsonl_text": {"type": "string", "minLength": 2}},
    },
    "output_schema": {
        "type": "object",
        "required": ["csv_text", "row_count", "columns"],
        "properties": {"csv_text": {"type": "string"}, "row_count": {"type": "integer"}, "columns": {"type": "array"}},
    },
})
def jsonl_to_csv_convert(jsonl_text: str) -> dict[str, Any]:
    """Serialize JSONL objects to deterministic CSV."""
    rows = [json.loads(line) for line in jsonl_text.splitlines() if line.strip()]
    if not rows:
        raise ValueError("JSONL input must contain at least one JSON object.")
    cols = list(dict.fromkeys(k for r in rows for k in r.keys()))
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=cols, lineterminator="\n")
    writer.writeheader()
    for r in rows:
        writer.writerow({k: r.get(k, "") for k in cols})
    return {"csv_text": buf.getvalue(), "row_count": len(rows), "columns": cols}


@capability_tool({
    "tool_id": "documents.files.checksum_manifest_verify",
    "name": "Directory SHA-256 Checksum Manifest Verifier",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "file_hashing_dedup",
    "description": "Verify expected relative-path SHA-256 digests against actual files inside a directory.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SHA-256 Release Artifact Integrity Checksums"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["root_path", "manifest"],
        "properties": {"root_path": {"type": "string", "minLength": 1}, "manifest": {"type": "object"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["verified_count", "mismatched", "missing", "all_ok"],
        "properties": {
            "verified_count": {"type": "integer"},
            "mismatched": {"type": "array", "items": {"type": "string"}},
            "missing": {"type": "array", "items": {"type": "string"}},
            "all_ok": {"type": "boolean"},
        },
    },
})
def checksum_manifest_verify(root_path: str, manifest: dict[str, str]) -> dict[str, Any]:
    """Verify release manifest file digests on disk."""
    root = Path(root_path)
    if not root.is_dir():
        raise FileNotFoundError(f"Directory not found: {root_path}")
    if not manifest:
        raise ValueError("manifest must contain at least one relative path digest.")
    verified = 0
    mismatched: list[str] = []
    missing: list[str] = []
    for rel, expected in manifest.items():
        fp = root / rel
        if not fp.is_file():
            missing.append(rel)
            continue
        actual = hashlib.sha256(fp.read_bytes()).hexdigest()
        if actual.lower() == str(expected).lower():
            verified += 1
        else:
            mismatched.append(rel)
    return {
        "verified_count": verified,
        "mismatched": mismatched,
        "missing": missing,
        "all_ok": not mismatched and not missing and verified > 0,
    }
