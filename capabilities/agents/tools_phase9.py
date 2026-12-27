"""Phase 9 expanded verified capabilities for AI Agent Development."""

from __future__ import annotations

from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "agents.agent_construction.schema_required_field_lint",
    "name": "Agent Tool JSON-Schema Required-Property Consistency Linter",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_construction",
    "description": "Verify agent tool calling schemas declare every 'required' field inside 'properties' with explicit type.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["OpenAI / Anthropic Structured Function Calling Schema Hygiene"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["tool_schema"],
        "properties": {"tool_schema": {"type": "object"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["missing_definitions", "untyped_properties", "valid"],
        "properties": {"missing_definitions": {"type": "array"}, "untyped_properties": {"type": "array"}, "valid": {"type": "boolean"}},
    },
})
def schema_required_field_lint(tool_schema: dict[str, Any]) -> dict[str, Any]:
    """Audit tool input_schema consistency for reliable agent function calling."""
    if not tool_schema:
        raise ValueError("tool_schema must not be empty.")
    req = tool_schema.get("required", [])
    props = tool_schema.get("properties", {})
    missing = [r for r in req if r not in props]
    untyped = [k for k, v in props.items() if isinstance(v, dict) and "type" not in v and "anyOf" not in v and "oneOf" not in v]
    return {"missing_definitions": missing, "untyped_properties": untyped, "valid": not missing and not untyped}


@capability_tool({
    "tool_id": "agents.agent_reasoning.subgoal_dependency_closure",
    "name": "Task DAG Subgoal Transitive Prerequisite Closure Extractor",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_reasoning",
    "description": "Compute minimal ancestor subgraph prerequisites needed to achieve a specific target subgoal cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Backwards-Chained Task Subgraph Prerequisite Pruning"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["target_goal", "dependencies"],
        "properties": {"target_goal": {"type": "string", "minLength": 1}, "dependencies": {"type": "object"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["prerequisites", "closure_size"],
        "properties": {"prerequisites": {"type": "array"}, "closure_size": {"type": "integer"}},
    },
})
def subgoal_dependency_closure(target_goal: str, dependencies: dict[str, list[str]]) -> dict[str, Any]:
    """Extract transitive prerequisite closure required by target_goal."""
    if target_goal not in dependencies:
        raise ValueError(f"Unknown target_goal '{target_goal}'.")
    seen: set[str] = set()
    stack = list(dependencies.get(target_goal, []))
    while stack:
        cur = stack.pop()
        if cur in seen or cur == target_goal:
            continue
        seen.add(cur)
        stack.extend(dependencies.get(cur, []))
    ordered = sorted(seen)
    return {"prerequisites": ordered, "closure_size": len(ordered)}


@capability_tool({
    "tool_id": "agents.agent_collaboration.critic_severity_triage",
    "name": "Multi-Critic Agent Review Severity & Merge-Gate Aggregator",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_collaboration",
    "description": "Aggregate reviewer agent findings into blocker/warning/info tallies deciding automated merge approval.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Multi-Agent Verification Gate Severity Triage"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["findings"],
        "properties": {"findings": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["severity", "message"]}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["blocker_count", "warning_count", "approved"],
        "properties": {"blocker_count": {"type": "integer"}, "warning_count": {"type": "integer"}, "approved": {"type": "boolean"}},
    },
})
def critic_severity_triage(findings: list[dict[str, str]]) -> dict[str, Any]:
    """Triage critic review comments into deterministic approval decision."""
    if not isinstance(findings, list):
        raise ValueError("findings must be a list.")
    blk = sum(1 for f in findings if str(f["severity"]).lower() in ("blocker", "critical", "high"))
    warn = sum(1 for f in findings if str(f["severity"]).lower() in ("warning", "medium"))
    return {"blocker_count": blk, "warning_count": warn, "approved": blk == 0}


@capability_tool({
    "tool_id": "agents.agent_memory_exec.semantic_chunk_overlap_slice",
    "name": "Word-Bounded Sliding-Window Context Chunk Slicer",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_memory_exec",
    "description": "Split document prose into word-bounded overlapping RAG/memory chunks parametrized by chunk_words and overlap_words.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Overlapping Fixed-Stride Word Chunking for RAG Memory"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text", "chunk_words", "overlap_words"],
        "properties": {
            "text": {"type": "string", "minLength": 5},
            "chunk_words": {"type": "integer", "minimum": 3},
            "overlap_words": {"type": "integer", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["chunks", "chunk_count"],
        "properties": {"chunks": {"type": "array"}, "chunk_count": {"type": "integer"}},
    },
})
def semantic_chunk_overlap_slice(text: str, chunk_words: int, overlap_words: int) -> dict[str, Any]:
    """Produce overlapping fixed-stride memory/RAG text chunks."""
    if overlap_words >= chunk_words:
        raise ValueError("overlap_words must be strictly less than chunk_words.")
    words = text.split()
    if not words:
        raise ValueError("text contains no whitespace-separated words.")
    stride = chunk_words - overlap_words
    chunks: list[str] = []
    i = 0
    while i < len(words):
        chunks.append(" ".join(words[i : i + chunk_words]))
        if i + chunk_words >= len(words):
            break
        i += stride
    return {"chunks": chunks, "chunk_count": len(chunks)}


@capability_tool({
    "tool_id": "agents.agent_reasoning.retry_budget_escalation",
    "name": "Agent Tool Failure Streak Escalation Policy Advisor",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_reasoning",
    "description": "Decide between 'retry_same', 'switch_fallback', or 'escalate_human' given consecutive errors, fallbacks left, and budget.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Bounded Agent Self-Correction Escalation State Machine"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["consecutive_failures", "max_retries", "fallbacks_remaining"],
        "properties": {
            "consecutive_failures": {"type": "integer", "minimum": 0},
            "max_retries": {"type": "integer", "minimum": 1},
            "fallbacks_remaining": {"type": "integer", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["action", "should_halt_tool"],
        "properties": {"action": {"type": "string"}, "should_halt_tool": {"type": "boolean"}},
    },
})
def retry_budget_escalation(
    consecutive_failures: int, max_retries: int, fallbacks_remaining: int
) -> dict[str, Any]:
    """Determine bounded recovery action after agent tool failure streaks."""
    if consecutive_failures < max_retries:
        return {"action": "retry_same", "should_halt_tool": False}
    if fallbacks_remaining > 0:
        return {"action": "switch_fallback", "should_halt_tool": False}
    return {"action": "escalate_human", "should_halt_tool": True}
