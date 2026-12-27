"""Phase 8 expanded verified capabilities for Automation & Workflows."""

from __future__ import annotations

import hashlib
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "automation.triggers_schedules.rate_quota_sliding_window",
    "name": "Sliding-Window Webhook / Trigger Rate Quota Evaluator",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "triggers_schedules",
    "description": "Count events inside [now_epoch - window_seconds, now_epoch] and enforce max_events quota returning allow/deny.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Sliding-Log Rate Limiter Window Counter"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["event_epochs", "now_epoch", "window_seconds", "max_events"],
        "properties": {
            "event_epochs": {"type": "array", "items": {"type": "number", "minimum": 0}},
            "now_epoch": {"type": "number", "minimum": 0},
            "window_seconds": {"type": "number", "minimum": 1},
            "max_events": {"type": "integer", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["active_in_window", "allowed", "remaining_quota"],
        "properties": {"active_in_window": {"type": "integer"}, "allowed": {"type": "boolean"}, "remaining_quota": {"type": "integer"}},
    },
})
def rate_quota_sliding_window(
    event_epochs: list[float], now_epoch: float, window_seconds: float, max_events: int
) -> dict[str, Any]:
    """Check sliding window trigger quota cleanly."""
    lo = now_epoch - window_seconds
    active = sum(1 for t in event_epochs if lo <= t <= now_epoch)
    allowed = active < max_events
    return {"active_in_window": active, "allowed": allowed, "remaining_quota": max(0, max_events - active)}


@capability_tool({
    "tool_id": "automation.workflow_orchestration.deadlock_wait_for_cycle",
    "name": "Worker Wait-For Lock Dependency Deadlock Cycle Detector",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "workflow_orchestration",
    "description": "Analyze workflow job lock wait-for edges (job -> blocking_job) to detect circular deadlocks.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Operating Systems Wait-For Graph Deadlock Cycle Detection"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["wait_edges"],
        "properties": {"wait_edges": {"type": "array", "minItems": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["deadlocked", "cycle_nodes"],
        "properties": {"deadlocked": {"type": "boolean"}, "cycle_nodes": {"type": "array"}},
    },
})
def deadlock_wait_for_cycle(wait_edges: list[list[str]]) -> dict[str, Any]:
    """Detect cycle in wait-for directed lock dependency graph."""
    adj: dict[str, list[str]] = {}
    for u, v in wait_edges:
        adj.setdefault(str(u), []).append(str(v))
    state: dict[str, int] = {}
    stack: list[str] = []

    def _dfs(u: str) -> list[str] | None:
        state[u] = 1
        stack.append(u)
        for v in adj.get(u, []):
            st = state.get(v, 0)
            if st == 1:
                idx = stack.index(v)
                return stack[idx:] + [v]
            if st == 0:
                res = _dfs(v)
                if res:
                    return res
        stack.pop()
        state[u] = 2
        return None

    for n in sorted(adj):
        if state.get(n, 0) == 0:
            cyc = _dfs(n)
            if cyc:
                return {"deadlocked": True, "cycle_nodes": cyc}
    return {"deadlocked": False, "cycle_nodes": []}


@capability_tool({
    "tool_id": "automation.workflow_orchestration.batch_partition_binpack",
    "name": "First-Fit Decreasing Job Payload Bin-Packer",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "workflow_orchestration",
    "description": "Pack variably weighted batch items into worker/API payload batches bounded by max_weight via First-Fit Decreasing.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["First-Fit Decreasing 1D Bin Packing Algorithm"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["items", "bin_capacity"],
        "properties": {
            "items": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["id", "weight"]}},
            "bin_capacity": {"type": "number", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["bin_count", "bins"],
        "properties": {"bin_count": {"type": "integer"}, "bins": {"type": "array"}},
    },
})
def batch_partition_binpack(items: list[dict[str, Any]], bin_capacity: float) -> dict[str, Any]:
    """Pack batch items into minimum capacity-bounded worker bins."""
    ordered = sorted(items, key=lambda x: float(x["weight"]), reverse=True)
    bins: list[list[str]] = []
    loads: list[float] = []
    for it in ordered:
        w = float(it["weight"])
        if w > bin_capacity or w <= 0:
            raise ValueError(f"Invalid item weight {w} for bin capacity {bin_capacity}.")
        placed = False
        for i, cur in enumerate(loads):
            if cur + w <= bin_capacity + 1e-9:
                bins[i].append(str(it["id"]))
                loads[i] += w
                placed = True
                break
        if not placed:
            bins.append([str(it["id"])])
            loads.append(w)
    return {"bin_count": len(bins), "bins": bins}


@capability_tool({
    "tool_id": "automation.reporting_notifications.alert_dedup_suppress",
    "name": "Notification Storm Fingerprint Cooldown Suppressor",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "reporting_notifications",
    "description": "Deduplicate sorted alert events sharing identical (service, rule) fingerprints within cooldown_seconds.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Alertmanager Group/Cooldown Notification Deduplication"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["alerts", "cooldown_seconds"],
        "properties": {
            "alerts": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["service", "rule", "epoch"]}},
            "cooldown_seconds": {"type": "number", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["emitted_count", "suppressed_count", "emitted_fingerprints"],
        "properties": {"emitted_count": {"type": "integer"}, "suppressed_count": {"type": "integer"}, "emitted_fingerprints": {"type": "array"}},
    },
})
def alert_dedup_suppress(alerts: list[dict[str, Any]], cooldown_seconds: float) -> dict[str, Any]:
    """Suppress duplicate notification storms inside cooldown windows."""
    last_sent: dict[str, float] = {}
    emitted: list[str] = []
    suppressed = 0
    for al in sorted(alerts, key=lambda a: float(a["epoch"])):
        fp = hashlib.sha1(f"{al['service']}:{al['rule']}".encode()).hexdigest()[:12]
        ep = float(al["epoch"])
        if fp not in last_sent or (ep - last_sent[fp]) >= cooldown_seconds:
            last_sent[fp] = ep
            emitted.append(fp)
        else:
            suppressed += 1
    return {"emitted_count": len(emitted), "suppressed_count": suppressed, "emitted_fingerprints": emitted}
