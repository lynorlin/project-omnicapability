"""Phase 7 expanded verified capabilities for Automation & Workflows."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "automation.schedule.window_blackout_filter",
    "name": "ISO Scheduled Timestamp Maintenance Blackout Filter",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "triggers_schedules",
    "description": "Filter ISO-8601 candidate execution timestamps excluding UTC hours falling inside recurring maintenance blackout intervals.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Maintenance Blackout Window Scheduler Gate"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["timestamps_iso", "blackout_hours_utc"],
        "properties": {
            "timestamps_iso": {"type": "array", "minItems": 1, "items": {"type": "string"}},
            "blackout_hours_utc": {"type": "array", "items": {"type": "integer", "minimum": 0, "maximum": 23}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["allowed_timestamps", "blocked_count"],
        "properties": {"allowed_timestamps": {"type": "array"}, "blocked_count": {"type": "integer"}},
    },
})
def window_blackout_filter(timestamps_iso: list[str], blackout_hours_utc: list[int]) -> dict[str, Any]:
    """Filter planned run timestamps against UTC blackout hours cleanly."""
    blocked = set(blackout_hours_utc)
    allowed: list[str] = []
    b_cnt = 0
    for ts in timestamps_iso:
        dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
        if dt.hour in blocked:
            b_cnt += 1
        else:
            allowed.append(ts)
    return {"allowed_timestamps": allowed, "blocked_count": b_cnt}


@capability_tool({
    "tool_id": "automation.workflow.fanout_merge_reduce",
    "name": "Parallel Fan-Out Record Group-By Sum & Count Reducer",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "workflow_orchestration",
    "description": "Reduce flattened parallel branch result dictionaries grouped by a key field summing a numeric value field.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["MapReduce Group-By Sum Workflow Combiner"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["records", "group_key", "sum_field"],
        "properties": {
            "records": {"type": "array", "minItems": 1},
            "group_key": {"type": "string", "minLength": 1},
            "sum_field": {"type": "string", "minLength": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["buckets", "group_count"],
        "properties": {"buckets": {"type": "object"}, "group_count": {"type": "integer"}},
    },
})
def fanout_merge_reduce(records: list[dict[str, Any]], group_key: str, sum_field: str) -> dict[str, Any]:
    """Aggregate parallel worker record outputs into grouped sums and counts."""
    buckets: dict[str, dict[str, float | int]] = {}
    for r in records:
        k = str(r.get(group_key, "_missing"))
        val = float(r.get(sum_field, 0.0))
        b = buckets.setdefault(k, {"count": 0, "sum": 0.0})
        b["count"] = int(b["count"]) + 1
        b["sum"] = round(float(b["sum"]) + val, 6)
    return {"buckets": dict(sorted(buckets.items())), "group_count": len(buckets)}


@capability_tool({
    "tool_id": "automation.reporting.sla_breach_digest",
    "name": "Workflow Job Execution SLA Breach & P95 Digest",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "reporting_notifications",
    "description": "Summarize observed workflow run durations against an SLA target seconds ceiling with breach IDs and P95 latency.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Workflow Runtime SLA Digest Reporting"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["runs", "sla_seconds"],
        "properties": {
            "runs": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["run_id", "duration_s"]}},
            "sla_seconds": {"type": "number", "minimum": 0.01},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["breached_run_ids", "compliance_pct", "p95_seconds"],
        "properties": {"breached_run_ids": {"type": "array"}, "compliance_pct": {"type": "number"}, "p95_seconds": {"type": "number"}},
    },
})
def sla_breach_digest(runs: list[dict[str, Any]], sla_seconds: float) -> dict[str, Any]:
    """Compute SLA compliance percentage, breach IDs, and P95 runtime."""
    durs = sorted(float(r["duration_s"]) for r in runs)
    breaches = [str(r["run_id"]) for r in runs if float(r["duration_s"]) > sla_seconds]
    idx = min(len(durs) - 1, int(0.95 * (len(durs) - 1)))
    comp = ((len(runs) - len(breaches)) / len(runs)) * 100.0
    return {"breached_run_ids": breaches, "compliance_pct": round(comp, 2), "p95_seconds": round(durs[idx], 3)}


@capability_tool({
    "tool_id": "automation.workflow.compensating_rollback_order",
    "name": "Saga Pattern Reverse-Dependency Compensating Plan Generator",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "workflow_orchestration",
    "description": "Given completed forward workflow steps and optional rollback handlers, emit reverse compensating execution order.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Garcia-Molina Saga Compensating Transaction Ordering"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["completed_steps"],
        "properties": {
            "completed_steps": {
                "type": "array",
                "minItems": 1,
                "items": {"type": "object", "required": ["step_id"]},
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["rollback_plan", "step_count"],
        "properties": {"rollback_plan": {"type": "array"}, "step_count": {"type": "integer"}},
    },
})
def compensating_rollback_order(completed_steps: list[dict[str, Any]]) -> dict[str, Any]:
    """Build Saga LIFO compensating action schedule skipping non-compensable steps."""
    plan = []
    for st in reversed(completed_steps):
        comp = st.get("compensate_action")
        if comp:
            plan.append({"step_id": str(st["step_id"]), "compensate_action": str(comp)})
    return {"rollback_plan": plan, "step_count": len(plan)}
