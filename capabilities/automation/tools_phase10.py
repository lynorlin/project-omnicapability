"""Phase 10 expanded verified capabilities for Automation & Workflows."""

from __future__ import annotations

import hashlib
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "automation.triggers_schedules.backoff_jitter_cap_series",
    "name": "Capped Equal-Jitter Exponential Retry Delay Schedule Builder",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "triggers_schedules",
    "description": "Compute deterministic equal-jitter exponential retry delays across attempts 0..N-1 cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["AWS Equal-Jitter Exponential Backoff"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["seed_key", "attempts", "base_ms", "cap_ms"],
        "properties": {
            "seed_key": {"type": "string", "minLength": 1},
            "attempts": {"type": "integer", "minimum": 1, "maximum": 12},
            "base_ms": {"type": "integer", "minimum": 10},
            "cap_ms": {"type": "integer", "minimum": 50},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["delays_ms", "total_worst_case_ms"],
        "properties": {"delays_ms": {"type": "array"}, "total_worst_case_ms": {"type": "integer"}},
    },
})
def backoff_jitter_cap_series(seed_key: str, attempts: int, base_ms: int, cap_ms: int) -> dict[str, Any]:
    """Generate deterministic equal-jitter retry delay sequence."""
    delays = []
    for k in range(attempts):
        ceil_v = min(cap_ms, base_ms * (2 ** k))
        half = ceil_v // 2
        h = int.from_bytes(hashlib.sha256(f"{seed_key}:{k}".encode()).digest()[:4], "big") / 0xFFFFFFFF
        delays.append(half + round(h * (ceil_v - half)))
    return {"delays_ms": delays, "total_worst_case_ms": sum(delays)}


@capability_tool({
    "tool_id": "automation.workflow_orchestration.fanin_all_settled_summary",
    "name": "Parallel Fan-In Task Settlement Aggregator",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "workflow_orchestration",
    "description": "Summarize parallel branch statuses (completed/failed/timeout) computing settlement success % and blocker IDs.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Promise.allSettled DAG Barrier Join Summary"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["branches"],
        "properties": {"branches": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["id", "status"]}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["succeeded_count", "failed_ids", "all_ok"],
        "properties": {"succeeded_count": {"type": "integer"}, "failed_ids": {"type": "array"}, "all_ok": {"type": "boolean"}},
    },
})
def fanin_all_settled_summary(branches: list[dict[str, str]]) -> dict[str, Any]:
    """Aggregate settled parallel DAG branch outcomes cleanly."""
    ok = sum(1 for b in branches if b["status"] == "completed")
    bad = [str(b["id"]) for b in branches if b["status"] != "completed"]
    return {"succeeded_count": ok, "failed_ids": bad, "all_ok": len(bad) == 0}


@capability_tool({
    "tool_id": "automation.workflow_orchestration.dag_critical_bottleneck_slack",
    "name": "PERT/CPM DAG Node Total Float Slack & Critical Task Finder",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "workflow_orchestration",
    "description": "Compute earliest/latest finish and schedule slack per DAG step identifying critical zero-slack bottlenecks.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["PERT/CPM Forward & Backward Pass Slack Calculation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["tasks"],
        "properties": {"tasks": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["id", "duration"]}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["makespan", "zero_slack_tasks", "slack_by_task"],
        "properties": {"makespan": {"type": "number"}, "zero_slack_tasks": {"type": "array"}, "slack_by_task": {"type": "object"}},
    },
})
def dag_critical_bottleneck_slack(tasks: list[dict[str, Any]]) -> dict[str, Any]:
    """Run forward/backward CPM passes to compute per-task float slack."""
    by_id = {str(t["id"]): t for t in tasks}
    es: dict[str, float] = {}
    ef: dict[str, float] = {}
    for t in tasks:
        tid = str(t["id"])
        deps = [str(d) for d in t.get("deps", [])]
        es[tid] = max((ef[d] for d in deps), default=0.0)
        ef[tid] = es[tid] + float(t["duration"])
    makespan = max(ef.values())
    succ: dict[str, list[str]] = {tid: [] for tid in by_id}
    for t in tasks:
        for d in t.get("deps", []):
            succ[str(d)].append(str(t["id"]))
    ls: dict[str, float] = {}
    lf: dict[str, float] = {}
    for t in reversed(tasks):
        tid = str(t["id"])
        lf[tid] = min((ls[s] for s in succ[tid]), default=makespan)
        ls[tid] = lf[tid] - float(t["duration"])
    slack = {tid: round(ls[tid] - es[tid], 4) for tid in by_id}
    zeros = [tid for tid, s in slack.items() if abs(s) <= 1e-6]
    return {"makespan": round(makespan, 4), "zero_slack_tasks": zeros, "slack_by_task": slack}


@capability_tool({
    "tool_id": "automation.reporting_notifications.webhook_delivery_slo_rate",
    "name": "Outbound Webhook Delivery Success Rate & P95 Latency Scorer",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "reporting_notifications",
    "description": "Compute 2xx delivery success rate and P95 response latency across outbound webhook delivery telemetry records.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Webhook Delivery Reliability SLO Metering"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["deliveries"],
        "properties": {"deliveries": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["status_code", "latency_ms"]}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["success_rate_pct", "p95_latency_ms", "dead_letter_count"],
        "properties": {"success_rate_pct": {"type": "number"}, "p95_latency_ms": {"type": "number"}, "dead_letter_count": {"type": "integer"}},
    },
})
def webhook_delivery_slo_rate(deliveries: list[dict[str, Any]]) -> dict[str, Any]:
    """Summarize webhook HTTP delivery success ratio and tail latency."""
    ok = sum(1 for d in deliveries if 200 <= int(d["status_code"]) < 300)
    lats = sorted(float(d["latency_ms"]) for d in deliveries)
    idx = min(len(lats) - 1, int(0.95 * (len(lats) - 1)))
    return {
        "success_rate_pct": round((ok / len(deliveries)) * 100.0, 2),
        "p95_latency_ms": round(lats[idx], 2),
        "dead_letter_count": len(deliveries) - ok,
    }


@capability_tool({
    "tool_id": "automation.triggers_schedules.debounce_burst_coalesce",
    "name": "File/Webhook Event Burst Trailing Debounce Coalescer",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "triggers_schedules",
    "description": "Coalesce noisy event bursts separated by <= debounce_seconds into single trailing dispatch timestamps.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Event-Driven Trailing-Edge Debounce Trigger Coalescing"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["event_epochs", "debounce_seconds"],
        "properties": {"event_epochs": {"type": "array", "minItems": 1, "items": {"type": "number", "minimum": 0}}, "debounce_seconds": {"type": "number", "minimum": 0.1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["dispatched_epochs", "coalesced_count"],
        "properties": {"dispatched_epochs": {"type": "array"}, "coalesced_count": {"type": "integer"}},
    },
})
def debounce_burst_coalesce(event_epochs: list[float], debounce_seconds: float) -> dict[str, Any]:
    """Coalesce rapid consecutive trigger timestamps via trailing debounce."""
    s = sorted(event_epochs)
    emitted: list[float] = []
    for i in range(len(s) - 1):
        if s[i + 1] - s[i] > debounce_seconds:
            emitted.append(round(s[i] + debounce_seconds, 3))
    emitted.append(round(s[-1] + debounce_seconds, 3))
    return {"dispatched_epochs": emitted, "coalesced_count": len(s) - len(emitted)}
