"""Phase 10 expanded verified capabilities for AI Agent Development."""

from __future__ import annotations

from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "agents.agent_construction.system_prompt_token_budget",
    "name": "Agent Context Window System+Tools Overhead Budgeter",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_construction",
    "description": "Verify static system prompt, schema, and memory tokens leave >= min_headroom inside context window.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Agent Context Window Headroom Allocation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["context_limit", "system_tokens", "tool_schema_tokens", "memory_tokens"],
        "properties": {
            "context_limit": {"type": "integer", "minimum": 512},
            "system_tokens": {"type": "integer", "minimum": 0},
            "tool_schema_tokens": {"type": "integer", "minimum": 0},
            "memory_tokens": {"type": "integer", "minimum": 0},
            "min_turn_headroom": {"type": "integer", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["remaining_tokens", "fits_with_headroom"],
        "properties": {"remaining_tokens": {"type": "integer"}, "fits_with_headroom": {"type": "boolean"}},
    },
})
def system_prompt_token_budget(
    context_limit: int,
    system_tokens: int,
    tool_schema_tokens: int,
    memory_tokens: int,
    min_turn_headroom: int = 1024,
) -> dict[str, Any]:
    """Compute remaining usable tokens after agent prefix allocations."""
    rem = context_limit - (system_tokens + tool_schema_tokens + memory_tokens)
    return {"remaining_tokens": int(rem), "fits_with_headroom": rem >= min_turn_headroom}


@capability_tool({
    "tool_id": "agents.agent_reasoning.beam_search_prune_candidates",
    "name": "Agent Thought/Plan Candidate Beam Width & Threshold Pruner",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_reasoning",
    "description": "Filter candidate agent plan branches above min_score and keep top beam_width states cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Tree-of-Thoughts / Beam Search Branch Pruning"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["candidates", "beam_width", "min_score"],
        "properties": {
            "candidates": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["id", "score"]}},
            "beam_width": {"type": "integer", "minimum": 1},
            "min_score": {"type": "number"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["surviving_ids", "pruned_count"],
        "properties": {"surviving_ids": {"type": "array"}, "pruned_count": {"type": "integer"}},
    },
})
def beam_search_prune_candidates(
    candidates: list[dict[str, Any]], beam_width: int, min_score: float
) -> dict[str, Any]:
    """Prune low-scoring reasoning branches and keep top-K beam candidates."""
    eligible = sorted(
        (c for c in candidates if float(c["score"]) >= min_score),
        key=lambda c: float(c["score"]),
        reverse=True,
    )
    kept = [str(c["id"]) for c in eligible[:beam_width]]
    return {"surviving_ids": kept, "pruned_count": len(candidates) - len(kept)}


@capability_tool({
    "tool_id": "agents.agent_collaboration.handoff_payload_validate",
    "name": "Inter-Agent Delegation Handoff Contract Validator",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_collaboration",
    "description": "Validate structured task delegation envelopes require task_id, owner_role, scope, and done_criteria.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Structured Subagent Brief Contract Validation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["envelope"],
        "properties": {"envelope": {"type": "object", "minProperties": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["missing_keys", "valid"],
        "properties": {"missing_keys": {"type": "array"}, "valid": {"type": "boolean"}},
    },
})
def handoff_payload_validate(envelope: dict[str, Any]) -> dict[str, Any]:
    """Audit delegation envelope fields for unambiguous subagent briefs."""
    if not envelope:
        raise ValueError("envelope must not be empty.")
    req = ("task_id", "owner_role", "scope", "done_criteria")
    missing = [k for k in req if not str(envelope.get(k, "")).strip()]
    return {"missing_keys": missing, "valid": len(missing) == 0}


@capability_tool({
    "tool_id": "agents.agent_memory_exec.working_memory_scratchpad_diff",
    "name": "Agent Working-Memory State Snapshot Diff Auditor",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_memory_exec",
    "description": "Diff before/after agent scratchpad KV dictionaries into exact added, modified, and deleted state keys.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Deterministic Agent State Checkpointing Diff"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["before", "after"],
        "properties": {"before": {"type": "object"}, "after": {"type": "object"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["added", "modified", "removed", "changed"],
        "properties": {"added": {"type": "array"}, "modified": {"type": "array"}, "removed": {"type": "array"}, "changed": {"type": "boolean"}},
    },
})
def working_memory_scratchpad_diff(before: dict[str, Any], after: dict[str, Any]) -> dict[str, Any]:
    """Diff consecutive agent working memory dicts cleanly."""
    if not before and not after:
        raise ValueError("before and after cannot both be empty.")
    bk, ak = set(before.keys()), set(after.keys())
    added = sorted(ak - bk)
    removed = sorted(bk - ak)
    mod = sorted(k for k in (bk & ak) if before[k] != after[k])
    return {"added": added, "modified": mod, "removed": removed, "changed": bool(added or mod or removed)}


@capability_tool({
    "tool_id": "agents.agent_reasoning.tool_call_cycle_breaker",
    "name": "Agent Identical-Call Loop Guard & Cycle Breaker",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_reasoning",
    "description": "Inspect recent (tool_id:args_sig) call trace history to detect repeated loops >= repeat_limit.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Bounded Agent Execution Loop Prevention"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["call_signatures", "repeat_limit"],
        "properties": {"call_signatures": {"type": "array", "minItems": 1, "items": {"type": "string"}}, "repeat_limit": {"type": "integer", "minimum": 2}},
    },
    "output_schema": {
        "type": "object",
        "required": ["loop_detected", "offending_signature", "max_consecutive"],
        "properties": {"loop_detected": {"type": "boolean"}, "offending_signature": {"type": ["string", "null"]}, "max_consecutive": {"type": "integer"}},
    },
})
def tool_call_cycle_breaker(call_signatures: list[str], repeat_limit: int) -> dict[str, Any]:
    """Detect consecutive identical tool-call loops cleanly."""
    best = cur = 1
    offender = call_signatures[0] if repeat_limit <= 1 else None
    for i in range(1, len(call_signatures)):
        if call_signatures[i] == call_signatures[i - 1]:
            cur += 1
            if cur > best:
                best = cur
                offender = call_signatures[i]
        else:
            cur = 1
    tripped = best >= repeat_limit
    return {"loop_detected": tripped, "offending_signature": offender if tripped else None, "max_consecutive": best}
