"""Phase 11 expanded verified capabilities for Reasoning & Optimization."""

from __future__ import annotations

import math
from collections import defaultdict, deque
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "reasoning.search_graphs.topological_longest_path_dag",
    "name": "Weighted DAG Exact Longest Critical Path & Predecessor Solver",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "search_graphs",
    "description": "Compute globally longest weighted directed path and path node chain in a DAG via topological DP.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Topological Dynamic Programming Longest DAG Path"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["nodes", "edges"],
        "properties": {"nodes": {"type": "array", "minItems": 2}, "edges": {"type": "array", "minItems": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["max_length", "critical_path", "is_dag"],
        "properties": {"max_length": {"type": "number"}, "critical_path": {"type": "array"}, "is_dag": {"type": "boolean"}},
    },
})
def topological_longest_path_dag(nodes: list[str], edges: list[dict[str, Any]]) -> dict[str, Any]:
    """Solve longest weighted path across all sources in a DAG."""
    n_set = {str(n) for n in nodes}
    indeg = {n: 0 for n in n_set}
    adj: dict[str, list[tuple[str, float]]] = defaultdict(list)
    for e in edges:
        u, v, w = str(e["from"]), str(e["to"]), float(e["weight"])
        if u not in n_set or v not in n_set:
            raise ValueError(f"Unknown edge node in {e!r}")
        adj[u].append((v, w))
        indeg[v] += 1
    q = deque(sorted(n for n, d in indeg.items() if d == 0))
    order: list[str] = []
    while q:
        u = q.popleft()
        order.append(u)
        for v, _ in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    if len(order) != len(n_set):
        return {"max_length": 0.0, "critical_path": [], "is_dag": False}
    dp = {n: 0.0 for n in n_set}
    prev: dict[str, str | None] = {n: None for n in n_set}
    for u in order:
        for v, w in adj[u]:
            if dp[u] + w > dp[v]:
                dp[v] = dp[u] + w
                prev[v] = u
    end = max(order, key=lambda x: dp[x])
    path = []
    cur: str | None = end
    while cur is not None:
        path.append(cur)
        cur = prev[cur]
    path.reverse()
    return {"max_length": round(dp[end], 6), "critical_path": path, "is_dag": True}


@capability_tool({
    "tool_id": "reasoning.constraints_lp.exact_cover_backtrack_solve",
    "name": "Bounded Universe Exact-Cover Disjoint Subset Solver",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "constraints_lp",
    "description": "Find an exact disjoint collection of named candidate subsets covering every universe element cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Karp Exact Cover NP-Complete Combinatorial Search"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["universe", "subsets"],
        "properties": {"universe": {"type": "array", "minItems": 1}, "subsets": {"type": "object", "minProperties": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["solvable", "selected_subsets"],
        "properties": {"solvable": {"type": "boolean"}, "selected_subsets": {"type": "array"}},
    },
})
def exact_cover_backtrack_solve(universe: list[str], subsets: dict[str, list[str]]) -> dict[str, Any]:
    """Solve small Exact Cover problem using MRV-column backtracking."""
    u_set = set(str(x) for x in universe)
    if not u_set or not subsets:
        raise ValueError("universe and subsets must be non-empty.")
    clean_sets = {str(k): set(str(x) for x in v) & u_set for k, v in subsets.items()}

    def _search(rem: set[str], chosen: list[str]) -> list[str] | None:
        if not rem:
            return chosen
        target = min(rem, key=lambda el: sum(1 for s in clean_sets.values() if el in s and s <= rem))
        for name, s in clean_sets.items():
            if target in s and s <= rem:
                res = _search(rem - s, chosen + [name])
                if res is not None:
                    return res
        return None

    sol = _search(u_set, [])
    return {"solvable": sol is not None, "selected_subsets": sorted(sol) if sol else []}


@capability_tool({
    "tool_id": "reasoning.probabilistic_decision.kelly_criterion_fraction",
    "name": "Kelly & Half-Kelly Fractional Wager Capital Allocation Solver",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "probabilistic_decision",
    "description": "Compute Kelly growth-optimal allocation fraction, half-Kelly fraction, and geometric expected edge per bet.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Kelly (1956) A New Interpretation of Information Rate"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["win_prob", "net_odds"],
        "properties": {"win_prob": {"type": "number", "exclusiveMinimum": 0, "exclusiveMaximum": 1}, "net_odds": {"type": "number", "exclusiveMinimum": 0}},
    },
    "output_schema": {
        "type": "object",
        "required": ["full_kelly_fraction", "half_kelly_fraction", "positive_expectation"],
        "properties": {"full_kelly_fraction": {"type": "number"}, "half_kelly_fraction": {"type": "number"}, "positive_expectation": {"type": "boolean"}},
    },
})
def kelly_criterion_fraction(win_prob: float, net_odds: float) -> dict[str, Any]:
    """Compute Kelly capital allocation fraction f* = (p*b - q) / b."""
    q = 1.0 - win_prob
    raw_f = (win_prob * net_odds - q) / net_odds
    clamped = max(0.0, raw_f)
    return {
        "full_kelly_fraction": round(clamped, 5),
        "half_kelly_fraction": round(0.5 * clamped, 5),
        "positive_expectation": raw_f > 0.0,
    }


@capability_tool({
    "tool_id": "reasoning.search_graphs.minimum_vertex_cover_tree_dp",
    "name": "Exact Linear-Time Tree Minimum Vertex Cover DP Solver",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "search_graphs",
    "description": "Solve exact Minimum Vertex Cover size and optimal vertex cover set on a rooted tree graph via DP.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Tree Dynamic Programming Minimum Vertex Cover"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["nodes", "edges"],
        "properties": {"nodes": {"type": "array", "minItems": 2}, "edges": {"type": "array", "minItems": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["min_cover_size", "cover_nodes"],
        "properties": {"min_cover_size": {"type": "integer"}, "cover_nodes": {"type": "array"}},
    },
})
def minimum_vertex_cover_tree_dp(nodes: list[str], edges: list[list[str]]) -> dict[str, Any]:
    """Compute exact Minimum Vertex Cover on a tree via O(V) DP."""
    if len(edges) != len(nodes) - 1:
        raise ValueError("Tree must satisfy |E| = |V| - 1.")
    adj: dict[str, list[str]] = {str(n): [] for n in nodes}
    for u, v in edges:
        us, vs = str(u), str(v)
        if us not in adj or vs not in adj:
            raise ValueError("Unknown edge vertex.")
        adj[us].append(vs)
        adj[vs].append(us)
    root = str(nodes[0])
    parent: dict[str, str | None] = {root: None}
    order = [root]
    q = deque([root])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v not in parent:
                parent[v] = u
                order.append(v)
                q.append(v)
    if len(order) != len(nodes):
        raise ValueError("Graph is disconnected, not a single tree.")
    dp0: dict[str, int] = {}
    dp1: dict[str, int] = {}
    children = {str(n): [v for v in adj[str(n)] if parent[v] == str(n)] for n in nodes}
    for u in reversed(order):
        dp0[u] = sum(dp1[v] for v in children[u])
        dp1[u] = 1 + sum(min(dp0[v], dp1[v]) for v in children[u])
    chosen: list[str] = []

    def _reconstruct(u: str, must_take: bool) -> None:
        take = must_take or (dp1[u] <= dp0[u])
        if take:
            chosen.append(u)
            for v in children[u]:
                _reconstruct(v, False)
        else:
            for v in children[u]:
                _reconstruct(v, True)

    _reconstruct(root, dp1[root] <= dp0[root])
    return {"min_cover_size": min(dp0[root], dp1[root]), "cover_nodes": sorted(chosen)}


@capability_tool({
    "tool_id": "reasoning.constraints_lp.interval_scheduling_max_weight_count",
    "name": "Maximum-Cardinality Disjoint Interval Schedule & Utilization",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "constraints_lp",
    "description": "Select maximum non-overlapping tasks via earliest-finish greedy theorem and compute busy window utilization %.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Kleinberg & Tardos Earliest-Finish Interval Scheduling"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["intervals"],
        "properties": {"intervals": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["id", "start", "end"]}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["selected_ids", "count", "utilization_pct"],
        "properties": {"selected_ids": {"type": "array"}, "count": {"type": "integer"}, "utilization_pct": {"type": "number"}},
    },
})
def interval_scheduling_max_weight_count(intervals: list[dict[str, Any]]) -> dict[str, Any]:
    """Select max disjoint intervals using Earliest-Finish-Time greedy proof."""
    items = [(str(it["id"]), float(it["start"]), float(it["end"])) for it in intervals]
    if any(end <= start for _, start, end in items):
        raise ValueError("Each interval must satisfy end > start.")
    items.sort(key=lambda x: (x[2], x[1]))
    chosen = []
    cur_end = -math.inf
    busy = 0.0
    for iid, s, e in items:
        if s >= cur_end:
            chosen.append(iid)
            cur_end = e
            busy += (e - s)
    span = max(e for _, _, e in items) - min(s for _, s, _ in items)
    return {"selected_ids": chosen, "count": len(chosen), "utilization_pct": round((busy / span) * 100.0, 2)}
