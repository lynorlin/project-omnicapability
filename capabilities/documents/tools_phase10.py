"""Phase 10 expanded verified capabilities for Documents & Files."""

from __future__ import annotations

import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "documents.markdown_html_text.markdown_frontmatter_extract",
    "name": "Markdown YAML-Like Frontmatter Parser & Body Splitter",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Extract --- fenced frontmatter key/value metadata and remaining document body cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Obsidian / Jekyll Markdown Frontmatter Convention"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["markdown"],
        "properties": {"markdown": {"type": "string", "minLength": 3}},
    },
    "output_schema": {
        "type": "object",
        "required": ["has_frontmatter", "metadata", "body"],
        "properties": {"has_frontmatter": {"type": "boolean"}, "metadata": {"type": "object"}, "body": {"type": "string"}},
    },
})
def markdown_frontmatter_extract(markdown: str) -> dict[str, Any]:
    """Parse leading YAML-like frontmatter block and separate Markdown content body."""
    if not markdown.strip():
        raise ValueError("markdown input must not be blank.")
    normalized = markdown.replace("\r\n", "\n")
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", normalized, flags=re.DOTALL)
    if not m:
        return {"has_frontmatter": False, "metadata": {}, "body": normalized}
    meta: dict[str, Any] = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.strip().startswith("#"):
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"').strip("'")
    return {"has_frontmatter": True, "metadata": meta, "body": m.group(2)}


@capability_tool({
    "tool_id": "documents.archives_hashing.file_line_ending_normalize_preview",
    "name": "Text Line Ending Inspector & CRLF/LF Normalization Preview",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "archives_hashing",
    "description": "Count CRLF/LF/CR occurrences in text, flag mixed line endings, and normalize deterministically.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["POSIX LF / Windows CRLF Normalization"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text"],
        "properties": {"text": {"type": "string", "minLength": 1}, "target": {"type": "string", "enum": ["lf", "crlf"]}},
    },
    "output_schema": {
        "type": "object",
        "required": ["crlf_count", "lf_only_count", "mixed", "normalized"],
        "properties": {
            "crlf_count": {"type": "integer"},
            "lf_only_count": {"type": "integer"},
            "mixed": {"type": "boolean"},
            "normalized": {"type": "string"},
        },
    },
})
def file_line_ending_normalize_preview(text: str, target: str = "lf") -> dict[str, Any]:
    """Detect CRLF/LF counts and produce normalized line endings."""
    if not text:
        raise ValueError("text must not be empty.")
    crlf = text.count("\r\n")
    without_crlf = text.replace("\r\n", "")
    lf_only = without_crlf.count("\n")
    cr_only = without_crlf.count("\r")
    mixed = sum(1 for c in (crlf, lf_only, cr_only) if c > 0) > 1
    lf_text = text.replace("\r\n", "\n").replace("\r", "\n")
    normalized = lf_text if target == "lf" else lf_text.replace("\n", "\r\n")
    return {"crlf_count": crlf, "lf_only_count": lf_only, "cr_only_count": cr_only, "mixed": mixed, "normalized": normalized}


@capability_tool({
    "tool_id": "documents.markdown_html_text.wiki_to_md_link_convert",
    "name": "Obsidian [[WikiLink]] to Standard Markdown Link Converter",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Rewrite [[Page|Alias]] and [[Page#Heading]] wikilinks into standard relative .md Markdown links.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["CommonMark Relative Link Export"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["markdown"],
        "properties": {"markdown": {"type": "string", "minLength": 2}},
    },
    "output_schema": {
        "type": "object",
        "required": ["converted_markdown", "links_converted"],
        "properties": {"converted_markdown": {"type": "string"}, "links_converted": {"type": "integer"}},
    },
})
def wiki_to_md_link_convert(markdown: str) -> dict[str, Any]:
    """Convert Obsidian wikilinks into standard CommonMark links."""
    if not markdown.strip():
        raise ValueError("markdown must not be blank.")
    count = 0

    def _repl(match: re.Match[str]) -> str:
        nonlocal count
        count += 1
        inner = match.group(1)
        target, alias = (inner.split("|", 1) + [None])[:2]
        page, frag = (target.split("#", 1) + [None])[:2]
        slug = page.strip().replace(" ", "%20") + ".md"
        if frag:
            slug += "#" + re.sub(r"[^a-z0-9-]+", "-", frag.strip().lower()).strip("-")
        label = (alias or page).strip()
        return f"[{label}]({slug})"

    out = re.sub(r"(?<!\!)\[\[([^\]]+)\]\]", _repl, markdown)
    return {"converted_markdown": out, "links_converted": count}


@capability_tool({
    "tool_id": "documents.archives_hashing.ini_config_parse_audit",
    "name": "INI Configuration Section Parser & Duplicate Key Auditor",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "archives_hashing",
    "description": "Parse INI config text into section mappings while detecting duplicate keys and orphan top-level settings.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Standard INI Configuration Format"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["ini_text"],
        "properties": {"ini_text": {"type": "string", "minLength": 3}},
    },
    "output_schema": {
        "type": "object",
        "required": ["sections", "duplicate_keys"],
        "properties": {"sections": {"type": "object"}, "duplicate_keys": {"type": "array"}},
    },
})
def ini_config_parse_audit(ini_text: str) -> dict[str, Any]:
    """Parse INI lines and flag duplicate keys within sections."""
    if not ini_text.strip():
        raise ValueError("ini_text must not be blank.")
    sections: dict[str, dict[str, str]] = {}
    dups: list[dict[str, str]] = []
    cur = "DEFAULT"
    for raw in ini_text.splitlines():
        line = raw.strip()
        if not line or line.startswith((";", "#")):
            continue
        if line.startswith("[") and line.endswith("]"):
            cur = line[1:-1].strip() or "DEFAULT"
            sections.setdefault(cur, {})
        elif "=" in line:
            k, v = (x.strip() for x in line.split("=", 1))
            sec = sections.setdefault(cur, {})
            if k in sec:
                dups.append({"section": cur, "key": k})
            sec[k] = v
    return {"sections": sections, "duplicate_keys": dups}


@capability_tool({
    "tool_id": "documents.markdown_html_text.table_of_contents_generate",
    "name": "Markdown ATX Heading Extractor & Anchor TOC Builder",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Scan Markdown ATX headings outside fenced code blocks and generate an indented GitHub-slug TOC.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["GitHub Flavored Markdown Anchor Slugs"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["markdown"],
        "properties": {"markdown": {"type": "string", "minLength": 2}, "max_depth": {"type": "integer", "minimum": 1, "maximum": 6}},
    },
    "output_schema": {
        "type": "object",
        "required": ["toc_markdown", "heading_count"],
        "properties": {"toc_markdown": {"type": "string"}, "heading_count": {"type": "integer"}},
    },
})
def table_of_contents_generate(markdown: str, max_depth: int = 3) -> dict[str, Any]:
    """Generate an indented Markdown Table of Contents skipping fenced code blocks."""
    if not markdown.strip():
        raise ValueError("markdown must not be blank.")
    lines: list[str] = []
    in_fence = False
    seen_slugs: dict[str, int] = {}
    for line in markdown.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = re.match(r"^(#{1,6})\s+(.+?)\s*#*$", line)
        if not m:
            continue
        depth = len(m.group(1))
        if depth > max_depth:
            continue
        title = m.group(2).strip()
        base = re.sub(r"[^a-z0-9\s-]", "", title.lower()).strip().replace(" ", "-")
        idx = seen_slugs.get(base, 0)
        seen_slugs[base] = idx + 1
        slug = base if idx == 0 else f"{base}-{idx}"
        indent = "  " * (depth - 1)
        lines.append(f"{indent}- [{title}](#{slug})")
    return {"toc_markdown": "\n".join(lines), "heading_count": len(lines)}
