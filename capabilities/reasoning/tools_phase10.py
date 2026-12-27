"""Phase 10 expanded verified capabilities for Reasoning & Optimization."""

from __future__ import annotations

import heapq
import math
from collections import defaultdict
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "reasoning.search_graphs.eulerian_trail_degree_check",
    "name": "Undirected Graph Eulerian Circuit vs Eulerian Trail Parity Solver",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "search_graphs",
    "description": "Classify undirected multigraph connectivity and odd-degree vertices into eulerian_circuit, eulerian_trail, or none.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Euler (1736) Königsberg Bridges Degree Parity Theorem"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["edges"],
        "properties": {"edges": {"type": "array", "minItems": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["classification", "odd_degree_nodes", "is_connected"],
        "properties": {"classification": {"type": "string"}, "odd_degree_nodes": {"type": "array"}, "is_connected": {"type": "boolean"}},
    },
})
def eulerian_trail_degree_check(edges: list[list[str]]) -> dict[str, Any]:
    """Determine Eulerian circuit or open trail existence by BFS connectivity + degree parity."""
    if not edges:
        raise ValueError("edges must not be empty.")
    adj: dict[str, list[str]] = defaultdict(list)
    deg: dict[str, int] = defaultdict(int)
    for pair in edges:
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            raise ValueError("Each edge must be [u, v].")
        u, v = str(pair[0]), str(pair[1])
        adj[u].append(v)
        adj[v].append(u)
        deg[u] += 1
        deg[v] += 1
    start = next(iter(adj))
    seen = {start}
    stack = [start]
    while stack:
        cur = stack.pop()
        for nxt in adj[cur]:
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    connected = len(seen) == len(adj)
    odd = sorted(n for n, d in deg.items() if d % 2 == 1)
    if not connected:
        cls = "disconnected"
    elif len(odd) == 0:
        cls = "eulerian_circuit"
    elif len(odd) == 2:
        cls = "eulerian_trail"
    else:
        cls = "none"
    return {"classification": cls, "odd_degree_nodes": odd, "is_connected": connected}


@capability_tool({
    "tool_id": "reasoning.constraints_lp.fractional_knapsack_greedy",
    "name": "Continuous Fractional Knapsack Value-Density Upper-Bound Solver",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "constraints_lp",
    "description": "Solve LP relaxation continuous Fractional Knapsack via greedy value/weight sorting with exact split item fraction.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Dantzig Fractional Knapsack LP Relaxation Optimal Greedy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["items", "capacity"],
        "properties": {"items": {"type": "array", "minItems": 1}, "capacity": {"type": "number", "exclusiveMinimum": 0}},
    },
    "output_schema": {
        "type": "object",
        "required": ["max_fractional_value", "allocations"],
        "properties": {"max_fractional_value": {"type": "number"}, "allocations": {"type": "array"}},
    },
})
def fractional_knapsack_greedy(items: list[dict[str, Any]], capacity: float) -> dict[str, Any]:
    """Compute optimal fractional item allocations maximizing continuous knapsack value."""
    if not items or capacity <= 0:
        raise ValueError("items must be non-empty and capacity > 0.")
    parsed = []
    for it in items:
        if not isinstance(it, dict) or not {"name", "weight", "value"} <= it.keys():
            raise ValueError("Each item requires name, weight, value.")
        w, v = float(it["weight"]), float(it["value"])
        if w <= 0 or v < 0:
            raise ValueError("weight must be > 0 and value >= 0.")
        parsed.append((str(it["name"]), w, v, v / w))
    parsed.sort(key=lambda r: r[3], reverse=True)
    rem = float(capacity)
    tot_val = 0.0
    allocs = []
    for name, w, v, _ in parsed:
        if rem <= 1e-12:
            break
        frac = min(1.0, rem / w)
        tot_val += v * frac
        rem -= w * frac
        allocs.append({"name": name, "fraction": round(frac, 4), "value_taken": round(v * frac, 4)})
    return {"max_fractional_value": round(tot_val, 4), "allocations": allocs}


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
