"""Phase 11 expanded verified capabilities for Automation & Workflows."""

from __future__ import annotations

import hashlib
import hmac
import math
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "automation.triggers_schedules.cron_dow_dom_conflict_audit",
    "name": "5-Field Vixie Cron DOM-vs-DOW Boolean OR Semantics Auditor",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "triggers_schedules",
    "description": "Detect classic 5-field cron pitfall where specifying both day-of-month and day-of-week creates an unintended union.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["POSIX / Vixie Cron DOM-DOW Union Semantics"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["cron_expr"],
        "properties": {"cron_expr": {"type": "string", "minLength": 9}},
    },
    "output_schema": {
        "type": "object",
        "required": ["has_dom_dow_or_pitfall", "dom_field", "dow_field"],
        "properties": {"has_dom_dow_or_pitfall": {"type": "boolean"}, "dom_field": {"type": "string"}, "dow_field": {"type": "string"}},
    },
})
def cron_dow_dom_conflict_audit(cron_expr: str) -> dict[str, Any]:
    """Check whether both DOM and DOW fields in a 5-field cron are restricted."""
    parts = cron_expr.strip().split()
    if len(parts) != 5:
        raise ValueError("cron_expr must have exactly 5 whitespace-separated fields.")
    dom, dow = parts[2], parts[4]
    pitfall = (dom != "*") and (dow != "*")
    return {"has_dom_dow_or_pitfall": pitfall, "dom_field": dom, "dow_field": dow}


@capability_tool({
    "tool_id": "automation.workflow_orchestration.webhook_payload_hmac_sign",
    "name": "Stripe-Style Timestamped HMAC-SHA256 Webhook Signature Builder",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "workflow_orchestration",
    "description": "Compute deterministic HMAC-SHA256 signature header over '{timestamp}.{payload}' preventing replay tampering.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Standard Signed Webhook Timestamp HMAC-SHA256"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["secret", "timestamp_epoch", "payload"],
        "properties": {
            "secret": {"type": "string", "minLength": 4},
            "timestamp_epoch": {"type": "integer", "minimum": 1},
            "payload": {"type": "string", "minLength": 2},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["signature_header", "v1_hex"],
        "properties": {"signature_header": {"type": "string"}, "v1_hex": {"type": "string"}},
    },
})
def webhook_payload_hmac_sign(secret: str, timestamp_epoch: int, payload: str) -> dict[str, Any]:
    """Generate t=<ts>,v1=<hmac_sha256> webhook signature string."""
    if not secret.strip() or not payload.strip():
        raise ValueError("secret and payload must not be blank.")
    signed_msg = f"{timestamp_epoch}.{payload}".encode("utf-8")
    digest = hmac.new(secret.encode("utf-8"), signed_msg, hashlib.sha256).hexdigest()
    return {"signature_header": f"t={timestamp_epoch},v1={digest}", "v1_hex": digest}


@capability_tool({
    "tool_id": "automation.reporting_notifications.pager_escalation_schedule",
    "name": "On-Call Round-Robin Shift Rotation & Escalation Resolver",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "reporting_notifications",
    "description": "Determine active primary and secondary on-call responders for an arbitrary day index in a shift roster.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Incident Response On-Call Shift Rotation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["roster", "shift_days", "day_offset"],
        "properties": {
            "roster": {"type": "array", "minItems": 2, "items": {"type": "string"}},
            "shift_days": {"type": "integer", "minimum": 1},
            "day_offset": {"type": "integer", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["primary", "secondary", "shift_index"],
        "properties": {"primary": {"type": "string"}, "secondary": {"type": "string"}, "shift_index": {"type": "integer"}},
    },
})
def pager_escalation_schedule(roster: list[str], shift_days: int, day_offset: int) -> dict[str, Any]:
    """Compute primary and backup on-call responders for a scheduled rotation day."""
    if len(roster) < 2:
        raise ValueError("roster must contain at least 2 responders.")
    shift_idx = day_offset // shift_days
    p_idx = shift_idx % len(roster)
    s_idx = (p_idx + 1) % len(roster)
    return {"primary": roster[p_idx], "secondary": roster[s_idx], "shift_index": shift_idx}


@capability_tool({
    "tool_id": "automation.workflow_orchestration.idempotent_batch_chunk_keys",
    "name": "Resumable Batch Job Deterministic Chunk Idempotency Keygen",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "workflow_orchestration",
    "description": "Partition batch items into size-K slices and attach collision-free SHA-256 idempotency keys per slice.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Resumable ETL Partition Idempotency Keys"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["run_id", "items", "chunk_size"],
        "properties": {
            "run_id": {"type": "string", "minLength": 2},
            "items": {"type": "array", "minItems": 1},
            "chunk_size": {"type": "integer", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["chunks", "chunk_count"],
        "properties": {"chunks": {"type": "array"}, "chunk_count": {"type": "integer"}},
    },
})
def idempotent_batch_chunk_keys(run_id: str, items: list[Any], chunk_size: int) -> dict[str, Any]:
    """Create chunked batch descriptors with deterministic SHA-256 keys."""
    if not run_id.strip():
        raise ValueError("run_id must not be blank.")
    chunks = []
    n_chunks = math.ceil(len(items) / chunk_size)
    for idx in range(n_chunks):
        slc = items[idx * chunk_size : (idx + 1) * chunk_size]
        key = hashlib.sha256(f"{run_id}:{idx}:{repr(slc)}".encode("utf-8")).hexdigest()[:24]
        chunks.append({"chunk_index": idx, "count": len(slc), "idempotency_key": key})
    return {"chunks": chunks, "chunk_count": len(chunks)}


@capability_tool({
    "tool_id": "automation.triggers_schedules.circuit_halfopen_probe_eval",
    "name": "Half-Open Circuit Breaker Recovery Probe State Transition Evaluator",
    "version": "1.0.0",
    "category": "automation",
    "subcategory": "triggers_schedules",
    "description": "Determine next circuit breaker state ('closed' vs 'open' vs 'half_open') from probe results and quorum.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Resilience4j / Polly Half-Open Circuit Breaker"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["probe_outcomes", "required_consecutive_ok"],
        "properties": {
            "probe_outcomes": {"type": "array", "minItems": 1},
            "required_consecutive_ok": {"type": "integer", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["next_state", "consecutive_ok"],
        "properties": {"next_state": {"type": "string"}, "consecutive_ok": {"type": "integer"}},
    },
})
def circuit_halfopen_probe_eval(probe_outcomes: list[bool], required_consecutive_ok: int) -> dict[str, Any]:
    """Evaluate consecutive boolean half-open probe outcomes into next circuit state."""
    if not probe_outcomes:
        raise ValueError("probe_outcomes must not be empty.")
    streak = 0
    for ok in probe_outcomes:
        if not ok:
            return {"next_state": "open", "consecutive_ok": 0}
        streak += 1
        if streak >= required_consecutive_ok:
            return {"next_state": "closed", "consecutive_ok": streak}
    return {"next_state": "half_open", "consecutive_ok": streak}
