"""Phase 4 expanded verified capabilities for Automation & Workflows."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "automation.retry.circuit_breaker_state",
    "name": "Service Circuit Breaker State Transition Evaluator",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "reliability_queues",
    "description": "Evaluate recent request outcomes against failure-rate threshold to transition circuit breaker CLOSED/OPEN/HALF_OPEN.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Nygard Release It! Circuit Breaker Pattern"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["current_state", "recent_successes", "failure_threshold_pct"],
        "properties": {
            "current_state": {"type": "string", "enum": ["CLOSED", "OPEN", "HALF_OPEN"]},
            "recent_successes": {"type": "array", "minItems": 1, "items": {"type": "boolean"}},
            "failure_threshold_pct": {"type": "number", "minimum": 1, "maximum": 100},
            "cooldown_elapsed": {"type": "boolean"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["next_state", "failure_rate_pct", "allow_traffic"],
        "properties": {"next_state": {"type": "string"}, "failure_rate_pct": {"type": "number"}, "allow_traffic": {"type": "boolean"}},
    },
})
def circuit_breaker_state(
    current_state: str,
    recent_successes: list[bool],
    failure_threshold_pct: float,
    cooldown_elapsed: bool = False,
) -> dict[str, Any]:
    """Compute next circuit breaker state cleanly."""
    fails = sum(1 for ok in recent_successes if not ok)
    fail_pct = (fails / len(recent_successes)) * 100.0
    if current_state == "OPEN":
        nxt = "HALF_OPEN" if cooldown_elapsed else "OPEN"
    elif current_state == "HALF_OPEN":
        nxt = "CLOSED" if all(recent_successes) else "OPEN"
    else:
        nxt = "OPEN" if fail_pct >= failure_threshold_pct else "CLOSED"
    return {"next_state": nxt, "failure_rate_pct": round(fail_pct, 2), "allow_traffic": nxt != "OPEN"}


@capability_tool({
    "tool_id": "automation.schedule.sla_window_check",
    "name": "Batch Job Completion SLA Deadline Auditor",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "scheduling",
    "description": "Verify ISO completion timestamps against scheduled start + max_delay_minutes SLA thresholds.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Airflow / Dagster Job SLA Compliance"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["scheduled_iso", "completed_iso", "max_delay_minutes"],
        "properties": {
            "scheduled_iso": {"type": "string", "minLength": 10},
            "completed_iso": {"type": "string", "minLength": 10},
            "max_delay_minutes": {"type": "number", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["elapsed_minutes", "sla_met", "breach_minutes"],
        "properties": {"elapsed_minutes": {"type": "number"}, "sla_met": {"type": "boolean"}, "breach_minutes": {"type": "number"}},
    },
})
def sla_window_check(scheduled_iso: str, completed_iso: str, max_delay_minutes: float) -> dict[str, Any]:
    """Audit job execution duration against SLA deadline."""
    t0 = datetime.fromisoformat(scheduled_iso.replace("Z", "+00:00"))
    t1 = datetime.fromisoformat(completed_iso.replace("Z", "+00:00"))
    elapsed_min = (t1 - t0).total_seconds() / 60.0
    breach = max(0.0, elapsed_min - max_delay_minutes)
    return {"elapsed_minutes": round(elapsed_min, 2), "sla_met": elapsed_min <= max_delay_minutes, "breach_minutes": round(breach, 2)}


@capability_tool({
    "tool_id": "automation.data.json_path_extract",
    "name": "Safe Dotted Path JSON Field Extractor",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "dag_control",
    "description": "Extract values from nested JSON objects/arrays using safe dot + index expressions like 'user.roles.0.name'.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Safe Structured Payload Path Lookup"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["payload", "paths"],
        "properties": {"payload": {"type": "object"}, "paths": {"type": "array", "minItems": 1, "items": {"type": "string"}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["extracted", "missing_paths"],
        "properties": {"extracted": {"type": "object"}, "missing_paths": {"type": "array", "items": {"type": "string"}}},
    },
})
def json_path_extract(payload: dict[str, Any], paths: list[str]) -> dict[str, Any]:
    """Resolve safe dotted property and list-index paths across dicts."""
    extracted: dict[str, Any] = {}
    missing: list[str] = []
    for path in paths:
        cur: Any = payload
        found = True
        for seg in path.split("."):
            if isinstance(cur, dict) and seg in cur:
                cur = cur[seg]
            elif isinstance(cur, list) and seg.isdigit() and int(seg) < len(cur):
                cur = cur[int(seg)]
            else:
                found = False
                break
        if found:
            extracted[path] = cur
        else:
            missing.append(path)
    return {"extracted": extracted, "missing_paths": missing}
