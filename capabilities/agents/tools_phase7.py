"""Phase 7 expanded verified capabilities for AI Agent Development."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "agents.planning.dag_ready_frontier",
    "name": "Plan DAG Executable Ready-Frontier Selector",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_reasoning",
    "description": "Given agent plan steps, dependencies, and completed step IDs, compute next parallelizable frontier steps.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["DAG Frontier Execution Readiness Solver"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["steps", "completed_ids"],
        "properties": {
            "steps": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["id"]}},
            "completed_ids": {"type": "array", "items": {"type": "string"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["ready_ids", "remaining_count", "all_done"],
        "properties": {"ready_ids": {"type": "array"}, "remaining_count": {"type": "integer"}, "all_done": {"type": "boolean"}},
    },
})
def dag_ready_frontier(steps: list[dict[str, Any]], completed_ids: list[str]) -> dict[str, Any]:
    """Identify unblocked agent plan steps whose prerequisites are satisfied."""
    done = set(completed_ids)
    ready: list[str] = []
    rem = 0
    for st in steps:
        sid = str(st["id"])
        if sid in done:
            continue
        rem += 1
        deps = set(str(d) for d in st.get("depends_on", []))
        if deps.issubset(done):
            ready.append(sid)
    return {"ready_ids": ready, "remaining_count": rem, "all_done": rem == 0}


@capability_tool({
    "tool_id": "agents.memory.token_lru_evict",
    "name": "Agent Context Budget Priority-LRU Memory Evictor",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_memory_exec",
    "description": "Select memory items to retain within a strict max token ceiling prioritizing pinned entries and higher priority/recency.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Priority-Protected Context Window Eviction"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["items", "max_tokens"],
        "properties": {
            "items": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["id", "tokens"]}},
            "max_tokens": {"type": "integer", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["kept_ids", "evicted_ids", "used_tokens"],
        "properties": {"kept_ids": {"type": "array"}, "evicted_ids": {"type": "array"}, "used_tokens": {"type": "integer"}},
    },
})
def token_lru_evict(items: list[dict[str, Any]], max_tokens: int) -> dict[str, Any]:
    """Evict non-pinned items cleanly to obey strict token window limits."""
    ordered = sorted(
        items,
        key=lambda x: (1 if x.get("pinned") else 0, float(x.get("priority", 0.5)), int(x.get("recency_rank", 0))),
        reverse=True,
    )
    used = 0
    kept: list[str] = []
    evicted: list[str] = []
    for it in ordered:
        tk = int(it["tokens"])
        if used + tk <= max_tokens:
            used += tk
            kept.append(str(it["id"]))
        else:
            evicted.append(str(it["id"]))
    return {"kept_ids": kept, "evicted_ids": evicted, "used_tokens": used}


@capability_tool({
    "tool_id": "agents.security.tool_arg_path_jail",
    "name": "Agent Tool Argument Path Traversal & Null-Byte Jail",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_construction",
    "description": "Verify candidate file path tool arguments stay strictly confined inside an authorized workspace root without traversal.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Canonical Workspace Path Confinement Guard"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["workspace_root", "candidate_path"],
        "properties": {"workspace_root": {"type": "string", "minLength": 1}, "candidate_path": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["allowed", "resolved_path", "reason"],
        "properties": {"allowed": {"type": "boolean"}, "resolved_path": {"type": ["string", "null"]}, "reason": {"type": "string"}},
    },
})
def tool_arg_path_jail(workspace_root: str, candidate_path: str) -> dict[str, Any]:
    """Ensure tool path parameter cannot escape workspace sandbox."""
    if not workspace_root.strip() or not candidate_path.strip():
        return {"allowed": False, "resolved_path": None, "reason": "Empty or blank path rejected"}
    if "\x00" in candidate_path:
        return {"allowed": False, "resolved_path": None, "reason": "Null byte rejected"}
    root = Path(workspace_root).resolve()
    cand = Path(candidate_path)
    target = cand.resolve() if cand.is_absolute() else (root / cand).resolve()
    try:
        target.relative_to(root)
        return {"allowed": True, "resolved_path": str(target), "reason": "confined"}
    except ValueError:
        return {"allowed": False, "resolved_path": None, "reason": "Escapes workspace root"}


@capability_tool({
    "tool_id": "agents.collaboration.round_robin_load_balance",
    "name": "Capacity-Bounded Worker Agent Least-Loaded Assigner",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_collaboration",
    "description": "Assign pending tasks greedily to available agents sorted by lowest current load respecting max slot limits.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Least-Loaded Worker Pool Dispatching"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["agents", "task_ids"],
        "properties": {
            "agents": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["agent_id", "active", "max_slots"]}},
            "task_ids": {"type": "array", "minItems": 1, "items": {"type": "string"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["assignments", "unassigned_tasks"],
        "properties": {"assignments": {"type": "array"}, "unassigned_tasks": {"type": "array"}},
    },
})
def round_robin_load_balance(agents: list[dict[str, Any]], task_ids: list[str]) -> dict[str, Any]:
    """Balance tasks cleanly across multi-agent worker pools."""
    pool = [{"agent_id": str(a["agent_id"]), "active": int(a["active"]), "max": int(a["max_slots"])} for a in agents]
    assigns = []
    unassigned: list[str] = []
    for tid in task_ids:
        avail = [a for a in pool if a["active"] < a["max"]]
        if not avail:
            unassigned.append(tid)
            continue
        chosen = min(avail, key=lambda x: (x["active"], x["agent_id"]))
        chosen["active"] += 1
        assigns.append({"task_id": tid, "agent_id": chosen["agent_id"]})
    return {"assignments": assigns, "unassigned_tasks": unassigned}
