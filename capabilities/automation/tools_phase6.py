"""Phase 6 expanded verified capabilities for Automation & Workflows."""

from __future__ import annotations

import hashlib
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "automation.workflow.topo_wave_duration",
    "name": "Parallel Workflow DAG Wave Wall-Clock Estimator",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "dag_control",
    "description": "Compute concurrency-bounded wave completion time given parallel DAG task waves and worker pool size.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Concurrency-Bounded DAG Schedule Makespan"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["waves", "durations_s", "max_workers"],
        "properties": {
            "waves": {"type": "array", "minItems": 1},
            "durations_s": {"type": "object", "minProperties": 1},
            "max_workers": {"type": "integer", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["sequential_seconds", "parallel_seconds", "speedup"],
        "properties": {"sequential_seconds": {"type": "number"}, "parallel_seconds": {"type": "number"}, "speedup": {"type": "number"}},
    },
})
def topo_wave_duration(
    waves: list[list[str]], durations_s: dict[str, float], max_workers: int
) -> dict[str, Any]:
    """Estimate list-scheduled makespan across DAG waves and worker count."""
    seq = 0.0
    par = 0.0
    for wave in waves:
        missing = [tid for tid in wave if tid not in durations_s]
        if missing:
            raise ValueError(f"Missing duration(s) for task ID(s): {missing}")
        task_durs = sorted((float(durations_s[tid]) for tid in wave), reverse=True)
        seq += sum(task_durs)
        workers = [0.0] * max_workers
        for d in task_durs:
            workers.sort()
            workers[0] += d
        par += max(workers, default=0.0)
    return {
        "sequential_seconds": round(seq, 3),
        "parallel_seconds": round(par, 3),
        "speedup": round(seq / max(1e-9, par), 3),
    }


@capability_tool({
    "tool_id": "automation.data.record_equijoin",
    "name": "In-Memory Inner/Left Equijoin Record Merger",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "batch_execution",
    "description": "Perform hash-indexed inner or left equijoin across two structured record lists on a common key cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Hash-Join ETL Stream Operator"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["left_records", "right_records", "join_key"],
        "properties": {
            "left_records": {"type": "array", "minItems": 1},
            "right_records": {"type": "array", "minItems": 1},
            "join_key": {"type": "string", "minLength": 1},
            "how": {"type": "string", "enum": ["inner", "left"]},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["joined_records", "row_count"],
        "properties": {"joined_records": {"type": "array"}, "row_count": {"type": "integer"}},
    },
})
def record_equijoin(
    left_records: list[dict[str, Any]],
    right_records: list[dict[str, Any]],
    join_key: str,
    how: str = "inner",
) -> dict[str, Any]:
    """Hash-join two record collections cleanly."""
    r_index: dict[Any, list[dict[str, Any]]] = {}
    for r in right_records:
        if join_key in r:
            r_index.setdefault(r[join_key], []).append(r)
    joined: list[dict[str, Any]] = []
    for l in left_records:
        k = l.get(join_key)
        matches = r_index.get(k, [])
        if matches:
            for m in matches:
                joined.append({**l, **m})
        elif how == "left":
            joined.append(dict(l))
    return {"joined_records": joined, "row_count": len(joined)}


@capability_tool({
    "tool_id": "automation.retry.jitter_window_sample",
    "name": "Bounded Deterministic Decorrelated Retry Delay Generator",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "reliability_queues",
    "description": "Compute deterministic hash-jittered retry sleep windows bounded within [min_ms, cap_ms] per task key & attempt.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Hash-Seeded Full Jitter Exponential Backoff"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["task_key", "attempt", "base_ms", "cap_ms"],
        "properties": {
            "task_key": {"type": "string", "minLength": 1},
            "attempt": {"type": "integer", "minimum": 0, "maximum": 15},
            "base_ms": {"type": "integer", "minimum": 10},
            "cap_ms": {"type": "integer", "minimum": 50},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["delay_ms", "window_ceiling_ms"],
        "properties": {"delay_ms": {"type": "integer"}, "window_ceiling_ms": {"type": "integer"}},
    },
})
def jitter_window_sample(task_key: str, attempt: int, base_ms: int, cap_ms: int) -> dict[str, Any]:
    """Produce deterministic pseudo-random jitter delay within exponential cap."""
    ceil_ms = min(cap_ms, base_ms * (2 ** attempt))
    digest = hashlib.sha256(f"{task_key}:{attempt}".encode("utf-8")).digest()
    frac = int.from_bytes(digest[:4], "big") / 0xFFFFFFFF
    delay = max(base_ms, round(base_ms + frac * max(0, ceil_ms - base_ms)))
    return {"delay_ms": delay, "window_ceiling_ms": ceil_ms}


@capability_tool({
    "tool_id": "automation.routing.schema_version_route",
    "name": "Event Envelope Major-Version Compatibility Router",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "dag_control",
    "description": "Route event payloads to handler endpoints matching their schema SemVer major version cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Versioned Event Bus Contract Routing"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["schema_version", "handlers_by_major"],
        "properties": {"schema_version": {"type": "string", "minLength": 1}, "handlers_by_major": {"type": "object"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["major_version", "selected_handler", "supported"],
        "properties": {"major_version": {"type": "string"}, "selected_handler": {"type": ["string", "null"]}, "supported": {"type": "boolean"}},
    },
})
def schema_version_route(schema_version: str, handlers_by_major: dict[str, str]) -> dict[str, Any]:
    """Dispatch event schema versions cleanly by SemVer major digit."""
    major = schema_version.strip().lstrip("v").split(".", 1)[0]
    handler = handlers_by_major.get(major) or handlers_by_major.get(f"v{major}")
    return {"major_version": major, "selected_handler": handler, "supported": handler is not None}
