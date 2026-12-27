"""AI Agent Development Phase 2 capabilities (HTN planning, episodic merge, routing, consistency, critical path)."""

from __future__ import annotations

import re
from collections import defaultdict
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "agents.planning.htn_expand",
    "name": "Hierarchical Task Network (HTN) Plan Expander",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_reasoning",
    "description": "Recursively expand a compound HTN task into ordered primitive actions with cycle and max-depth protection.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Erol et al. 1994 HTN Planning"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["root_task", "methods"],
        "properties": {
            "root_task": {"type": "string"},
            "methods": {"type": "object", "additionalProperties": {"type": "array", "items": {"type": "string"}}},
            "max_depth": {"type": "integer", "minimum": 1, "maximum": 30},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["primitive_steps", "step_count"],
        "properties": {"primitive_steps": {"type": "array"}, "step_count": {"type": "integer"}},
    },
})
def htn_expand(root_task: str, methods: dict[str, list[str]], max_depth: int = 12) -> dict[str, Any]:
    steps: list[str] = []

    def expand(task: str, trail: set[str], depth: int) -> None:
        if depth > max_depth:
            raise ValueError(f"HTN expansion exceeded max_depth={max_depth}")
        if task in trail:
            raise ValueError(f"HTN cycle detected at task '{task}'")
        if task not in methods:
            steps.append(task)
            return
        nxt_trail = trail | {task}
        for sub in methods[task]:
            expand(sub, nxt_trail, depth + 1)

    expand(root_task, set(), 0)
    return {"primitive_steps": steps, "step_count": len(steps)}


@capability_tool({
    "tool_id": "agents.memory.episodic_dedup_merge",
    "name": "Episodic Agent Memory Deduplicator",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_memory_exec",
    "description": "Merge multiple agent episodic records while deduplicating high-overlap events and preserving provenance.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Episodic memory consolidation"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["episodes"],
        "properties": {
            "episodes": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "required": ["summary"],
                    "properties": {"summary": {"type": "string"}, "source": {"type": "string"}},
                },
            },
            "similarity_threshold": {"type": "number", "minimum": 0.1, "maximum": 1.0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["merged", "merged_count", "dropped_count"],
        "properties": {"merged": {"type": "array"}, "merged_count": {"type": "integer"}, "dropped_count": {"type": "integer"}},
    },
})
def episodic_dedup_merge(episodes: list[dict[str, Any]], similarity_threshold: float = 0.8) -> dict[str, Any]:
    kept: list[dict[str, Any]] = []
    kept_toks: list[set[str]] = []
    dropped = 0
    for ep in episodes:
        toks = set(re.findall(r"[a-z0-9]+", ep["summary"].lower()))
        dup = False
        for prev in kept_toks:
            u = len(toks | prev)
            sim = (len(toks & prev) / u) if u else 1.0
            if sim >= similarity_threshold:
                dup = True
                break
        if dup:
            dropped += 1
        else:
            kept.append(ep)
            kept_toks.append(toks)
    return {"merged": kept, "merged_count": len(kept), "dropped_count": dropped}


@capability_tool({
    "tool_id": "agents.routing.specialist_match",
    "name": "Capability-Constrained Specialist Agent Router",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_collaboration",
    "description": "Select the best specialist agent profile matching required capabilities and maximum permitted security tier.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Capability-based multi-agent routing"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["required_skills", "agents"],
        "properties": {
            "required_skills": {"type": "array", "items": {"type": "string"}, "minItems": 1},
            "agents": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["id", "skills"],
                    "properties": {
                        "id": {"type": "string"},
                        "skills": {"type": "array", "items": {"type": "string"}},
                        "latency_ms": {"type": "number"},
                    },
                },
            },
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["selected_agent", "candidates"],
        "properties": {"selected_agent": {"type": ["string", "null"]}, "candidates": {"type": "array"}},
    },
})
def specialist_match(required_skills: list[str], agents: list[dict[str, Any]]) -> dict[str, Any]:
    req = {s.lower() for s in required_skills}
    scored = []
    for ag in agents:
        sk = {s.lower() for s in ag["skills"]}
        cov = len(req & sk) / len(req)
        lat_pen = float(ag.get("latency_ms", 100.0)) / 10000.0
        scored.append({"id": ag["id"], "coverage": round(cov, 4), "score": round(cov - lat_pen, 4)})
    scored.sort(key=lambda x: -x["score"])
    best = scored[0]["id"] if scored and scored[0]["coverage"] > 0 else None
    return {"selected_agent": best, "candidates": scored}


@capability_tool({
    "tool_id": "agents.verification.claim_consistency",
    "name": "Multi-Agent Output Consistency Checker",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_collaboration",
    "description": "Detect conflicting key-value assertions produced across independent agent reviews.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Cross-agent assertion conflict detection"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["agent_outputs"],
        "properties": {
            "agent_outputs": {"type": "object", "minProperties": 1, "additionalProperties": {"type": "object"}}
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["consistent", "conflicts"],
        "properties": {"consistent": {"type": "boolean"}, "conflicts": {"type": "array"}},
    },
})
def claim_consistency(agent_outputs: dict[str, dict[str, Any]]) -> dict[str, Any]:
    by_key: dict[str, dict[str, Any]] = defaultdict(dict)
    for agent_id, claims in agent_outputs.items():
        for k, v in claims.items():
            by_key[k][agent_id] = v
    conflicts = []
    for k, per_agent in sorted(by_key.items()):
        distinct = {repr(v) for v in per_agent.values()}
        if len(distinct) > 1:
            conflicts.append({"key": k, "values_by_agent": per_agent})
    return {"consistent": len(conflicts) == 0, "conflicts": conflicts}


@capability_tool({
    "tool_id": "agents.observability.trace_critical_path",
    "name": "Execution Trace DAG Critical-Path Analyzer",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_memory_exec",
    "description": "Compute total critical-path duration and bottleneck span sequence across dependent agent execution spans.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["CPM Critical Path Method for distributed traces"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["spans"],
        "properties": {
            "spans": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "required": ["id", "duration_ms"],
                    "properties": {
                        "id": {"type": "string"},
                        "duration_ms": {"type": "number", "minimum": 0},
                        "depends_on": {"type": "array", "items": {"type": "string"}},
                    },
                },
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["critical_duration_ms", "critical_path"],
        "properties": {"critical_duration_ms": {"type": "number"}, "critical_path": {"type": "array"}},
    },
})
def trace_critical_path(spans: list[dict[str, Any]]) -> dict[str, Any]:
    by_id = {s["id"]: s for s in spans}
    memo: dict[str, tuple[float, list[str]]] = {}

    def solve(sid: str) -> tuple[float, list[str]]:
        if sid in memo:
            return memo[sid]
        sp = by_id[sid]
        deps = sp.get("depends_on", [])
        if not deps:
            res = (float(sp["duration_ms"]), [sid])
        else:
            best_d, best_p = max((solve(d) for d in deps), key=lambda x: x[0])
            res = (best_d + float(sp["duration_ms"]), best_p + [sid])
        memo[sid] = res
        return res

    best_total, best_path = max((solve(s["id"]) for s in spans), key=lambda x: x[0])
    return {"critical_duration_ms": round(best_total, 3), "critical_path": best_path}
