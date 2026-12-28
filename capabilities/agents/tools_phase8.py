"""Phase 8 expanded verified capabilities for AI Agent Development."""

from __future__ import annotations

import math
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "agents.agent_construction.tool_permission_subset_check",
    "name": "Agent Role Capability Ceiling & Least-Privilege Subset Validator",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_construction",
    "description": "Verify that tools/permissions requested by a worker agent stay strictly inside its authorized sandbox ceiling.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Principle of Least Privilege Agent Delegation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["requested_permissions", "granted_ceiling"],
        "properties": {
            "requested_permissions": {"type": "array", "minItems": 1, "items": {"type": "string"}},
            "granted_ceiling": {"type": "array", "items": {"type": "string"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["authorized", "denied_permissions"],
        "properties": {"authorized": {"type": "boolean"}, "denied_permissions": {"type": "array"}},
    },
})
def tool_permission_subset_check(
    requested_permissions: list[str], granted_ceiling: list[str]
) -> dict[str, Any]:
    """Validate requested agent permissions against authorized ceiling."""
    ceil = set(granted_ceiling)
    denied = sorted({p for p in requested_permissions if p not in ceil})
    return {"authorized": len(denied) == 0, "denied_permissions": denied}


@capability_tool({
    "tool_id": "agents.agent_reasoning.plan_critique_diff_audit",
    "name": "Iterative Plan Revision Step-Churn & Stability Scorer",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_reasoning",
    "description": "Compare initial and revised agent step IDs reporting added steps, dropped steps, and Jaccard plan stability.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Plan Revision Stability & Thrashing Detection"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["initial_steps", "revised_steps"],
        "properties": {
            "initial_steps": {"type": "array", "minItems": 1, "items": {"type": "string"}},
            "revised_steps": {"type": "array", "minItems": 1, "items": {"type": "string"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["added", "removed", "stability_jaccard"],
        "properties": {"added": {"type": "array"}, "removed": {"type": "array"}, "stability_jaccard": {"type": "number"}},
    },
})
def plan_critique_diff_audit(initial_steps: list[str], revised_steps: list[str]) -> dict[str, Any]:
    """Diff plan revisions cleanly computing added/removed steps and stability."""
    s0, s1 = set(initial_steps), set(revised_steps)
    jac = len(s0 & s1) / len(s0 | s1)
    return {"added": sorted(s1 - s0), "removed": sorted(s0 - s1), "stability_jaccard": round(jac, 4)}


@capability_tool({
    "tool_id": "agents.agent_collaboration.voting_borda_quorum",
    "name": "Quorum-Enforced Multi-Agent Ranked Consensus Selector",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_collaboration",
    "description": "Enforce minimum panel voter turnout fraction before aggregating ranked multi-agent candidate preferences.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Quorum-Gated Committee Decision Aggregation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["panel_size", "ballots", "min_quorum_ratio"],
        "properties": {
            "panel_size": {"type": "integer", "minimum": 1},
            "ballots": {"type": "array", "minItems": 1, "items": {"type": "array", "minItems": 1, "items": {"type": "string"}}},
            "min_quorum_ratio": {"type": "number", "minimum": 0.1, "maximum": 1.0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["quorum_met", "winner", "turnout_ratio"],
        "properties": {"quorum_met": {"type": "boolean"}, "winner": {"type": ["string", "null"]}, "turnout_ratio": {"type": "number"}},
    },
})
def voting_borda_quorum(
    panel_size: int, ballots: list[list[str]], min_quorum_ratio: float
) -> dict[str, Any]:
    """Validate quorum participation before awarding committee consensus."""
    turnout = len(ballots) / panel_size
    if turnout < min_quorum_ratio or not ballots:
        return {"quorum_met": False, "winner": None, "turnout_ratio": round(turnout, 4)}
    pts: dict[str, int] = {}
    for b in ballots:
        for i, c in enumerate(b):
            pts[c] = pts.get(c, 0) + (len(b) - i)
    winner = min(pts.items(), key=lambda kv: (-kv[1], kv[0]))[0]
    return {"quorum_met": True, "winner": winner, "turnout_ratio": round(turnout, 4)}


@capability_tool({
    "tool_id": "agents.agent_memory_exec.episodic_decay_half_life",
    "name": "Exponential Temporal Decay Episodic Memory Re-Ranker",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_memory_exec",
    "description": "Re-weight episodic memory base relevance scores using exponential half-life temporal decay exp(-ln2 * age / half_life).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Ebbinghaus / Park Generative Agents Recency Decay"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["memories", "half_life_hours"],
        "properties": {
            "memories": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["id", "base_score", "age_hours"]}},
            "half_life_hours": {"type": "number", "minimum": 0.1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["top_memory_id", "ranked_memories"],
        "properties": {"top_memory_id": {"type": "string"}, "ranked_memories": {"type": "array"}},
    },
})
def episodic_decay_half_life(memories: list[dict[str, Any]], half_life_hours: float) -> dict[str, Any]:
    """Score and rank episodic memories with half-life exponential decay."""
    lam = math.log(2.0) / half_life_hours
    ranked = []
    for m in memories:
        decayed = float(m["base_score"]) * math.exp(-lam * max(0.0, float(m["age_hours"])))
        ranked.append({"id": str(m["id"]), "decayed_score": round(decayed, 6)})
    ranked.sort(key=lambda r: r["decayed_score"], reverse=True)
    return {"top_memory_id": ranked[0]["id"], "ranked_memories": ranked}
