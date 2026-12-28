"""Automation and Workflows Phase 2 capabilities (glob matching, JSON transform, SLA check, safe templates, checkpoint diff)."""

from __future__ import annotations

import fnmatch
import re
from html import escape
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "automation.triggers.file_glob_match",
    "name": "File-Watcher Include/Exclude Glob Filter",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "triggers_schedules",
    "description": "Filter relative file paths using include and exclude fnmatch glob patterns for event-driven automation.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Python fnmatch glob filtering"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["paths", "include_globs"],
        "properties": {
            "paths": {"type": "array", "items": {"type": "string"}},
            "include_globs": {"type": "array", "items": {"type": "string"}, "minItems": 1},
            "exclude_globs": {"type": "array", "items": {"type": "string"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["matched_paths", "matched_count"],
        "properties": {"matched_paths": {"type": "array"}, "matched_count": {"type": "integer"}},
    },
})
def file_glob_match(
    paths: list[str], include_globs: list[str], exclude_globs: list[str] | None = None
) -> dict[str, Any]:
    excludes = exclude_globs or []
    matched = [
        p
        for p in paths
        if any(fnmatch.fnmatch(p, inc) for inc in include_globs)
        and not any(fnmatch.fnmatch(p, exc) for exc in excludes)
    ]
    return {"matched_paths": matched, "matched_count": len(matched)}


@capability_tool({
    "tool_id": "automation.data.json_transform_map",
    "name": "Declarative Batch Record Mapper",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "reporting_notifications",
    "description": "Transform a list of JSON records using declarative output->input field mappings with fallback defaults.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["ETL schema projection mapping"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["records", "mapping"],
        "properties": {
            "records": {"type": "array", "minItems": 1, "items": {"type": "object"}},
            "mapping": {"type": "object", "minProperties": 1, "additionalProperties": {"type": "string"}},
            "defaults": {"type": "object"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["transformed", "count"],
        "properties": {"transformed": {"type": "array"}, "count": {"type": "integer"}},
    },
})
def json_transform_map(
    records: list[dict[str, Any]], mapping: dict[str, str], defaults: dict[str, Any] | None = None
) -> dict[str, Any]:
    defs = defaults or {}
    out = []
    for rec in records:
        row = {}
        for dst_k, src_k in mapping.items():
            row[dst_k] = rec[src_k] if src_k in rec else defs.get(dst_k)
        out.append(row)
    return {"transformed": out, "count": len(out)}


@capability_tool({
    "tool_id": "automation.workflow.sla_deadline_check",
    "name": "Workflow Step SLA & Breach Analyzer",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "workflow_orchestration",
    "description": "Compare observed step latencies against SLA thresholds and flag breached steps and remaining margin.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Workflow SLA compliance checking"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["steps"],
        "properties": {
            "steps": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "required": ["id", "observed_ms", "sla_ms"],
                    "properties": {
                        "id": {"type": "string"},
                        "observed_ms": {"type": "number", "minimum": 0},
                        "sla_ms": {"type": "number", "exclusiveMinimum": 0},
                    },
                },
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["all_within_sla", "breaches"],
        "properties": {"all_within_sla": {"type": "boolean"}, "breaches": {"type": "array"}},
    },
})
def sla_deadline_check(steps: list[dict[str, Any]]) -> dict[str, Any]:
    breaches = [
        {
            "id": s["id"],
            "observed_ms": s["observed_ms"],
            "sla_ms": s["sla_ms"],
            "excess_ms": round(s["observed_ms"] - s["sla_ms"], 3),
        }
        for s in steps
        if s["observed_ms"] > s["sla_ms"]
    ]
    return {"all_within_sla": len(breaches) == 0, "breaches": breaches}


@capability_tool({
    "tool_id": "automation.notifications.template_render",
    "name": "Strict Escaped Notification Template Renderer",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "reporting_notifications",
    "description": "Render {{variable}} placeholders in a notification template with strict missing-key checking and optional HTML escaping.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Logicless safe template substitution"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["template", "variables"],
        "properties": {
            "template": {"type": "string"},
            "variables": {"type": "object"},
            "html_escape": {"type": "boolean"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["rendered"],
        "properties": {"rendered": {"type": "string"}},
    },
})
def template_render(template: str, variables: dict[str, Any], html_escape: bool = False) -> dict[str, Any]:
    placeholders = re.findall(r"\{\{\s*([a-zA-Z0-9_]+)\s*\}\}", template)
    missing = [p for p in placeholders if p not in variables]
    if missing:
        raise ValueError(f"Missing template variable(s): {', '.join(sorted(set(missing)))}")

    def sub(m: re.Match[str]) -> str:
        val = str(variables[m.group(1)])
        return escape(val) if html_escape else val

    return {"rendered": re.sub(r"\{\{\s*([a-zA-Z0-9_]+)\s*\}\}", sub, template)}


@capability_tool({
    "tool_id": "automation.state.diff_checkpoints",
    "name": "Workflow Checkpoint Delta Analyzer",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "workflow_orchestration",
    "description": "Compare two workflow step-status checkpoint maps to identify newly completed, failed, or pending steps.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Durable state checkpoint diffing"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["before_statuses", "after_statuses"],
        "properties": {
            "before_statuses": {"type": "object"},
            "after_statuses": {"type": "object"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["changed_steps", "pending_or_failed"],
        "properties": {"changed_steps": {"type": "array"}, "pending_or_failed": {"type": "array"}},
    },
})
def diff_checkpoints(before_statuses: dict[str, str], after_statuses: dict[str, str]) -> dict[str, Any]:
    keys = sorted(set(before_statuses) | set(after_statuses))
    changed = [
        {"step": k, "before": before_statuses.get(k), "after": after_statuses.get(k)}
        for k in keys
        if before_statuses.get(k) != after_statuses.get(k)
    ]
    incomplete = [k for k in keys if after_statuses.get(k) not in ("completed", "skipped")]
    return {"changed_steps": changed, "pending_or_failed": incomplete}
