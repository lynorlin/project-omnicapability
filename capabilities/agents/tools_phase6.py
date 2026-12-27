"""Phase 6 expanded verified capabilities for AI Agent Development."""

from __future__ import annotations

import ipaddress
from typing import Any
from urllib.parse import urlparse

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "agents.planning.precondition_sim",
    "name": "STRIPS Symbolic Action Plan Precondition Simulator",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_reasoning",
    "description": "Simulate a symbolic plan sequence checking action preconditions ('requires') and applying adds/deletes state transitions.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Fikes & Nilsson STRIPS Symbolic Planning Semantics"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["initial_facts", "goal_facts", "actions"],
        "properties": {
            "initial_facts": {"type": "array", "items": {"type": "string"}},
            "goal_facts": {"type": "array", "minItems": 1, "items": {"type": "string"}},
            "actions": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["name"]}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["executable", "goal_reached", "final_facts"],
        "properties": {"executable": {"type": "boolean"}, "goal_reached": {"type": "boolean"}, "final_facts": {"type": "array"}},
    },
})
def precondition_sim(
    initial_facts: list[str], goal_facts: list[str], actions: list[dict[str, Any]]
) -> dict[str, Any]:
    """Verify STRIPS action plan precondition feasibility and goal achievement."""
    state = set(initial_facts)
    for act in actions:
        req = set(act.get("requires", []))
        if not req.issubset(state):
            return {
                "executable": False,
                "goal_reached": False,
                "final_facts": sorted(state),
                "failed_action": act["name"],
                "missing_preconditions": sorted(req - state),
            }
        state -= set(act.get("deletes", []))
        state |= set(act.get("adds", []))
    return {
        "executable": True,
        "goal_reached": set(goal_facts).issubset(state),
        "final_facts": sorted(state),
    }


@capability_tool({
    "tool_id": "agents.collaboration.contract_net_bid",
    "name": "Contract-Net Multi-Agent Bid Ranker",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_collaboration",
    "description": "Score and award task contracts among bidding specialist agents by capability match, inverse cost, and ETA.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Smith (1980) Contract Net Protocol Bid Evaluation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["bids"],
        "properties": {
            "bids": {
                "type": "array",
                "minItems": 1,
                "items": {"type": "object", "required": ["agent_id", "capability_score", "cost", "eta_seconds"]},
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["winner_agent", "ranked_bids"],
        "properties": {"winner_agent": {"type": "string"}, "ranked_bids": {"type": "array"}},
    },
})
def contract_net_bid(bids: list[dict[str, Any]]) -> dict[str, Any]:
    """Select optimal contractor agent cleanly via weighted multi-criteria score."""
    scored = []
    for b in bids:
        cap = float(b["capability_score"])
        cost_pen = 1.0 / (1.0 + max(0.0, float(b["cost"])))
        eta_pen = 1.0 / (1.0 + max(0.0, float(b["eta_seconds"]) / 60.0))
        tot = round(0.60 * cap + 0.25 * cost_pen + 0.15 * eta_pen, 5)
        scored.append({"agent_id": str(b["agent_id"]), "utility": tot})
    scored.sort(key=lambda x: x["utility"], reverse=True)
    return {"winner_agent": scored[0]["agent_id"], "ranked_bids": scored}


@capability_tool({
    "tool_id": "agents.security.url_allowlist_guard",
    "name": "Agent Outbound URL Allowlist & Spoof Guard",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_construction",
    "description": "Validate agent fetch URLs against explicit hostname allowlists while blocking userinfo@ spoofing and private IPs.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Agent SSRF & Open-Redirect Egress Allowlist"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["url", "allowed_hosts"],
        "properties": {"url": {"type": "string", "minLength": 8}, "allowed_hosts": {"type": "array", "minItems": 1, "items": {"type": "string"}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["allowed", "hostname", "reason"],
        "properties": {"allowed": {"type": "boolean"}, "hostname": {"type": "string"}, "reason": {"type": "string"}},
    },
})
def url_allowlist_guard(url: str, allowed_hosts: list[str]) -> dict[str, Any]:
    """Validate URL egress strictly against host allowlist and SSRF protections."""
    parsed = urlparse(url.strip())
    host = (parsed.hostname or "").lower()
    if parsed.scheme != "https":
        return {"allowed": False, "hostname": host, "reason": "Only HTTPS URLs permitted."}
    if parsed.username or parsed.password:
        return {"allowed": False, "hostname": host, "reason": "Embedded credentials/userinfo rejected."}
    try:
        ip = ipaddress.ip_address(host)
        if ip.is_private or ip.is_loopback or ip.is_link_local:
            return {"allowed": False, "hostname": host, "reason": "Private or loopback IP blocked."}
    except ValueError:
        pass
    ok = host in {h.lower() for h in allowed_hosts}
    return {"allowed": ok, "hostname": host, "reason": "allowlisted" if ok else "host_not_in_allowlist"}


@capability_tool({
    "tool_id": "agents.observability.cost_budget_rollout",
    "name": "Multi-Step Agent Token Spend & Budget Ceiling Tracker",
    "version": "1.0.0",
    "category": "agents",
    "subcategory": "agent_memory_exec",
    "description": "Compute itemized prompt + completion token spend across mixed local/commercial calls and check budget cap.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Transparent LLM Token Accounting"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["calls", "budget_usd"],
        "properties": {
            "calls": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["in_tokens", "out_tokens", "in_per_1m", "out_per_1m"]}},
            "budget_usd": {"type": "number", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["total_cost_usd", "within_budget", "total_tokens"],
        "properties": {"total_cost_usd": {"type": "number"}, "within_budget": {"type": "boolean"}, "total_tokens": {"type": "integer"}},
    },
})
def cost_budget_rollout(calls: list[dict[str, Any]], budget_usd: float) -> dict[str, Any]:
    """Sum token counts and exact USD spend against budget cap."""
    cost = 0.0
    toks = 0
    for c in calls:
        it, ot = int(c["in_tokens"]), int(c["out_tokens"])
        toks += it + ot
        cost += (it / 1_000_000.0) * float(c["in_per_1m"]) + (ot / 1_000_000.0) * float(c["out_per_1m"])
    return {"total_cost_usd": round(cost, 6), "within_budget": cost <= budget_usd, "total_tokens": toks}
