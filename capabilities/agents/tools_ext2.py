"""Phase 3 extended verified capabilities for the AI Agent Development department."""

from __future__ import annotations

import heapq
import re
from typing import Any

from core.runtime.engine import capability_tool
from core.schema import validate_json_schema


@capability_tool({
    "tool_id": "agents.planning.dependency_order",
    "name": "Agent Task DAG Topological Scheduler",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_reasoning",
    "description": "Compute a deterministic topological execution wave order across dependent agent subtasks and detect cycles.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Kahn's Topological Wave Algorithm"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["tasks"],
        "properties": {
            "tasks": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "required": ["id"],
                    "properties": {
                        "id": {"type": "string", "minLength": 1},
                        "depends_on": {"type": "array", "items": {"type": "string"}},
                    },
                },
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["acyclic", "waves", "flat_order"],
        "properties": {
            "acyclic": {"type": "boolean"},
            "waves": {"type": "array"},
            "flat_order": {"type": "array", "items": {"type": "string"}},
        },
    },
})
def dependency_order(tasks: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute parallel execution waves over a task dependency DAG."""
    ids = [t["id"] for t in tasks]
    known = set(ids)
    indeg: dict[str, int] = {tid: 0 for tid in ids}
    adj: dict[str, list[str]] = {tid: [] for tid in ids}
    for t in tasks:
        for dep in t.get("depends_on", []):
            if dep not in known:
                raise ValueError(f"Unknown dependency '{dep}' referenced by '{t['id']}'.")
            adj[dep].append(t["id"])
            indeg[t["id"]] += 1

    ready = sorted(tid for tid, deg in indeg.items() if deg == 0)
    waves: list[list[str]] = []
    flat: list[str] = []
    while ready:
        waves.append(ready)
        flat.extend(ready)
        nxt: list[str] = []
        for u in ready:
            for v in adj[u]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    nxt.append(v)
        ready = sorted(nxt)

    return {"acyclic": len(flat) == len(ids), "waves": waves, "flat_order": flat}


@capability_tool({
    "tool_id": "agents.routing.schema_compat",
    "name": "Tool I/O Schema Compatibility Scorer",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_collaboration",
    "description": "Evaluate whether an upstream tool's output_schema satisfies the required input fields and types of a downstream tool.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["JSON Schema Structural Type Compatibility"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["upstream_output_schema", "downstream_input_schema"],
        "properties": {
            "upstream_output_schema": {"type": "object"},
            "downstream_input_schema": {"type": "object"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["compatible", "compatibility_score", "matched_fields", "missing_required"],
        "properties": {
            "compatible": {"type": "boolean"},
            "compatibility_score": {"type": "number"},
            "matched_fields": {"type": "array", "items": {"type": "string"}},
            "missing_required": {"type": "array", "items": {"type": "string"}},
        },
    },
})
def schema_compat(upstream_output_schema: dict[str, Any], downstream_input_schema: dict[str, Any]) -> dict[str, Any]:
    """Score schema pipe compatibility between producer output and consumer input schemas."""
    up_props = upstream_output_schema.get("properties", {})
    down_props = downstream_input_schema.get("properties", {})
    req = list(downstream_input_schema.get("required", []))

    matched: list[str] = []
    missing_req: list[str] = []
    type_mismatches: list[str] = []
    for k, dspec in down_props.items():
        if k in up_props:
            ut = up_props[k].get("type")
            dt = dspec.get("type")
            if ut is None or dt is None or ut == dt or (dt == "number" and ut == "integer"):
                matched.append(k)
            else:
                type_mismatches.append(f"{k}: {ut} != {dt}")
                if k in req:
                    missing_req.append(k)
        elif k in req:
            missing_req.append(k)

    denom = max(1, len(down_props))
    score = round(len(matched) / denom, 4)
    return {
        "compatible": len(missing_req) == 0 and len(type_mismatches) == 0,
        "compatibility_score": score,
        "matched_fields": sorted(matched),
        "missing_required": sorted(missing_req),
        "type_mismatches": type_mismatches,
    }


@capability_tool({
    "tool_id": "agents.execution.loop_guard",
    "name": "Agent Action Loop & Oscillation Detector",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_memory_exec",
    "description": "Detect repeated identical tool invocations or A-B-A oscillation cycles in recent agent execution traces.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Agent Loop Prevention Guardrails"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["action_history"],
        "properties": {
            "action_history": {"type": "array", "minItems": 1, "items": {"type": "string"}},
            "repeat_threshold": {"type": "integer", "minimum": 2},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["loop_detected", "reason", "max_consecutive_repeats"],
        "properties": {
            "loop_detected": {"type": "boolean"},
            "reason": {"type": "string"},
            "max_consecutive_repeats": {"type": "integer"},
        },
    },
})
def loop_guard(action_history: list[str], repeat_threshold: int = 3) -> dict[str, Any]:
    """Detect degenerate consecutive repeats or alternating 2-cycles in action traces."""
    max_streak = 1
    cur = 1
    for i in range(1, len(action_history)):
        if action_history[i] == action_history[i - 1]:
            cur += 1
            max_streak = max(max_streak, cur)
        else:
            cur = 1

    if max_streak >= repeat_threshold:
        return {
            "loop_detected": True,
            "reason": f"consecutive_repeat>={repeat_threshold}",
            "max_consecutive_repeats": max_streak,
        }

    if len(action_history) >= 4:
        tail = action_history[-4:]
        if tail[0] == tail[2] and tail[1] == tail[3] and tail[0] != tail[1]:
            return {
                "loop_detected": True,
                "reason": "alternating_2_cycle",
                "max_consecutive_repeats": max_streak,
            }

    return {"loop_detected": False, "reason": "none", "max_consecutive_repeats": max_streak}


@capability_tool({
    "tool_id": "agents.memory.watermark_check",
    "name": "Context Window High-Watermark Tracker",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_memory_exec",
    "description": "Compute token saturation across system, tool schemas, memory, and turn history and recommend compaction triggers.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["LLM Context Window Budgeting"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["context_limit", "segment_tokens"],
        "properties": {
            "context_limit": {"type": "integer", "minimum": 256},
            "segment_tokens": {"type": "object"},
            "compaction_ratio": {"type": "number", "minimum": 0.1, "maximum": 0.99},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["used_tokens", "utilization_ratio", "needs_compaction", "largest_segment"],
        "properties": {
            "used_tokens": {"type": "integer"},
            "utilization_ratio": {"type": "number"},
            "needs_compaction": {"type": "boolean"},
            "largest_segment": {"type": "string"},
        },
    },
})
def watermark_check(
    context_limit: int, segment_tokens: dict[str, int], compaction_ratio: float = 0.8
) -> dict[str, Any]:
    """Audit token usage across context segments and check compaction thresholds."""
    if not segment_tokens:
        raise ValueError("segment_tokens must contain at least one named segment.")
    used = sum(max(0, int(v)) for v in segment_tokens.values())
    util = round(used / context_limit, 4)
    largest = max(segment_tokens.items(), key=lambda kv: kv[1])[0]
    return {
        "used_tokens": used,
        "utilization_ratio": util,
        "needs_compaction": util >= compaction_ratio,
        "largest_segment": largest,
        "remaining_tokens": max(0, context_limit - used),
    }


@capability_tool({
    "tool_id": "agents.security.policy_enforce",
    "name": "Agent Capability Policy Gatekeeper",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_construction",
    "description": "Evaluate a proposed tool call's required permissions and security tier against an agent's allowed policy.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Capability-Based Access Control"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["required_permissions", "allowed_permissions"],
        "properties": {
            "required_permissions": {"type": "array", "items": {"type": "string"}},
            "allowed_permissions": {"type": "array", "items": {"type": "string"}},
            "denied_permissions": {"type": "array", "items": {"type": "string"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["permitted", "missing_permissions", "explicitly_denied"],
        "properties": {
            "permitted": {"type": "boolean"},
            "missing_permissions": {"type": "array", "items": {"type": "string"}},
            "explicitly_denied": {"type": "array", "items": {"type": "string"}},
        },
    },
})
def policy_enforce(
    required_permissions: list[str],
    allowed_permissions: list[str],
    denied_permissions: list[str] | None = None,
) -> dict[str, Any]:
    """Enforce deny-first capability permission checks before dispatching an agent tool."""
    allowed = set(allowed_permissions)
    denied = set(denied_permissions or [])
    req = [p for p in required_permissions if p != "none"]
    explicitly_denied = sorted(p for p in req if p in denied)
    missing = sorted(p for p in req if p not in allowed and p not in denied)
    return {
        "permitted": len(explicitly_denied) == 0 and len(missing) == 0,
        "missing_permissions": missing,
        "explicitly_denied": explicitly_denied,
    }


@capability_tool({
    "tool_id": "agents.execution.call_validate",
    "name": "Structured Tool-Call Argument Verifier",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_memory_exec",
    "description": "Validate model-generated JSON tool arguments against a target JSON Schema before runtime execution.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["JSON Schema Tool-Call Guard"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["arguments", "input_schema"],
        "properties": {"arguments": {"type": "object"}, "input_schema": {"type": "object"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["valid", "error_count", "errors"],
        "properties": {
            "valid": {"type": "boolean"},
            "error_count": {"type": "integer"},
            "errors": {"type": "array", "items": {"type": "string"}},
        },
    },
})
def call_validate(arguments: dict[str, Any], input_schema: dict[str, Any]) -> dict[str, Any]:
    """Validate structured tool call arguments against schema constraints."""
    errs = validate_json_schema(arguments, input_schema, "$args")
    return {"valid": len(errs) == 0, "error_count": len(errs), "errors": errs}


@capability_tool({
    "tool_id": "agents.collaboration.handoff_pack",
    "name": "Agent-to-Agent Handoff Packet Builder",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_collaboration",
    "description": "Construct a deterministic structured handoff bundle with goal, constraints, verified artifacts, and open risks.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Multi-Agent Handoff Protocol"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["from_agent", "to_agent", "goal", "completed_steps"],
        "properties": {
            "from_agent": {"type": "string", "minLength": 1},
            "to_agent": {"type": "string", "minLength": 1},
            "goal": {"type": "string", "minLength": 1},
            "completed_steps": {"type": "array", "items": {"type": "string"}},
            "constraints": {"type": "array", "items": {"type": "string"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["packet_version", "from_agent", "to_agent", "summary_lines"],
        "properties": {
            "packet_version": {"type": "string"},
            "from_agent": {"type": "string"},
            "to_agent": {"type": "string"},
            "summary_lines": {"type": "integer"},
        },
    },
})
def handoff_pack(
    from_agent: str,
    to_agent: str,
    goal: str,
    completed_steps: list[str],
    constraints: list[str] | None = None,
) -> dict[str, Any]:
    """Assemble a concise, auditable handoff packet between specialist agents."""
    return {
        "packet_version": "1.0",
        "from_agent": from_agent,
        "to_agent": to_agent,
        "goal": goal,
        "completed_steps": list(completed_steps),
        "constraints": list(constraints or []),
        "summary_lines": 1 + len(completed_steps) + len(constraints or []),
    }


@capability_tool({
    "tool_id": "agents.observability.state_diff",
    "name": "Agent State Snapshot Diff Analyzer",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_memory_exec",
    "description": "Compare two structured agent state dictionaries and emit added, removed, and modified keys.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Deterministic State Snapshot Auditing"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["before_state", "after_state"],
        "properties": {"before_state": {"type": "object"}, "after_state": {"type": "object"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["changed", "added", "removed", "modified"],
        "properties": {
            "changed": {"type": "boolean"},
            "added": {"type": "array", "items": {"type": "string"}},
            "removed": {"type": "array", "items": {"type": "string"}},
            "modified": {"type": "array", "items": {"type": "string"}},
        },
    },
})
def state_diff(before_state: dict[str, Any], after_state: dict[str, Any]) -> dict[str, Any]:
    """Compute structural key-level state transitions between checkpoints."""
    b_keys = set(before_state.keys())
    a_keys = set(after_state.keys())
    added = sorted(a_keys - b_keys)
    removed = sorted(b_keys - a_keys)
    modified = sorted(k for k in (a_keys & b_keys) if before_state[k] != after_state[k])
    return {
        "changed": bool(added or removed or modified),
        "added": added,
        "removed": removed,
        "modified": modified,
    }


@capability_tool({
    "tool_id": "agents.reasoning.critique_parse",
    "name": "Structured Review Critique Issue Extractor",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_reasoning",
    "description": "Parse severity-tagged critique items ([BLOCKER], [WARN], [INFO]) into structured triage counts and pass/fail gates.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Automated Critique Gate Triage"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["review_text"],
        "properties": {"review_text": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["gate_passed", "blockers", "warnings", "infos"],
        "properties": {
            "gate_passed": {"type": "boolean"},
            "blockers": {"type": "array", "items": {"type": "string"}},
            "warnings": {"type": "array", "items": {"type": "string"}},
            "infos": {"type": "array", "items": {"type": "string"}},
        },
    },
})
def critique_parse(review_text: str) -> dict[str, Any]:
    """Extract severity-classified feedback items and compute gate approval status."""
    blockers: list[str] = []
    warnings: list[str] = []
    infos: list[str] = []
    for raw in review_text.splitlines():
        line = raw.strip()
        if not line:
            continue
        upper = line.upper()
        if "[BLOCKER]" in upper or "CRITICAL:" in upper:
            blockers.append(line)
        elif "[WARN]" in upper or "WARNING:" in upper:
            warnings.append(line)
        elif "[INFO]" in upper or line.startswith("-"):
            infos.append(line)
    return {
        "gate_passed": len(blockers) == 0,
        "blockers": blockers,
        "warnings": warnings,
        "infos": infos,
    }


@capability_tool({
    "tool_id": "agents.planning.gap_detect",
    "name": "Capability Coverage Gap Analyzer",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_reasoning",
    "description": "Compare required subtask capabilities against available registered tool tags to identify unmet needs.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Capability Gap Discovery Stage A"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["required_capabilities", "available_capabilities"],
        "properties": {
            "required_capabilities": {"type": "array", "minItems": 1, "items": {"type": "string"}},
            "available_capabilities": {"type": "array", "items": {"type": "string"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["fully_covered", "coverage_ratio", "missing_capabilities"],
        "properties": {
            "fully_covered": {"type": "boolean"},
            "coverage_ratio": {"type": "number"},
            "missing_capabilities": {"type": "array", "items": {"type": "string"}},
        },
    },
})
def gap_detect(required_capabilities: list[str], available_capabilities: list[str]) -> dict[str, Any]:
    """Identify uncovered capability requirements cleanly."""
    req = {c.strip().lower() for c in required_capabilities if c.strip()}
    avail = {c.strip().lower() for c in available_capabilities if c.strip()}
    missing = sorted(req - avail)
    cov = round((len(req) - len(missing)) / max(1, len(req)), 4)
    return {"fully_covered": len(missing) == 0, "coverage_ratio": cov, "missing_capabilities": missing}
