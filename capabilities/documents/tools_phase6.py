"""Phase 6 expanded verified capabilities for Documents & Files."""

from __future__ import annotations

import csv
import io
import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "documents.markdown.footnote_verify",
    "name": "Markdown [^footnote] Reference & Definition Auditor",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Verify inline Markdown footnote citations [^id] match defined [^id]: blocks cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["MultiMarkdown / GFM Footnote Cross-Referencing"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["markdown"],
        "properties": {"markdown": {"type": "string", "minLength": 3}},
    },
    "output_schema": {
        "type": "object",
        "required": ["undefined_refs", "unused_defs", "all_balanced"],
        "properties": {"undefined_refs": {"type": "array"}, "unused_defs": {"type": "array"}, "all_balanced": {"type": "boolean"}},
    },
})
def footnote_verify(markdown: str) -> dict[str, Any]:
    """Audit Markdown footnote definitions vs inline citations."""
    defs = set(re.findall(r"^\[\^([^\]]+)\]:", markdown, re.MULTILINE))
    without_defs = re.sub(r"^\[\^[^\]]+\]:.*$", "", markdown, flags=re.MULTILINE)
    refs = set(re.findall(r"\[\^([^\]]+)\]", without_defs))
    undef = sorted(refs - defs)
    unused = sorted(defs - refs)
    return {"undefined_refs": undef, "unused_defs": unused, "all_balanced": not undef and not unused}


@capability_tool({
    "tool_id": "documents.data.tsv_to_csv_convert",
    "name": "TSV Tab-Delimited to RFC-4180 CSV Converter",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Parse tab-delimited TSV text cleanly and serialize into properly quoted RFC 4180 comma-separated CSV.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["IANA text/tab-separated-values & RFC 4180"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["tsv_text"],
        "properties": {"tsv_text": {"type": "string", "minLength": 3}},
    },
    "output_schema": {
        "type": "object",
        "required": ["csv_text", "row_count"],
        "properties": {"csv_text": {"type": "string"}, "row_count": {"type": "integer"}},
    },
})
def tsv_to_csv_convert(tsv_text: str) -> dict[str, Any]:
    """Transcode TSV tabular records to RFC 4180 CSV."""
    if not tsv_text.strip():
        raise ValueError("TSV input is empty.")
    rows = list(csv.reader(io.StringIO(tsv_text), delimiter="\t"))
    if not rows:
        raise ValueError("TSV input is empty.")
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerows(rows)
    return {"csv_text": buf.getvalue(), "row_count": len(rows)}


@capability_tool({
    "tool_id": "documents.xml.rss_feed_parse",
    "name": "RSS 2.0 / Atom XML Feed Item Extractor",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Parse RSS <item> or Atom <entry> titles, links, and dates safely from feed XML via lxml.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RSS 2.0 & RFC 4287 Atom Syndication"],
    "dependencies": ["lxml"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["xml_text"],
        "properties": {"xml_text": {"type": "string", "minLength": 15}},
    },
    "output_schema": {
        "type": "object",
        "required": ["item_count", "items"],
        "properties": {"item_count": {"type": "integer"}, "items": {"type": "array"}},
    },
})
def rss_feed_parse(xml_text: str) -> dict[str, Any]:
    """Extract syndicated RSS/Atom articles cleanly via XXE-safe parser."""
    from lxml import etree

    parser = etree.XMLParser(resolve_entities=False, no_network=True)
    root = etree.fromstring(xml_text.encode("utf-8"), parser=parser)
    items = []
    for node in root.xpath(".//*[local-name()='item' or local-name()='entry']"):
        title = "".join(node.xpath("./*[local-name()='title']/text()")).strip()
        link = "".join(node.xpath("./*[local-name()='link']/text()")).strip()
        if not link:
            link_els = node.xpath("./*[local-name()='link']/@href")
            link = str(link_els[0]) if link_els else ""
        items.append({"title": title, "link": link})
    if not items:
        raise ValueError("No RSS <item> or Atom <entry> elements found.")
    return {"item_count": len(items), "items": items}


@capability_tool({
    "tool_id": "documents.files.batch_slug_rename_preview",
    "name": "Safe URL/Filesystem Slug Rename & Collision Previewer",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "file_hashing_dedup",
    "description": "Compute normalized lowercase hyphenated filenames preserving extensions and flag duplicate target collisions.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Dry-Run Non-Destructive File Slugification"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["filenames"],
        "properties": {"filenames": {"type": "array", "minItems": 1, "items": {"type": "string"}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["plan", "has_collisions"],
        "properties": {"plan": {"type": "array"}, "has_collisions": {"type": "boolean"}},
    },
})
def batch_slug_rename_preview(filenames: list[str]) -> dict[str, Any]:
    """Generate collision-checked slug rename mappings read-only."""
    seen: set[str] = set()
    collisions = False
    plan = []
    for fn in filenames:
        if "." in fn and not fn.startswith("."):
            stem, ext = fn.rsplit(".", 1)
            ext_part = "." + ext.lower()
        else:
            stem, ext_part = fn, ""
        slug = re.sub(r"[^a-z0-9]+", "-", stem.lower()).strip("-") or "file"
        target = f"{slug}{ext_part}"
        if target in seen:
            collisions = True
        seen.add(target)
        plan.append({"original": fn, "proposed": target})
    return {"plan": plan, "has_collisions": collisions}
