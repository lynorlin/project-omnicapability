"""Phase 9 expanded verified capabilities for Reasoning & Optimization."""

from __future__ import annotations

from collections import deque
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "reasoning.search_graphs.edit_distance_similarity",
    "name": "Normalized Levenshtein Similarity & Common Prefix Scorer",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "search_graphs",
    "description": "Compute normalized edit similarity in [0, 1] and shared prefix length cleanly between two strings.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Normalized Levenshtein String Similarity Ratio"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["str_a", "str_b"],
        "properties": {"str_a": {"type": "string", "minLength": 1}, "str_b": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["similarity", "edit_distance", "common_prefix_len"],
        "properties": {"similarity": {"type": "number"}, "edit_distance": {"type": "integer"}, "common_prefix_len": {"type": "integer"}},
    },
})
def edit_distance_similarity(str_a: str, str_b: str) -> dict[str, Any]:
    """Compute exact normalized edit similarity and common prefix length."""
    n, m = len(str_a), len(str_b)
    dp = list(range(m + 1))
    for i in range(1, n + 1):
        prev, dp[0] = dp[0], i
        for j in range(1, m + 1):
            cur = dp[j]
            dp[j] = prev if str_a[i - 1] == str_b[j - 1] else 1 + min(dp[j], dp[j - 1], prev)
            prev = cur
    dist = dp[m]
    pref = 0
    while pref < min(n, m) and str_a[pref] == str_b[pref]:
        pref += 1
    sim = 1.0 - (dist / max(n, m))
    return {"similarity": round(sim, 4), "edit_distance": dist, "common_prefix_len": pref}


@capability_tool({
    "tool_id": "reasoning.constraints_lp.graph_2color_bipartite",
    "name": "BFS Undirected Graph 2-Colorability & Bipartite Partition Solver",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "constraints_lp",
    "description": "Test whether an undirected graph is bipartite (2-colorable) returning explicit disjoint node halves cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["BFS Bipartite 2-Coloring Verification"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["nodes", "edges"],
        "properties": {"nodes": {"type": "array", "minItems": 2}, "edges": {"type": "array"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["is_bipartite", "side_a", "side_b"],
        "properties": {"is_bipartite": {"type": "boolean"}, "side_a": {"type": "array"}, "side_b": {"type": "array"}},
    },
})
def graph_2color_bipartite(nodes: list[str], edges: list[list[str]]) -> dict[str, Any]:
    """Partition bipartite undirected graphs via 2-color BFS cleanly."""
    adj: dict[str, list[str]] = {n: [] for n in nodes}
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    color: dict[str, int] = {}
    for start in nodes:
        if start in color:
            continue
        color[start] = 0
        q: deque[str] = deque([start])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if v not in color:
                    color[v] = 1 - color[u]
                    q.append(v)
                elif color[v] == color[u]:
                    return {"is_bipartite": False, "side_a": [], "side_b": []}
    return {
        "is_bipartite": True,
        "side_a": sorted(n for n, c in color.items() if c == 0),
        "side_b": sorted(n for n, c in color.items() if c == 1),
    }


@capability_tool({
    "tool_id": "reasoning.probabilistic_decision.expected_value_perfect_info",
    "name": "Decision Theory Expected Value of Perfect Information (EVPI)",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "probabilistic_decision",
    "description": "Compute Expected Monetary Value (EMV) best action vs Expected Value under Certainty returning exact EVPI ceiling.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Raiffa & Schlaifer Expected Value of Perfect Information"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["state_probs", "action_payoffs"],
        "properties": {
            "state_probs": {"type": "array", "minItems": 2, "items": {"type": "number", "minimum": 0}},
            "action_payoffs": {"type": "object", "minProperties": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["best_action", "best_emv", "evpi"],
        "properties": {"best_action": {"type": "string"}, "best_emv": {"type": "number"}, "evpi": {"type": "number"}},
    },
})
def expected_value_perfect_info(state_probs: list[float], action_payoffs: dict[str, list[float]]) -> dict[str, Any]:
    """Calculate EMV decision optimum and EVPI value ceiling cleanly."""
    if not action_payoffs or abs(sum(state_probs) - 1.0) > 1e-4:
        raise ValueError("Probabilities must sum to 1.0 and action_payoffs must not be empty.")
    emvs = {act: sum(p * val for p, val in zip(state_probs, vals)) for act, vals in action_payoffs.items()}
    best_act, best_emv = max(emvs.items(), key=lambda kv: kv[1])
    ev_cert = sum(state_probs[j] * max(vals[j] for vals in action_payoffs.values()) for j in range(len(state_probs)))
    return {"best_action": best_act, "best_emv": round(best_emv, 4), "evpi": round(max(0.0, ev_cert - best_emv), 4)}


@capability_tool({
    "tool_id": "reasoning.search_graphs.kahns_unique_toposort_check",
    "name": "DAG Unique Topological Order (Hamiltonian Path) Verifier",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "search_graphs",
    "description": "Verify whether a directed acyclic graph admits a unique topological ordering cleanly via Kahn queue cardinality.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Kahn Unique Topological Order Queue-Size Invariant"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["nodes", "edges"],
        "properties": {"nodes": {"type": "array", "minItems": 1}, "edges": {"type": "array"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["unique_order", "is_dag", "order"],
        "properties": {"unique_order": {"type": "boolean"}, "is_dag": {"type": "boolean"}, "order": {"type": "array"}},
    },
})
def kahns_unique_toposort_check(nodes: list[str], edges: list[list[str]]) -> dict[str, Any]:
    """Check whether a DAG enforces a unique linear execution order."""
    adj: dict[str, list[str]] = {n: [] for n in nodes}
    indeg: dict[str, int] = {n: 0 for n in nodes}
    for u, v in edges:
        adj[u].append(v)
        indeg[v] += 1
    q = deque([n for n, d in indeg.items() if d == 0])
    unique = True
    order: list[str] = []
    while q:
        if len(q) > 1:
            unique = False
        u = q.popleft()
        order.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    is_dag = len(order) == len(nodes)
    return {"unique_order": is_dag and unique, "is_dag": is_dag, "order": order}


@capability_tool({
    "tool_id": "reasoning.constraints_lp.interval_overlap_merge",
    "name": "Closed Interval Sweep-Line Disjoint Union Merger",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "constraints_lp",
    "description": "Merge overlapping [start, end] numeric intervals cleanly into sorted minimal disjoint span segments.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Sweep-Line Disjoint Interval Union"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["intervals"],
        "properties": {"intervals": {"type": "array", "minItems": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["merged_intervals", "total_span"],
        "properties": {"merged_intervals": {"type": "array"}, "total_span": {"type": "number"}},
    },
})
def interval_overlap_merge(intervals: list[list[float]]) -> dict[str, Any]:
    """Merge overlapping [start, end] spans cleanly via sweep line."""
    s = sorted((float(iv[0]), float(iv[1])) for iv in intervals)
    for st, en in s:
        if en < st:
            raise ValueError("Interval end must be >= start.")
    merged: list[list[float]] = [[s[0][0], s[0][1]]]
    for st, en in s[1:]:
        if st <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], en)
        else:
            merged.append([st, en])
    span = sum(m[1] - m[0] for m in merged)
    return {"merged_intervals": merged, "total_span": round(span, 5)}
