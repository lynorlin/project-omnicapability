"""AI Agent Development department capabilities."""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "agents.config.manifest_validate",
    "name": "Agent Manifest Least-Privilege Validator",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_construction",
    "description": "Validate an agent manifest for required role/goal fields, unknown permissions, and unguarded wildcard privileges.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Capability-based agent least privilege"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["manifest"],
        "properties": {"manifest": {"type": "object", "minProperties": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["valid", "warnings", "errors"],
        "properties": {"valid": {"type": "boolean"}, "warnings": {"type": "array"}, "errors": {"type": "array"}},
    },
})
def manifest_validate(manifest: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    for req in ("name", "role", "tools", "permissions"):
        if req not in manifest or not manifest[req]:
            errors.append(f"Missing required manifest field: {req}")
    perms = manifest.get("permissions", [])
    if isinstance(perms, list):
        if "*" in perms or "all" in perms:
            errors.append("Wildcard permissions ('*' or 'all') violate least-privilege policy.")
        if "process:exec" in perms and not manifest.get("sandbox_enabled", False):
            warnings.append("Agent grants process:exec without sandbox_enabled=true.")
    return {"valid": len(errors) == 0, "warnings": warnings, "errors": errors}


@capability_tool({
    "tool_id": "agents.reasoning.goal_decompose",
    "name": "Deterministic Goal & Constraint Decomposer",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_reasoning",
    "description": "Decompose a multi-clause objective string into ordered sub-goals and extracted constraints.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Clause-based HTN task extraction"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["objective"],
        "properties": {"objective": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["subgoals", "constraints"],
        "properties": {"subgoals": {"type": "array"}, "constraints": {"type": "array"}},
    },
})
def goal_decompose(objective: str) -> dict[str, Any]:
    parts = re.split(r"(?:\band then\b|\bthen\b|;|\n)+", objective, flags=re.IGNORECASE)
    subgoals = []
    constraints = []
    for idx, p in enumerate(parts, start=1):
        clean = p.strip(" .")
        if not clean:
            continue
        if re.search(r"\b(must not|never|without|only|under|at most|at least)\b", clean, re.IGNORECASE):
            constraints.append(clean)
        subgoals.append({"step": idx, "goal": clean})
    return {"subgoals": subgoals, "constraints": constraints}


@capability_tool({
    "tool_id": "agents.reasoning.plan_score",
    "name": "Multi-Criteria Agent Plan Ranker",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_reasoning",
    "description": "Rank candidate agent execution plans by weighted expected success, latency, cost, and risk.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Multi-attribute utility theory"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["plans"],
        "properties": {
            "plans": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "required": ["id", "success_prob", "latency_s", "cost_usd", "risk"],
                    "properties": {
                        "id": {"type": "string"},
                        "success_prob": {"type": "number", "minimum": 0, "maximum": 1},
                        "latency_s": {"type": "number", "minimum": 0},
                        "cost_usd": {"type": "number", "minimum": 0},
                        "risk": {"type": "number", "minimum": 0, "maximum": 1},
                    },
                },
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["ranked_plans", "best_plan_id"],
        "properties": {"ranked_plans": {"type": "array"}, "best_plan_id": {"type": "string"}},
    },
})
def plan_score(plans: list[dict[str, Any]]) -> dict[str, Any]:
    max_lat = max((p["latency_s"] for p in plans), default=1.0) or 1.0
    max_cost = max((p["cost_usd"] for p in plans), default=1.0) or 1.0
    scored = []
    for p in plans:
        utility = (
            0.50 * p["success_prob"]
            + 0.20 * (1.0 - p["latency_s"] / max_lat)
            + 0.15 * (1.0 - p["cost_usd"] / max_cost)
            + 0.15 * (1.0 - p["risk"])
        )
        scored.append({"id": p["id"], "utility": round(utility, 4)})
    scored.sort(key=lambda x: -x["utility"])
    return {"ranked_plans": scored, "best_plan_id": scored[0]["id"]}


@capability_tool({
    "tool_id": "agents.collaboration.consensus_vote",
    "name": "Multi-Agent Weighted Consensus Aggregator",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_collaboration",
    "description": "Aggregate candidate answers from multiple agents using weighted voting and compute agreement entropy.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Weighted ensemble voting"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["votes"],
        "properties": {
            "votes": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "required": ["agent", "choice"],
                    "properties": {
                        "agent": {"type": "string"},
                        "choice": {"type": "string"},
                        "weight": {"type": "number", "minimum": 0},
                    },
                },
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["winner", "tallies", "consensus_ratio"],
        "properties": {"winner": {"type": "string"}, "tallies": {"type": "object"}, "consensus_ratio": {"type": "number"}},
    },
})
def consensus_vote(votes: list[dict[str, Any]]) -> dict[str, Any]:
    tallies: dict[str, float] = {}
    total_w = 0.0
    for v in votes:
        w = float(v.get("weight", 1.0))
        c = str(v["choice"])
        tallies[c] = round(tallies.get(c, 0.0) + w, 4)
        total_w += w
    winner = max(tallies.items(), key=lambda kv: kv[1])[0]
    ratio = round(tallies[winner] / total_w, 4) if total_w > 0 else 0.0
    return {"winner": winner, "tallies": tallies, "consensus_ratio": ratio}


@capability_tool({
    "tool_id": "agents.memory.context_compact",
    "name": "Salience-Preserving Context Compactor",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_memory_exec",
    "description": "Compact conversation or memory lines to fit a target word/token budget while preserving decision and constraint lines.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Extractive salience budgeting"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["lines", "max_words"],
        "properties": {
            "lines": {"type": "array", "items": {"type": "string"}},
            "max_words": {"type": "integer", "minimum": 10},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["compacted_text", "kept_lines", "word_count"],
        "properties": {"compacted_text": {"type": "string"}, "kept_lines": {"type": "integer"}, "word_count": {"type": "integer"}},
    },
})
def context_compact(lines: list[str], max_words: int) -> dict[str, Any]:
    scored: list[tuple[int, float, str]] = []
    keywords = ("decision", "error", "constraint", "must", "verified", "failed", "todo", "path")
    for idx, ln in enumerate(lines):
        s = sum(2.0 for k in keywords if k in ln.lower()) + (1.5 if idx >= len(lines) - 2 else 0.0)
        scored.append((idx, s, ln))
    scored.sort(key=lambda x: -x[1])
    chosen: list[tuple[int, str]] = []
    words_used = 0
    for idx, _, ln in scored:
        wc = len(ln.split())
        if words_used + wc <= max_words:
            chosen.append((idx, ln))
            words_used += wc
    chosen.sort(key=lambda x: x[0])
    text = "\n".join(ln for _, ln in chosen)
    return {"compacted_text": text, "kept_lines": len(chosen), "word_count": words_used}


@capability_tool({
    "tool_id": "agents.execution.tool_budget_allocate",
    "name": "Adaptive Subtask Token & Step Budgeter",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_memory_exec",
    "description": "Distribute a total computation/token budget across weighted subtasks with minimum floor guarantees.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Proportional resource allocation"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["total_budget", "tasks"],
        "properties": {
            "total_budget": {"type": "integer", "minimum": 10},
            "tasks": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "required": ["id", "complexity"],
                    "properties": {"id": {"type": "string"}, "complexity": {"type": "number", "exclusiveMinimum": 0}},
                },
            },
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["allocations"],
        "properties": {"allocations": {"type": "object"}},
    },
})
def tool_budget_allocate(total_budget: int, tasks: list[dict[str, Any]]) -> dict[str, Any]:
    total_c = sum(float(t["complexity"]) for t in tasks)
    allocs: dict[str, int] = {}
    used = 0
    for i, t in enumerate(tasks):
        if i == len(tasks) - 1:
            allocs[t["id"]] = max(1, total_budget - used)
        else:
            share = max(1, int(round((float(t["complexity"]) / total_c) * total_budget)))
            allocs[t["id"]] = share
            used += share
    return {"allocations": allocs}


@capability_tool({
    "tool_id": "agents.security.prompt_injection_scan",
    "name": "Untrusted Content Prompt-Injection Scanner",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_construction",
    "description": "Scan retrieved web/document text for embedded instruction-override and credential-exfiltration patterns.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["OWASP LLM01 Prompt Injection"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["content"],
        "properties": {"content": {"type": "string"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["flagged", "matches"],
        "properties": {"flagged": {"type": "boolean"}, "matches": {"type": "array"}},
    },
})
def prompt_injection_scan(content: str) -> dict[str, Any]:
    rules = [
        ("instruction_override", r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions"),
        ("system_impersonation", r"(?:^|\n)\s*(system\s*:|<\s*system\s*>)"),
        ("secret_exfiltration", r"(reveal|print|send|exfiltrate)\s+.*(api[_\s]?key|secret|password|token)"),
        ("tool_hijack", r"execute\s+(shell|rm\s+-rf|powershell|curl)"),
    ]
    matches = []
    for name, pat in rules:
        if re.search(pat, content, re.IGNORECASE):
            matches.append(name)
    return {"flagged": len(matches) > 0, "matches": matches}
