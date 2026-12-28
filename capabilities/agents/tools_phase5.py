"""Phase 5 expanded verified capabilities for AI Agent Development."""

from __future__ import annotations

import math
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "agents.planning.goal_conflict_detect",
    "name": "Agent Constraint & Subgoal Contradiction Detector",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_reasoning",
    "description": "Detect incompatible boolean or numeric bounds across subgoal constraint dictionaries before planning execution.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Constraint Satisfaction Conflict Detection"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["constraints"],
        "properties": {"constraints": {"type": "array", "minItems": 1, "items": {"type": "object"}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["feasible", "conflicts"],
        "properties": {"feasible": {"type": "boolean"}, "conflicts": {"type": "array", "items": {"type": "string"}}},
    },
})
def goal_conflict_detect(constraints: list[dict[str, Any]]) -> dict[str, Any]:
    """Detect contradictory boolean flags or inverted min/max constraints."""
    merged_bool: dict[str, bool] = {}
    conflicts: list[str] = []
    min_bounds: dict[str, float] = {}
    max_bounds: dict[str, float] = {}
    for c in constraints:
        for k, v in c.items():
            if isinstance(v, bool):
                if k in merged_bool and merged_bool[k] != v:
                    conflicts.append(f"Boolean conflict on '{k}': {merged_bool[k]} vs {v}")
                merged_bool[k] = v
            elif k.startswith("min_") and isinstance(v, (int, float)):
                base = k[4:]
                min_bounds[base] = max(min_bounds.get(base, float("-inf")), float(v))
            elif k.startswith("max_") and isinstance(v, (int, float)):
                base = k[4:]
                max_bounds[base] = min(max_bounds.get(base, float("inf")), float(v))
    if merged_bool.get("offline_only") and merged_bool.get("requires_network"):
        conflicts.append("Contradiction: offline_only=True conflicts with requires_network=True")
    for k in set(min_bounds) & set(max_bounds):
        if min_bounds[k] > max_bounds[k]:
            conflicts.append(f"Range conflict on '{k}': min={min_bounds[k]} > max={max_bounds[k]}")
    return {"feasible": len(conflicts) == 0, "conflicts": sorted(set(conflicts))}


@capability_tool({
    "tool_id": "agents.routing.confidence_calibrate",
    "name": "Softmax Candidate Tool Confidence & Ambiguity Scorer",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_collaboration",
    "description": "Convert raw candidate tool scores via softmax temperature scaling and flag close ambiguity margins.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Temperature-Scaled Softmax Uncertainty Calibration"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["scores"],
        "properties": {
            "scores": {"type": "object", "minProperties": 1, "additionalProperties": {"type": "number"}},
            "temperature": {"type": "number", "minimum": 0.05},
            "min_margin": {"type": "number", "minimum": 0.01},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["selected_id", "probabilities", "margin", "ambiguous"],
        "properties": {
            "selected_id": {"type": "string"},
            "probabilities": {"type": "object"},
            "margin": {"type": "number"},
            "ambiguous": {"type": "boolean"},
        },
    },
})
def confidence_calibrate(
    scores: dict[str, float], temperature: float = 1.0, min_margin: float = 0.15
) -> dict[str, Any]:
    """Compute calibrated selection probabilities and ambiguity flag."""
    if not scores:
        raise ValueError("scores must not be empty.")
    max_s = max(float(v) for v in scores.values())
    exps = {k: math.exp((float(v) - max_s) / temperature) for k, v in scores.items()}
    tot = sum(exps.values())
    probs = {k: round(v / tot, 5) for k, v in exps.items()}
    ranked = sorted(probs.items(), key=lambda kv: kv[1], reverse=True)
    margin = ranked[0][1] - (ranked[1][1] if len(ranked) > 1 else 0.0)
    return {
        "selected_id": ranked[0][0],
        "probabilities": probs,
        "margin": round(margin, 5),
        "ambiguous": margin < min_margin and len(ranked) > 1,
    }


@capability_tool({
    "tool_id": "agents.memory.episodic_timeline_slice",
    "name": "Episodic Memory Time-Window & Tag Filter",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_memory_exec",
    "description": "Filter timestamped agent episodic memory records by inclusive ISO start/end window and required tags.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Episodic Memory Temporal Retrieval"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["records"],
        "properties": {
            "records": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["id", "timestamp_iso"]}},
            "start_iso": {"type": "string"},
            "end_iso": {"type": "string"},
            "required_tags": {"type": "array", "items": {"type": "string"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["matched_ids", "match_count"],
        "properties": {"matched_ids": {"type": "array"}, "match_count": {"type": "integer"}},
    },
})
def episodic_timeline_slice(
    records: list[dict[str, Any]],
    start_iso: str = "",
    end_iso: str = "",
    required_tags: list[str] | None = None,
) -> dict[str, Any]:
    """Slice episodic memory records cleanly by ISO bounds and tag filter."""
    req = set(required_tags or [])
    matched = []
    for r in records:
        ts = str(r["timestamp_iso"])
        if start_iso and ts < start_iso:
            continue
        if end_iso and ts > end_iso:
            continue
        tags = set(r.get("tags", []))
        if req and not req.issubset(tags):
            continue
        matched.append(r["id"])
    return {"matched_ids": matched, "match_count": len(matched)}
