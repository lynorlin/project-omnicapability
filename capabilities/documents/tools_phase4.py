"""Phase 4 expanded verified capabilities for Documents & Files."""

from __future__ import annotations

import json
from typing import Any

import yaml

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "documents.markdown.frontmatter_inject",
    "name": "Markdown YAML Frontmatter Property Merger",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Merge or prepend canonical YAML frontmatter properties onto a Markdown note cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Obsidian / Jekyll YAML Frontmatter Properties"],
    "dependencies": ["PyYAML"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["markdown", "properties"],
        "properties": {"markdown": {"type": "string", "minLength": 1}, "properties": {"type": "object"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["updated_markdown", "property_keys"],
        "properties": {"updated_markdown": {"type": "string"}, "property_keys": {"type": "array", "items": {"type": "string"}}},
    },
})
def frontmatter_inject(markdown: str, properties: dict[str, Any]) -> dict[str, Any]:
    """Merge YAML metadata properties cleanly into Markdown note frontmatter."""
    existing: dict[str, Any] = {}
    body = markdown
    if markdown.startswith("---\n") and "\n---\n" in markdown[4:]:
        raw_yaml, rest = markdown[4:].split("\n---\n", 1)
        loaded = yaml.safe_load(raw_yaml) or {}
        if isinstance(loaded, dict):
            existing.update(loaded)
        body = rest.lstrip("\n")
    existing.update(properties)
    dumped = yaml.safe_dump(existing, sort_keys=False).strip()
    return {
        "updated_markdown": f"---\n{dumped}\n---\n\n{body}",
        "property_keys": list(existing.keys()),
    }


@capability_tool({
    "tool_id": "documents.data.yaml_json_convert",
    "name": "Lossless YAML <-> Formatted JSON Configuration Converter",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Parse YAML and emit canonical formatted JSON, or parse JSON and emit clean YAML cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["YAML 1.2 & RFC 8259 JSON Interop"],
    "dependencies": ["PyYAML"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["content", "target_format"],
        "properties": {"content": {"type": "string", "minLength": 2}, "target_format": {"type": "string", "enum": ["json", "yaml"]}},
    },
    "output_schema": {
        "type": "object",
        "required": ["converted", "target_format"],
        "properties": {"converted": {"type": "string"}, "target_format": {"type": "string"}},
    },
})
def yaml_json_convert(content: str, target_format: str) -> dict[str, Any]:
    """Convert structured data cleanly between YAML and JSON."""
    data = yaml.safe_load(content)
    if data is None:
        raise ValueError("Input serialized to null/empty.")
    if target_format == "json":
        return {"converted": json.dumps(data, indent=2, ensure_ascii=False), "target_format": "json"}
    return {"converted": yaml.safe_dump(data, sort_keys=False), "target_format": "yaml"}


@capability_tool({
    "tool_id": "documents.text.diff_patch_stats",
    "name": "Unified Diff Patch Insertion/Deletion Counter",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Parse unified diff patch text to report touched file paths, added lines, deleted lines, and hunk counts.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["POSIX Unified Diff Format"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["diff_text"],
        "properties": {"diff_text": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["added_lines", "deleted_lines", "hunk_count", "files"],
        "properties": {
            "added_lines": {"type": "integer"},
            "deleted_lines": {"type": "integer"},
            "hunk_count": {"type": "integer"},
            "files": {"type": "array", "items": {"type": "string"}},
        },
    },
})
def diff_patch_stats(diff_text: str) -> dict[str, Any]:
    """Extract patch size metrics from unified diff text."""
    added = deleted = hunks = 0
    files: list[str] = []
    for line in diff_text.splitlines():
        if line.startswith("+++ "):
            files.append(line[4:].strip())
        elif line.startswith("--- "):
            continue
        elif line.startswith("@@ "):
            hunks += 1
        elif line.startswith("+"):
            added += 1
        elif line.startswith("-"):
            deleted += 1
    return {"added_lines": added, "deleted_lines": deleted, "hunk_count": hunks, "files": files}
