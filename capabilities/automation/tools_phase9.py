"""Phase 9 expanded verified capabilities for Automation & Workflows."""

from __future__ import annotations

import fnmatch
import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "automation.triggers_schedules.cron_expression_field_parse",
    "name": "5-Field Vixie Cron Expression Field Range Expander",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "triggers_schedules",
    "description": "Parse standard 5-field cron schedules ('*/15 9-17 * * 1-5') into sorted expanded integer value lists.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["POSIX / Vixie Cron 5-Field Schedule Grammar"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["cron_expr"],
        "properties": {"cron_expr": {"type": "string", "minLength": 9}},
    },
    "output_schema": {
        "type": "object",
        "required": ["minutes", "hours", "weekdays"],
        "properties": {"minutes": {"type": "array"}, "hours": {"type": "array"}, "weekdays": {"type": "array"}},
    },
})
def cron_expression_field_parse(cron_expr: str) -> dict[str, Any]:
    """Expand cron minute, hour, and weekday tokens cleanly."""
    parts = cron_expr.strip().split()
    if len(parts) != 5:
        raise ValueError("Expected exact 5-field cron expression.")

    def _expand(expr: str, lo: int, hi: int) -> list[int]:
        out: set[int] = set()
        for seg in expr.split(","):
            step = 1
            if "/" in seg:
                seg, st = seg.split("/", 1)
                step = int(st)
                if step <= 0:
                    raise ValueError("Cron step must be positive.")
            if seg == "*":
                a, b = lo, hi
            elif "-" in seg:
                a_s, b_s = seg.split("-", 1)
                a, b = int(a_s), int(b_s)
            else:
                a = b = int(seg)
            if a < lo or b > hi or a > b:
                raise ValueError(f"Cron field '{seg}' out of range [{lo}, {hi}].")
            out.update(range(a, b + 1, step))
        return sorted(out)

    return {
        "minutes": _expand(parts[0], 0, 59),
        "hours": _expand(parts[1], 0, 23),
        "weekdays": _expand(parts[4], 0, 6),
    }


@capability_tool({
    "tool_id": "automation.workflow_orchestration.checkpoint_resume_slice",
    "name": "Durable Workflow Crash-Recovery Remaining-Steps Slicer",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "workflow_orchestration",
    "description": "Compute exact remaining uncompleted step IDs to resume after a durable checkpointed execution.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Durable Checkpointed DAG Resume Semantics"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["ordered_steps", "completed_steps"],
        "properties": {"ordered_steps": {"type": "array", "minItems": 1}, "completed_steps": {"type": "array"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["remaining_steps", "resume_complete"],
        "properties": {"remaining_steps": {"type": "array"}, "resume_complete": {"type": "boolean"}},
    },
})
def checkpoint_resume_slice(ordered_steps: list[str], completed_steps: list[str]) -> dict[str, Any]:
    """Slice exact pending steps preserving ordered topology for resume."""
    done = set(completed_steps)
    rem = [s for s in ordered_steps if s not in done]
    return {"remaining_steps": rem, "resume_complete": len(rem) == 0}


@capability_tool({
    "tool_id": "automation.workflow_orchestration.webhook_event_route_match",
    "name": "Wildcard Event Topic Subscription Router",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "workflow_orchestration",
    "description": "Match an event topic string (e.g. 'billing.invoice.paid') against globbed subscriber topic rules.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["PubSub Dotted Topic Wildcard Matching"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["event_topic", "subscriptions"],
        "properties": {
            "event_topic": {"type": "string", "minLength": 2},
            "subscriptions": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["target", "pattern"]}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["matched_targets", "match_count"],
        "properties": {"matched_targets": {"type": "array"}, "match_count": {"type": "integer"}},
    },
})
def webhook_event_route_match(event_topic: str, subscriptions: list[dict[str, str]]) -> dict[str, Any]:
    """Route incoming event topic cleanly to matching subscribers."""
    hits = [s["target"] for s in subscriptions if fnmatch.fnmatch(event_topic.strip(), s["pattern"].strip())]
    return {"matched_targets": hits, "match_count": len(hits)}


@capability_tool({
    "tool_id": "automation.reporting_notifications.digest_rollup_window",
    "name": "Fixed-Width Time-Window Automation Event Digest Builder",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "reporting_notifications",
    "description": "Aggregate event epoch records into fixed-width time buckets returning event counts per window index.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Tumbling Window Event Aggregation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["event_epochs", "bucket_seconds"],
        "properties": {"event_epochs": {"type": "array", "minItems": 1, "items": {"type": "number", "minimum": 0}}, "bucket_seconds": {"type": "number", "minimum": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["buckets", "window_count"],
        "properties": {"buckets": {"type": "object"}, "window_count": {"type": "integer"}},
    },
})
def digest_rollup_window(event_epochs: list[float], bucket_seconds: float) -> dict[str, Any]:
    """Bucket automation events into non-overlapping fixed tumbling windows."""
    buckets: dict[str, int] = {}
    for ep in event_epochs:
        b = str(int(ep // bucket_seconds) * int(bucket_seconds))
        buckets[b] = buckets.get(b, 0) + 1
    ordered = dict(sorted(buckets.items(), key=lambda kv: int(kv[0])))
    return {"buckets": ordered, "window_count": len(ordered)}


@capability_tool({
    "tool_id": "automation.triggers_schedules.quiet_hours_defer_calc",
    "name": "Notification Quiet-Hours Deferral Delay Calculator",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "triggers_schedules",
    "description": "Compute deferral hours (0 if active, else wait hours until wake_hour) under wrapping quiet windows (e.g. 22:00..07:00).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Notification Do-Not-Disturb Quiet Hours Scheduler"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["current_hour", "quiet_start_hour", "quiet_end_hour"],
        "properties": {
            "current_hour": {"type": "integer", "minimum": 0, "maximum": 23},
            "quiet_start_hour": {"type": "integer", "minimum": 0, "maximum": 23},
            "quiet_end_hour": {"type": "integer", "minimum": 0, "maximum": 23},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["in_quiet_hours", "defer_hours"],
        "properties": {"in_quiet_hours": {"type": "boolean"}, "defer_hours": {"type": "integer"}},
    },
})
def quiet_hours_defer_calc(
    current_hour: int, quiet_start_hour: int, quiet_end_hour: int
) -> dict[str, Any]:
    """Check quiet-hours containment and return exact deferral hours."""
    if quiet_start_hour == quiet_end_hour:
        return {"in_quiet_hours": False, "defer_hours": 0}
    if quiet_start_hour < quiet_end_hour:
        in_q = quiet_start_hour <= current_hour < quiet_end_hour
    else:
        in_q = current_hour >= quiet_start_hour or current_hour < quiet_end_hour
    defer = ((quiet_end_hour - current_hour) % 24) if in_q else 0
    return {"in_quiet_hours": in_q, "defer_hours": defer}
