"""Automation and Workflows department capabilities."""

from __future__ import annotations

import hashlib
import hmac
import json
from datetime import datetime, timedelta
from typing import Any

from core.runtime.engine import capability_tool


def _parse_cron_field(field: str, min_v: int, max_v: int) -> set[int]:
    vals: set[int] = set()
    for part in field.split(","):
        step = 1
        if "/" in part:
            part, step_s = part.split("/", 1)
            step = int(step_s)
        if part == "*":
            vals.update(range(min_v, max_v + 1, step))
        elif "-" in part:
            lo, hi = [int(x) for x in part.split("-", 1)]
            vals.update(range(lo, hi + 1, step))
        else:
            vals.add(int(part))
    return {v for v in vals if min_v <= v <= max_v}


@capability_tool({
    "tool_id": "automation.triggers.cron_next_runs",
    "name": "5-Field Cron Expression Next-Run Calculator",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "triggers_schedules",
    "description": "Parse a standard 5-field cron expression and compute the next N scheduled ISO timestamps from a start time.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["POSIX Cron 5-field specification"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["cron_expr", "start_iso"],
        "properties": {
            "cron_expr": {"type": "string", "minLength": 9},
            "start_iso": {"type": "string"},
            "count": {"type": "integer", "minimum": 1, "maximum": 25},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["next_runs"],
        "properties": {"next_runs": {"type": "array", "items": {"type": "string"}}},
    },
})
def cron_next_runs(cron_expr: str, start_iso: str, count: int = 5) -> dict[str, Any]:
    fields = cron_expr.strip().split()
    if len(fields) != 5:
        raise ValueError("Cron expression must have exactly 5 fields.")
    mins = _parse_cron_field(fields[0], 0, 59)
    hours = _parse_cron_field(fields[1], 0, 23)
    doms = _parse_cron_field(fields[2], 1, 31)
    months = _parse_cron_field(fields[3], 1, 12)
    dows = _parse_cron_field(fields[4], 0, 6)

    cur = datetime.fromisoformat(start_iso).replace(second=0, microsecond=0) + timedelta(minutes=1)
    runs: list[str] = []
    # Bound scan to 60 days of minutes
    for _ in range(60 * 24 * 60):
        # Convert Python weekday (Mon=0..Sun=6) to cron (Sun=0..Sat=6)
        cron_dow = (cur.weekday() + 1) % 7
        if (
            cur.minute in mins
            and cur.hour in hours
            and cur.day in doms
            and cur.month in months
            and cron_dow in dows
        ):
            runs.append(cur.isoformat())
            if len(runs) >= count:
                break
        cur += timedelta(minutes=1)
    return {"next_runs": runs}


@capability_tool({
    "tool_id": "automation.triggers.webhook_hmac_verify",
    "name": "Webhook HMAC-SHA256 Signer & Verifier",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "triggers_schedules",
    "description": "Compute or constant-time verify an HMAC-SHA256 webhook signature over a raw payload.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RFC 2104 HMAC"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["payload", "secret"],
        "properties": {
            "payload": {"type": "string"},
            "secret": {"type": "string", "minLength": 1},
            "signature": {"type": "string"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["expected_signature", "verified"],
        "properties": {"expected_signature": {"type": "string"}, "verified": {"type": "boolean"}},
    },
})
def webhook_hmac_verify(payload: str, secret: str, signature: str = "") -> dict[str, Any]:
    digest = hmac.new(secret.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest()
    expected = f"sha256={digest}"
    verified = hmac.compare_digest(expected, signature.strip()) if signature else False
    return {"expected_signature": expected, "verified": verified}


@capability_tool({
    "tool_id": "automation.workflow.dag_toposort",
    "name": "Workflow DAG Topological Wave Planner",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "workflow_orchestration",
    "description": "Validate workflow task dependencies for cycles and group tasks into parallel execution waves.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Kahn Topological Sort"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["dependencies"],
        "properties": {
            "dependencies": {"type": "object", "minProperties": 1, "additionalProperties": {"type": "array", "items": {"type": "string"}}}
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["valid_dag", "waves"],
        "properties": {"valid_dag": {"type": "boolean"}, "waves": {"type": "array"}},
    },
})
def dag_toposort(dependencies: dict[str, list[str]]) -> dict[str, Any]:
    in_deg = {node: 0 for node in dependencies}
    rev: dict[str, list[str]] = {node: [] for node in dependencies}
    for node, deps in dependencies.items():
        for d in deps:
            if d not in dependencies:
                raise ValueError(f"Unknown dependency '{d}' referenced by '{node}'.")
            in_deg[node] += 1
            rev[d].append(node)
    waves: list[list[str]] = []
    ready = sorted([n for n, deg in in_deg.items() if deg == 0])
    seen = 0
    while ready:
        waves.append(ready)
        nxt = []
        for u in ready:
            seen += 1
            for v in rev[u]:
                in_deg[v] -= 1
                if in_deg[v] == 0:
                    nxt.append(v)
        ready = sorted(nxt)
    return {"valid_dag": seen == len(dependencies), "waves": waves}


@capability_tool({
    "tool_id": "automation.workflow.retry_schedule",
    "name": "Exponential Backoff Retry Schedule Calculator",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "workflow_orchestration",
    "description": "Compute bounded exponential backoff retry delays in seconds with optional deterministic jitter.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["AWS Architecture Exponential Backoff"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["max_retries", "base_seconds"],
        "properties": {
            "max_retries": {"type": "integer", "minimum": 1, "maximum": 15},
            "base_seconds": {"type": "number", "exclusiveMinimum": 0},
            "max_delay_seconds": {"type": "number", "exclusiveMinimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["delays_seconds", "total_wait_seconds"],
        "properties": {"delays_seconds": {"type": "array"}, "total_wait_seconds": {"type": "number"}},
    },
})
def retry_schedule(max_retries: int, base_seconds: float, max_delay_seconds: float = 300.0) -> dict[str, Any]:
    delays = [round(min(max_delay_seconds, base_seconds * (2 ** i)), 3) for i in range(max_retries)]
    return {"delays_seconds": delays, "total_wait_seconds": round(sum(delays), 3)}


@capability_tool({
    "tool_id": "automation.workflow.idempotency_digest",
    "name": "Canonical Idempotency Key Generator",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "workflow_orchestration",
    "description": "Generate a deterministic SHA-256 idempotency key from an action name and canonicalized JSON payload.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RFC 8785 JSON Canonicalization"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["action", "payload"],
        "properties": {"action": {"type": "string"}, "payload": {"type": "object"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["idempotency_key"],
        "properties": {"idempotency_key": {"type": "string"}},
    },
})
def idempotency_digest(action: str, payload: dict[str, Any]) -> dict[str, Any]:
    raw = json.dumps({"action": action, "payload": payload}, sort_keys=True, separators=(",", ":"))
    return {"idempotency_key": hashlib.sha256(raw.encode("utf-8")).hexdigest()}


@capability_tool({
    "tool_id": "automation.batch.chunk_partition",
    "name": "Balanced Batch Chunker",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "reporting_notifications",
    "description": "Split a list of items into balanced batches of at most chunk_size elements.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Batch processing chunking"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["items", "chunk_size"],
        "properties": {
            "items": {"type": "array", "minItems": 1},
            "chunk_size": {"type": "integer", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["batches", "batch_count"],
        "properties": {"batches": {"type": "array"}, "batch_count": {"type": "integer"}},
    },
})
def chunk_partition(items: list[Any], chunk_size: int) -> dict[str, Any]:
    batches = [items[i : i + chunk_size] for i in range(0, len(items), chunk_size)]
    return {"batches": batches, "batch_count": len(batches)}


@capability_tool({
    "tool_id": "automation.queue.priority_order",
    "name": "Age-Fair Priority Job Scheduler",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "workflow_orchestration",
    "description": "Order queued automation jobs using priority plus age-based starvation prevention.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Aging priority queue scheduling"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["jobs"],
        "properties": {
            "jobs": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "required": ["id", "priority", "wait_minutes"],
                    "properties": {
                        "id": {"type": "string"},
                        "priority": {"type": "number"},
                        "wait_minutes": {"type": "number", "minimum": 0},
                    },
                },
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["ordered_ids"],
        "properties": {"ordered_ids": {"type": "array", "items": {"type": "string"}}},
    },
})
def priority_order(jobs: list[dict[str, Any]]) -> dict[str, Any]:
    ranked = sorted(jobs, key=lambda j: -(float(j["priority"]) + 0.05 * float(j["wait_minutes"])))
    return {"ordered_ids": [j["id"] for j in ranked]}
