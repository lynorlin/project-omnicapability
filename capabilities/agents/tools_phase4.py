"""Phase 4 expanded verified capabilities for AI Agent Development."""

from __future__ import annotations

from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "agents.memory.salience_evict",
    "name": "Salience-Weighted Working Memory LRU Evictor",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_memory_exec",
    "description": "Retain top-K agent working memory records under a token budget by priority/salience weight and recency.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Salience-Aware Agent Working Memory Management"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["items", "token_budget"],
        "properties": {
            "items": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["id", "tokens", "salience"]}},
            "token_budget": {"type": "integer", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["kept_ids", "evicted_ids", "used_tokens"],
        "properties": {"kept_ids": {"type": "array"}, "evicted_ids": {"type": "array"}, "used_tokens": {"type": "integer"}},
    },
})
def salience_evict(items: list[dict[str, Any]], token_budget: int) -> dict[str, Any]:
    """Select highest-salience memory items fitting token_budget."""
    ordered = sorted(items, key=lambda x: (float(x["salience"]), -int(x["tokens"])), reverse=True)
    kept, evicted = [], []
    used = 0
    for it in ordered:
        tok = int(it["tokens"])
        if used + tok <= token_budget:
            kept.append(it["id"])
            used += tok
        else:
            evicted.append(it["id"])
    return {"kept_ids": kept, "evicted_ids": evicted, "used_tokens": used}


@capability_tool({
    "tool_id": "agents.routing.fallback_chain_select",
    "name": "SLA & Cost-Constrained Tool Fallback Chain Builder",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_collaboration",
    "description": "Filter candidate agent tools by local_free preference and latency budget, returning an ordered fallback chain.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Graceful Degradation Tool Fallback Routing"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["candidates", "max_latency_ms"],
        "properties": {
            "candidates": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["tool_id", "latency_ms", "local_free"]}},
            "max_latency_ms": {"type": "number", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["ordered_chain", "excluded_count"],
        "properties": {"ordered_chain": {"type": "array", "items": {"type": "string"}}, "excluded_count": {"type": "integer"}},
    },
})
def fallback_chain_select(candidates: list[dict[str, Any]], max_latency_ms: float) -> dict[str, Any]:
    """Build ordered fallback chain prioritizing local_free and lowest latency."""
    eligible = [c for c in candidates if float(c["latency_ms"]) <= max_latency_ms]
    eligible.sort(key=lambda c: (not bool(c["local_free"]), float(c["latency_ms"])))
    return {"ordered_chain": [c["tool_id"] for c in eligible], "excluded_count": len(candidates) - len(eligible)}


@capability_tool({
    "tool_id": "agents.eval.trajectory_efficiency",
    "name": "Agent Execution Trajectory Step & Error Efficiency Scorer",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_reasoning",
    "description": "Score completed agent tool-call trace against optimal step count, penalizing retries and failed calls.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["AgentBench / SWE-Agent Trajectory Efficiency Metrics"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["step_statuses", "optimal_steps"],
        "properties": {
            "step_statuses": {"type": "array", "minItems": 1, "items": {"type": "string"}},
            "optimal_steps": {"type": "integer", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["step_overhead_ratio", "error_rate", "efficiency_score"],
        "properties": {"step_overhead_ratio": {"type": "number"}, "error_rate": {"type": "number"}, "efficiency_score": {"type": "number"}},
    },
})
def trajectory_efficiency(step_statuses: list[str], optimal_steps: int) -> dict[str, Any]:
    """Evaluate agent trajectory efficiency and error ratio."""
    total = len(step_statuses)
    fails = sum(1 for s in step_statuses if s.lower() != "success")
    overhead = total / optimal_steps
    err_rate = fails / total
    eff = max(0.0, min(1.0, (optimal_steps / total) * (1.0 - err_rate)))
    return {
        "step_overhead_ratio": round(overhead, 3),
        "error_rate": round(err_rate, 3),
        "efficiency_score": round(eff, 4),
    }
