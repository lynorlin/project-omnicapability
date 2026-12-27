"""Documents and Files department capabilities."""

from __future__ import annotations

import hashlib
import re
import zipfile
from collections import defaultdict
from html import escape
from pathlib import Path
from typing import Any

import yaml

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "documents.markdown.extract_toc",
    "name": "Markdown Table of Contents Extractor",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Extract headings (H1-H6) outside fenced code blocks and generate GitHub-style anchor slugs.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["CommonMark heading parsing"],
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
        "required": ["headings", "toc_markdown"],
        "properties": {"headings": {"type": "array"}, "toc_markdown": {"type": "string"}},
    },
})
def extract_toc(markdown: str) -> dict[str, Any]:
    headings: list[dict[str, Any]] = []
    in_fence = False
    for ln in markdown.splitlines():
        if ln.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = re.match(r"^(#{1,6})\s+(.+?)\s*#*$", ln)
        if m:
            lvl = len(m.group(1))
            title = m.group(2).strip()
            slug = re.sub(r"[^a-z0-9\s-]", "", title.lower()).strip().replace(" ", "-")
            headings.append({"level": lvl, "title": title, "slug": slug})
    toc = "\n".join(f"{'  ' * (h['level'] - 1)}- [{h['title']}](#{h['slug']})" for h in headings)
    return {"headings": headings, "toc_markdown": toc}


@capability_tool({
    "tool_id": "documents.markdown.frontmatter_parse",
    "name": "Markdown YAML Frontmatter Parser",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Parse YAML frontmatter metadata, extract body text, and compute word count and reading time.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Obsidian / Jekyll YAML Frontmatter"],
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
        "required": ["frontmatter", "body", "word_count", "reading_minutes"],
        "properties": {
            "frontmatter": {"type": "object"},
            "body": {"type": "string"},
            "word_count": {"type": "integer"},
            "reading_minutes": {"type": "number"},
        },
    },
})
def frontmatter_parse(markdown: str) -> dict[str, Any]:
    fm: dict[str, Any] = {}
    body = markdown
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n?(.*)$", markdown, re.DOTALL)
    if m:
        parsed = yaml.safe_load(m.group(1))
        if isinstance(parsed, dict):
            fm = parsed
        body = m.group(2)
    wc = len(re.findall(r"\b\w+\b", body))
    return {"frontmatter": fm, "body": body, "word_count": wc, "reading_minutes": round(wc / 200.0, 2)}


@capability_tool({
    "tool_id": "documents.markdown.to_clean_html",
    "name": "Markdown to Semantic HTML Converter",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Convert Markdown headings, paragraphs, unordered lists, and inline code into escaped semantic HTML.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["CommonMark semantic HTML rendering"],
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
        "required": ["html"],
        "properties": {"html": {"type": "string"}},
    },
})
def to_clean_html(markdown: str) -> dict[str, Any]:
    out: list[str] = []
    in_list = False
    for raw in markdown.splitlines():
        ln = raw.strip()
        if not ln:
            if in_list:
                out.append("</ul>")
                in_list = False
            continue
        hm = re.match(r"^(#{1,6})\s+(.+)$", ln)
        if hm:
            if in_list:
                out.append("</ul>")
                in_list = False
            lvl = len(hm.group(1))
            out.append(f"<h{lvl}>{escape(hm.group(2))}</h{lvl}>")
            continue
        if ln.startswith(("- ", "* ")):
            if not in_list:
                out.append("<ul>")
                in_list = True
            item = re.sub(r"`([^`]+)`", lambda m: f"<code>{escape(m.group(1))}</code>", escape(ln[2:]))
            out.append(f"  <li>{item}</li>")
            continue
        if in_list:
            out.append("</ul>")
            in_list = False
        para = re.sub(r"`([^`]+)`", lambda m: f"<code>{escape(m.group(1))}</code>", escape(ln))
        out.append(f"<p>{para}</p>")
    if in_list:
        out.append("</ul>")
    return {"html": "\n".join(out)}


@capability_tool({
    "tool_id": "documents.files.multi_hash",
    "name": "Cryptographic Multi-Hash Calculator",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "archives_hashing",
    "description": "Compute SHA-256, SHA-512, and BLAKE2b cryptographic digests for a UTF-8 string or local file.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Python hashlib"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "properties": {"text": {"type": "string"}, "file_path": {"type": "string"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["byte_length", "sha256", "sha512", "blake2b"],
        "properties": {
            "byte_length": {"type": "integer"},
            "sha256": {"type": "string"},
            "sha512": {"type": "string"},
            "blake2b": {"type": "string"},
        },
    },
})
def multi_hash(text: str | None = None, file_path: str | None = None) -> dict[str, Any]:
    if file_path:
        data = Path(file_path).read_bytes()
    elif text is not None:
        data = text.encode("utf-8")
    else:
        raise ValueError("Provide either 'text' or 'file_path'.")
    return {
        "byte_length": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "sha512": hashlib.sha512(data).hexdigest(),
        "blake2b": hashlib.blake2b(data).hexdigest(),
    }


@capability_tool({
    "tool_id": "documents.files.find_duplicates",
    "name": "Exact Content Duplicate File Finder",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "archives_hashing",
    "description": "Scan a directory and group byte-identical duplicate files using file-size pre-bucketing and SHA-256 verification.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Two-phase size+SHA256 deduplication"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["directory"],
        "properties": {"directory": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["duplicate_groups", "reclaimable_bytes"],
        "properties": {"duplicate_groups": {"type": "array"}, "reclaimable_bytes": {"type": "integer"}},
    },
})
def find_duplicates(directory: str) -> dict[str, Any]:
    if not directory.strip():
        raise ValueError("directory must not be blank.")
    root = Path(directory).resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"Directory not found: {directory}")
    by_size: dict[int, list[Path]] = defaultdict(list)
    for p in root.rglob("*"):
        if p.is_file():
            by_size[p.stat().st_size].append(p)
    groups = []
    reclaimable = 0
    for sz, paths in by_size.items():
        if len(paths) < 2:
            continue
        by_hash: dict[str, list[str]] = defaultdict(list)
        for p in paths:
            h = hashlib.sha256(p.read_bytes()).hexdigest()
            by_hash[h].append(p.relative_to(root).as_posix())
        for h, rels in by_hash.items():
            if len(rels) > 1:
                groups.append({"sha256": h, "size_bytes": sz, "files": sorted(rels)})
                reclaimable += sz * (len(rels) - 1)
    return {"duplicate_groups": groups, "reclaimable_bytes": reclaimable}


@capability_tool({
    "tool_id": "documents.files.zip_pack_inspect",
    "name": "ZIP Archive Creator & Inspector",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "archives_hashing",
    "description": "Create a ZIP archive from local source files or inspect the entry manifest and compression ratio of an existing ZIP.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Python zipfile"],
    "permissions": ["filesystem:read", "filesystem:write"],
    "cost_classification": "local_free",
    "security_classification": "workspace_write",
    "input_schema": {
        "type": "object",
        "required": ["archive_path", "mode"],
        "properties": {
            "archive_path": {"type": "string", "minLength": 1},
            "mode": {"type": "string", "enum": ["pack", "inspect"]},
            "source_paths": {"type": "array", "items": {"type": "string"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["archive_path", "entries", "total_uncompressed_bytes"],
        "properties": {
            "archive_path": {"type": "string"},
            "entries": {"type": "array"},
            "total_uncompressed_bytes": {"type": "integer"},
        },
    },
})
def zip_pack_inspect(archive_path: str, mode: str, source_paths: list[str] | None = None) -> dict[str, Any]:
    arch = Path(archive_path)
    if mode == "pack":
        if not source_paths:
            raise ValueError("source_paths required when mode='pack'.")
        arch.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(arch, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for sp in source_paths:
                p = Path(sp)
                zf.write(p, arcname=p.name)
    entries = []
    total_raw = 0
    with zipfile.ZipFile(arch, "r") as zf:
        for info in zf.infolist():
            entries.append({
                "filename": info.filename,
                "size": info.file_size,
                "compressed_size": info.compress_size,
            })
            total_raw += info.file_size
    return {"archive_path": str(arch), "entries": entries, "total_uncompressed_bytes": total_raw}


@capability_tool({
    "tool_id": "documents.files.batch_rename_plan",
    "name": "Collision-Safe Batch File Rename Planner",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "archives_hashing",
    "description": "Compute a deterministic regex-based batch rename plan for filenames and check for target collisions before touching disk.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Dry-run batch rename validation"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["filenames", "pattern", "replacement"],
        "properties": {
            "filenames": {"type": "array", "items": {"type": "string"}, "minItems": 1},
            "pattern": {"type": "string"},
            "replacement": {"type": "string"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["plan", "collisions", "safe_to_apply"],
        "properties": {"plan": {"type": "array"}, "collisions": {"type": "array"}, "safe_to_apply": {"type": "boolean"}},
    },
})
def batch_rename_plan(filenames: list[str], pattern: str, replacement: str) -> dict[str, Any]:
    rx = re.compile(pattern)
    plan = []
    seen_targets: set[str] = set()
    collisions: list[str] = []
    for name in filenames:
        new_name = rx.sub(replacement, name)
        if new_name in seen_targets and new_name not in collisions:
            collisions.append(new_name)
        seen_targets.add(new_name)
        plan.append({"before": name, "after": new_name, "changed": name != new_name})
    return {"plan": plan, "collisions": collisions, "safe_to_apply": len(collisions) == 0}
