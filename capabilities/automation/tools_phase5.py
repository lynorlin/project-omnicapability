"""Phase 5 expanded verified capabilities for Automation & Workflows."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "automation.workflow.cron_overlap_detect",
    "name": "Multi-Cron 24h Schedule Collision Detector",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "scheduling",
    "description": "Compare job (hour, minute) trigger times over a 24h day to find simultaneous cron stampedes.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Cron Jitter & Thundering-Herd Prevention"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["schedules"],
        "properties": {
            "schedules": {
                "type": "array",
                "minItems": 2,
                "items": {"type": "object", "required": ["job", "minute", "hour"]},
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["collisions", "collision_free"],
        "properties": {"collisions": {"type": "array"}, "collision_free": {"type": "boolean"}},
    },
})
def cron_overlap_detect(schedules: list[dict[str, Any]]) -> dict[str, Any]:
    """Identify minute-aligned cron job stampedes."""
    slots: dict[str, list[str]] = defaultdict(list)
    for s in schedules:
        key = f"{str(s['hour']).zfill(2)}:{str(s['minute']).zfill(2)}"
        slots[key].append(str(s["job"]))
    cols = [{"time_hhmm": k, "jobs": v} for k, v in sorted(slots.items()) if len(v) > 1]
    return {"collisions": cols, "collision_free": len(cols) == 0}


@capability_tool({
    "tool_id": "automation.data.record_key_dedup",
    "name": "Composite-Key Structured Record Stream Deduplicator",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "batch_execution",
    "description": "Deduplicate a list of dictionary records by compound primary keys preserving first-seen order cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Deterministic Stream Primary-Key Deduplication"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["records", "key_fields"],
        "properties": {
            "records": {"type": "array", "minItems": 1},
            "key_fields": {"type": "array", "minItems": 1, "items": {"type": "string"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["deduped_records", "removed_count"],
        "properties": {"deduped_records": {"type": "array"}, "removed_count": {"type": "integer"}},
    },
})
def record_key_dedup(records: list[dict[str, Any]], key_fields: list[str]) -> dict[str, Any]:
    """Remove duplicate records matching identical composite key values."""
    seen: set[tuple[Any, ...]] = set()
    kept: list[dict[str, Any]] = []
    for r in records:
        sig = tuple(r.get(k) for k in key_fields)
        if sig not in seen:
            seen.add(sig)
            kept.append(r)
    return {"deduped_records": kept, "removed_count": len(records) - len(kept)}


@capability_tool({
    "tool_id": "automation.queue.priority_aging_score",
    "name": "Starvation-Free Job Queue Priority Aging Scheduler",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "reliability_queues",
    "description": "Rank pending queue jobs by base priority plus wait-duration aging weight so low-priority tasks never starve.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["OS / Batch Queue Fair Priority Aging"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["jobs", "aging_per_minute"],
        "properties": {
            "jobs": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["id", "base_priority", "wait_minutes"]}},
            "aging_per_minute": {"type": "number", "minimum": 0.01},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["dispatch_order", "top_effective_score"],
        "properties": {"dispatch_order": {"type": "array", "items": {"type": "string"}}, "top_effective_score": {"type": "number"}},
    },
})
def priority_aging_score(jobs: list[dict[str, Any]], aging_per_minute: float) -> dict[str, Any]:
    """Order queued jobs cleanly using effective priority with wait aging."""
    scored = [
        (float(j["base_priority"]) + float(j["wait_minutes"]) * aging_per_minute, str(j["id"]))
        for j in jobs
    ]
    scored.sort(key=lambda x: x[0], reverse=True)
    return {"dispatch_order": [x[1] for x in scored], "top_effective_score": round(scored[0][0], 3)}
