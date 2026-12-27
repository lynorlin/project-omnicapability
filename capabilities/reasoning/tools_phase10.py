"""Phase 10 expanded verified capabilities for Reasoning & Optimization."""

from __future__ import annotations

import heapq
import math
from collections import defaultdict
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "reasoning.search_graphs.dijkstra_shortest_path",
    "name": "Weighted Directed Graph Dijkstra Shortest-Path Solver",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "search_graphs",
    "description": "Compute shortest non-negative weighted path and total cost from source to target node.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Dijkstra (1959) Single-Source Shortest Path"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["edges", "source", "target"],
        "properties": {
            "edges": {"type": "array", "minItems": 1},
            "source": {"type": "string", "minLength": 1},
            "target": {"type": "string", "minLength": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["reachable", "total_cost", "path"],
        "properties": {"reachable": {"type": "boolean"}, "total_cost": {"type": "number"}, "path": {"type": "array"}},
    },
})
def dijkstra_shortest_path(edges: list[dict[str, Any]], source: str, target: str) -> dict[str, Any]:
    """Find minimum-weight path via priority-queue Dijkstra."""
    src, dst = source.strip(), target.strip()
    if not src or not dst:
        raise ValueError("source and target must not be blank.")
    adj: dict[str, list[tuple[str, float]]] = defaultdict(list)
    for e in edges:
        if not isinstance(e, dict) or not {"from", "to", "weight"} <= e.keys():
            raise ValueError("Each edge requires from, to, weight.")
        w = float(e["weight"])
        if w < 0:
            raise ValueError("Dijkstra requires non-negative edge weights.")
        adj[str(e["from"])].append((str(e["to"]), w))
    dist: dict[str, float] = {src: 0.0}
    prev: dict[str, str] = {}
    pq: list[tuple[float, str]] = [(0.0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist.get(u, math.inf):
            continue
        if u == dst:
            break
        for v, w in adj[u]:
            nd = d + w
            if nd < dist.get(v, math.inf):
                dist[v] = nd
                prev[v] = u
                heapq.heappush(pq, (nd, v))
    if dst not in dist:
        return {"reachable": False, "total_cost": -1.0, "path": []}
    path = []
    cur: str | None = dst
    while cur is not None:
        path.append(cur)
        cur = prev.get(cur)
    path.reverse()
    return {"reachable": True, "total_cost": round(dist[dst], 6), "path": path}


@capability_tool({
    "tool_id": "reasoning.constraints_lp.knapsack_zero_one_dp",
    "name": "Exact 0/1 Knapsack Dynamic Programming Optimizer",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "constraints_lp",
    "description": "Solve integer-weight 0/1 knapsack maximization exactly via dynamic programming with item reconstruction.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["0/1 Knapsack Combinatorial Optimization"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["items", "capacity"],
        "properties": {"items": {"type": "array", "minItems": 1}, "capacity": {"type": "integer", "minimum": 1, "maximum": 5000}},
    },
    "output_schema": {
        "type": "object",
        "required": ["max_value", "total_weight", "selected_names"],
        "properties": {"max_value": {"type": "number"}, "total_weight": {"type": "integer"}, "selected_names": {"type": "array"}},
    },
})
def knapsack_zero_one_dp(items: list[dict[str, Any]], capacity: int) -> dict[str, Any]:
    """Solve exact 0/1 knapsack via 2D DP table."""
    if not items:
        raise ValueError("items must be non-empty.")
    parsed = []
    for it in items:
        if not isinstance(it, dict) or not {"name", "weight", "value"} <= it.keys():
            raise ValueError("Each item requires name, weight, value.")
        w = int(it["weight"])
        v = float(it["value"])
        if w <= 0 or v < 0:
            raise ValueError("Item weight must be > 0 and value >= 0.")
        parsed.append((str(it["name"]), w, v))
    n = len(parsed)
    dp = [[0.0] * (capacity + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        _, w, v = parsed[i - 1]
        for c in range(capacity + 1):
            dp[i][c] = dp[i - 1][c]
            if w <= c:
                dp[i][c] = max(dp[i][c], dp[i - 1][c - w] + v)
    selected: list[str] = []
    c = capacity
    used_w = 0
    for i in range(n, 0, -1):
        if dp[i][c] != dp[i - 1][c]:
            name, w, _ = parsed[i - 1]
            selected.append(name)
            c -= w
            used_w += w
    selected.reverse()
    return {"max_value": round(dp[n][capacity], 4), "total_weight": used_w, "selected_names": selected}


@capability_tool({
    "tool_id": "reasoning.probabilistic_decision.entropy_conditional_mi",
    "name": "Discrete Joint Distribution Entropy & Mutual Information",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "probabilistic_decision",
    "description": "Compute Shannon entropy H(X), H(Y), joint entropy H(X,Y), and mutual information I(X;Y) in bits.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Shannon Information Theory (1948)"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["joint_matrix"],
        "properties": {"joint_matrix": {"type": "array", "minItems": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["h_x_bits", "h_y_bits", "mutual_information_bits"],
        "properties": {"h_x_bits": {"type": "number"}, "h_y_bits": {"type": "number"}, "mutual_information_bits": {"type": "number"}},
    },
})
def entropy_conditional_mi(joint_matrix: list[list[float]]) -> dict[str, Any]:
    """Compute exact Shannon entropies and mutual information from a 2D probability table."""
    if not joint_matrix or not joint_matrix[0]:
        raise ValueError("joint_matrix must be non-empty 2D array.")
    total = sum(float(v) for row in joint_matrix for v in row)
    if total <= 0 or any(float(v) < 0 for row in joint_matrix for v in row):
        raise ValueError("joint_matrix probabilities must be non-negative with positive sum.")
    mat = [[float(v) / total for v in row] for row in joint_matrix]
    px = [sum(row) for row in mat]
    ncols = len(mat[0])
    py = [sum(mat[r][c] for r in range(len(mat))) for c in range(ncols)]
    hx = -sum(p * math.log2(p) for p in px if p > 0)
    hy = -sum(p * math.log2(p) for p in py if p > 0)
    hxy = -sum(p * math.log2(p) for row in mat for p in row if p > 0)
    return {"h_x_bits": round(hx, 6), "h_y_bits": round(hy, 6), "h_xy_bits": round(hxy, 6), "mutual_information_bits": round(max(0.0, hx + hy - hxy), 6)}


@capability_tool({
    "tool_id": "reasoning.search_graphs.union_find_components",
    "name": "Disjoint-Set Union-Find Connected Components Resolver",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "search_graphs",
    "description": "Group nodes into connected equivalence classes via path-compressed Union-Find.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Tarjan Disjoint-Set Union-Find Data Structure"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["nodes", "edges"],
        "properties": {"nodes": {"type": "array", "minItems": 1}, "edges": {"type": "array"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["component_count", "components"],
        "properties": {"component_count": {"type": "integer"}, "components": {"type": "array"}},
    },
})
def union_find_components(nodes: list[str], edges: list[list[str]]) -> dict[str, Any]:
    """Partition nodes into connected components with union-by-rank."""
    if not nodes:
        raise ValueError("nodes must not be empty.")
    parent = {str(n): str(n) for n in nodes}

    def find(x: str) -> str:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for pair in edges:
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            raise ValueError("Each edge must be [u, v].")
        u, v = str(pair[0]), str(pair[1])
        if u not in parent or v not in parent:
            raise ValueError(f"Unknown edge node in {pair!r}.")
        ru, rv = find(u), find(v)
        if ru != rv:
            parent[rv] = ru
    groups: dict[str, list[str]] = defaultdict(list)
    for n in nodes:
        groups[find(str(n))].append(str(n))
    comps = sorted((sorted(g) for g in groups.values()), key=lambda g: g[0])
    return {"component_count": len(comps), "components": comps}


@capability_tool({
    "tool_id": "reasoning.probabilistic_decision.nash_pure_equilibrium_two_p",
    "name": "2-Player Bimatrix Pure-Strategy Nash Equilibrium Finder",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "probabilistic_decision",
    "description": "Identify all pure-strategy Nash equilibria in a 2-player finite normal-form payoff bimatrix.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Non-Cooperative Normal-Form Game Theory (Nash 1950)"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["payoff_row", "payoff_col"],
        "properties": {"payoff_row": {"type": "array", "minItems": 1}, "payoff_col": {"type": "array", "minItems": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["equilibria", "has_pure_equilibrium"],
        "properties": {"equilibria": {"type": "array"}, "has_pure_equilibrium": {"type": "boolean"}},
    },
})
def nash_pure_equilibrium_two_p(payoff_row: list[list[float]], payoff_col: list[list[float]]) -> dict[str, Any]:
    """Find mutual best-response cells in two-player payoff matrices."""
    rows, cols = len(payoff_row), len(payoff_row[0])
    if len(payoff_col) != rows or any(len(r) != cols for r in payoff_row + payoff_col):
        raise ValueError("payoff_row and payoff_col dimensions must match.")
    col_best_for_row = [max(payoff_row[r][c] for r in range(rows)) for c in range(cols)]
    row_best_for_col = [max(payoff_col[r][c] for c in range(cols)) for r in range(rows)]
    eqs = []
    for r in range(rows):
        for c in range(cols):
            if payoff_row[r][c] == col_best_for_row[c] and payoff_col[r][c] == row_best_for_col[r]:
                eqs.append({"row": r, "col": c, "payoffs": [payoff_row[r][c], payoff_col[r][c]]})
    return {"equilibria": eqs, "has_pure_equilibrium": len(eqs) > 0}
