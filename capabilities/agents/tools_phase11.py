"""Phase 11 expanded verified capabilities for AI Agent Development."""

from __future__ import annotations

import json
import math
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "agents.agent_construction.tool_schema_token_footprint",
    "name": "Dynamic Tool Declaration Schema Prompt Token Cost Estimator",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_construction",
    "description": "Compute serialized character count and estimated ~4 chars/token context cost for candidate tool schemas.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Dynamic Tool Discovery Context Accounting"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["tool_specs"],
        "properties": {"tool_specs": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["name"]}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["tool_count", "serialized_chars", "estimated_tokens"],
        "properties": {"tool_count": {"type": "integer"}, "serialized_chars": {"type": "integer"}, "estimated_tokens": {"type": "integer"}},
    },
})
def tool_schema_token_footprint(tool_specs: list[dict[str, Any]]) -> dict[str, Any]:
    """Measure serialized JSON character length and token footprint of tool schemas."""
    if not tool_specs:
        raise ValueError("tool_specs must not be empty.")
    payload = json.dumps(tool_specs, separators=(",", ":"))
    return {"tool_count": len(tool_specs), "serialized_chars": len(payload), "estimated_tokens": math.ceil(len(payload) / 4.0)}


@capability_tool({
    "tool_id": "agents.agent_reasoning.reflection_critique_gate",
    "name": "Multi-Criterion Self-Reflection Quality Pass/Revise Gate",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_reasoning",
    "description": "Evaluate critic scores and mandatory checks to decide accept, revise, or abort next agent iteration.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Reflexion / Critic-Gated Agent Verification"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["checks", "attempt", "max_attempts"],
        "properties": {
            "checks": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["name", "passed", "critical"]}},
            "attempt": {"type": "integer", "minimum": 1},
            "max_attempts": {"type": "integer", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["decision", "failed_critical", "pass_ratio"],
        "properties": {"decision": {"type": "string"}, "failed_critical": {"type": "array"}, "pass_ratio": {"type": "number"}},
    },
})
def reflection_critique_gate(checks: list[dict[str, Any]], attempt: int, max_attempts: int) -> dict[str, Any]:
    """Gate agent output progression across critical and advisory rubric checks."""
    passed_n = sum(1 for c in checks if c["passed"])
    crit_fail = [str(c["name"]) for c in checks if c["critical"] and not c["passed"]]
    ratio = passed_n / len(checks)
    if not crit_fail and ratio >= 0.8:
        decision = "accept"
    elif attempt < max_attempts:
        decision = "revise"
    else:
        decision = "abort"
    return {"decision": decision, "failed_critical": crit_fail, "pass_ratio": round(ratio, 3)}


@capability_tool({
    "tool_id": "agents.agent_collaboration.subagent_fanout_shard_plan",
    "name": "Weighted LPT Subagent Work-Slice Balanced Sharding Planner",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_collaboration",
    "description": "Distribute weighted work items across W subagents using Longest-Processing-Time greedy load balancing.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["LPT Makespan Load Balancing for Parallel Agents"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["tasks", "worker_count"],
        "properties": {
            "tasks": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["id", "cost"]}},
            "worker_count": {"type": "integer", "minimum": 1, "maximum": 32},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["shards", "max_shard_cost", "imbalance_ratio"],
        "properties": {"shards": {"type": "array"}, "max_shard_cost": {"type": "number"}, "imbalance_ratio": {"type": "number"}},
    },
})
def subagent_fanout_shard_plan(tasks: list[dict[str, Any]], worker_count: int) -> dict[str, Any]:
    """Balance heterogeneous tasks across subagent workers via LPT scheduling."""
    ordered = sorted(((str(t["id"]), float(t["cost"])) for t in tasks), key=lambda x: x[1], reverse=True)
    if any(c < 0 for _, c in ordered):
        raise ValueError("Task cost must be non-negative.")
    shards: list[dict[str, Any]] = [{"worker": i + 1, "task_ids": [], "total_cost": 0.0} for i in range(worker_count)]
    for tid, cost in ordered:
        lightest = min(shards, key=lambda s: s["total_cost"])
        lightest["task_ids"].append(tid)
        lightest["total_cost"] = round(lightest["total_cost"] + cost, 4)
    costs = [s["total_cost"] for s in shards]
    avg = sum(costs) / len(costs) if sum(costs) > 0 else 1.0
    return {"shards": shards, "max_shard_cost": max(costs), "imbalance_ratio": round(max(costs) / avg, 4)}


@capability_tool({
    "tool_id": "agents.agent_memory_exec.memory_ttl_gc_sweep",
    "name": "Agent Memory TTL Expiration & Pinned Key Garbage Collector",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_memory_exec",
    "description": "Identify expired agent memory records past expires_at epoch while preserving explicitly pinned records.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Time-Bounded Agent Memory Lifecycle Governance"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["entries", "now_epoch"],
        "properties": {
            "entries": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["key", "expires_at"]}},
            "now_epoch": {"type": "number", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["retained_keys", "evicted_keys"],
        "properties": {"retained_keys": {"type": "array"}, "evicted_keys": {"type": "array"}},
    },
})
def memory_ttl_gc_sweep(entries: list[dict[str, Any]], now_epoch: float) -> dict[str, Any]:
    """Partition memory records into retained vs TTL-expired keys honoring pinned exemptions."""
    retained, evicted = [], []
    for ent in entries:
        key = str(ent["key"])
        pinned = bool(ent.get("pinned", False))
        if not pinned and float(ent["expires_at"]) <= now_epoch:
            evicted.append(key)
        else:
            retained.append(key)
    return {"retained_keys": retained, "evicted_keys": evicted}


@capability_tool({
    "tool_id": "agents.agent_construction.mcp_tool_name_collision_check",
    "name": "MCP Server Registered Tool Identifier & Case Collision Auditor",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_construction",
    "description": "Audit proposed MCP tool names for duplicates, case-insensitive collisions, and invalid whitespace/character patterns.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Model Context Protocol (MCP) Tool Naming Conventions"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["tool_names"],
        "properties": {"tool_names": {"type": "array", "minItems": 1, "items": {"type": "string"}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["collisions", "invalid_names", "clean"],
        "properties": {"collisions": {"type": "array"}, "invalid_names": {"type": "array"}, "clean": {"type": "boolean"}},
    },
})
def mcp_tool_name_collision_check(tool_names: list[str]) -> dict[str, Any]:
    """Check candidate MCP tool identifiers for collisions and syntax validity."""
    import re
    if not tool_names:
        raise ValueError("tool_names must not be empty.")
    seen: dict[str, str] = {}
    collisions: list[str] = []
    invalid: list[str] = []
    for name in tool_names:
        low = name.lower()
        if not re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", name):
            invalid.append(name)
        if low in seen:
            collisions.append(f"{name} conflicts with {seen[low]}")
        else:
            seen[low] = name
    return {"collisions": collisions, "invalid_names": invalid, "clean": not collisions and not invalid}
