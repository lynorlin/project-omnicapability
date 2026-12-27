"""Phase 5 expanded verified capabilities for Reasoning & Optimization."""

from __future__ import annotations

from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "reasoning.graph.floyd_warshall_all_pairs",
    "name": "Floyd-Warshall All-Pairs Shortest Path Matrix Solver",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "search_planning",
    "description": "Compute exact shortest-path distances between every pair of vertices in a weighted directed graph cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Floyd-Warshall Dynamic Programming All-Pairs Shortest Paths"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["nodes", "edges"],
        "properties": {"nodes": {"type": "array", "minItems": 2, "items": {"type": "string"}}, "edges": {"type": "array"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["distances"],
        "properties": {"distances": {"type": "object"}},
    },
})
def floyd_warshall_all_pairs(nodes: list[str], edges: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute all-pairs shortest path distance map cleanly."""
    inf = float("inf")
    dist = {u: {v: (0.0 if u == v else inf) for v in nodes} for u in nodes}
    for e in edges:
        u, v, w = str(e["u"]), str(e["v"]), float(e["w"])
        if u not in dist or v not in dist:
            raise ValueError(f"Unknown edge endpoint in {e}")
        dist[u][v] = min(dist[u][v], w)
    for k in nodes:
        for i in nodes:
            if dist[i][k] == inf:
                continue
            for j in nodes:
                cand = dist[i][k] + dist[k][j]
                if cand < dist[i][j]:
                    dist[i][j] = cand
    out = {u: {v: (None if dist[u][v] == inf else round(dist[u][v], 5)) for v in nodes} for u in nodes}
    return {"distances": out}


@capability_tool({
    "tool_id": "reasoning.constraints.nqueens_solve",
    "name": "N-Queens Constraint Satisfaction Placement Solver",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "constraints_sat",
    "description": "Solve conflict-free N-Queens chess board placement for N in [4..14] using diagonal bitmask backtracking.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["CSP Backtracking with Column & Diagonal Pruning"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["n"],
        "properties": {"n": {"type": "integer", "minimum": 4, "maximum": 14}},
    },
    "output_schema": {
        "type": "object",
        "required": ["n", "cols_by_row", "solved"],
        "properties": {"n": {"type": "integer"}, "cols_by_row": {"type": "array", "items": {"type": "integer"}}, "solved": {"type": "boolean"}},
    },
})
def nqueens_solve(n: int) -> dict[str, Any]:
    """Find a valid non-attacking N-Queens column assignment."""
    cols, d1, d2 = set(), set(), set()
    sol: list[int] = []

    def _bt(r: int) -> bool:
        if r == n:
            return True
        for c in range(n):
            if c in cols or (r - c) in d1 or (r + c) in d2:
                continue
            cols.add(c); d1.add(r - c); d2.add(r + c); sol.append(c)
            if _bt(r + 1):
                return True
            cols.remove(c); d1.remove(r - c); d2.remove(r + c); sol.pop()
        return False

    ok = _bt(0)
    return {"n": n, "cols_by_row": sol, "solved": ok}


@capability_tool({
    "tool_id": "reasoning.optimization.hungarian_assignment",
    "name": "Hungarian Bipartite Minimum-Cost Assignment Solver",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "constraints_sat",
    "description": "Solve exact optimal worker-to-task one-to-one assignment minimizing total cost matrix via SciPy.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Kuhn-Munkres / SciPy linear_sum_assignment"],
    "dependencies": ["scipy", "numpy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["cost_matrix"],
        "properties": {"cost_matrix": {"type": "array", "minItems": 2}},
    },
    "output_schema": {
        "type": "object",
        "required": ["assignments", "total_cost"],
        "properties": {"assignments": {"type": "array"}, "total_cost": {"type": "number"}},
    },
})
def hungarian_assignment(cost_matrix: list[list[float]]) -> dict[str, Any]:
    """Compute optimal minimum-cost bipartite matching via Hungarian algorithm."""
    import numpy as np
    from scipy.optimize import linear_sum_assignment

    mat = np.asarray(cost_matrix, dtype=np.float64)
    if mat.ndim != 2:
        raise ValueError("cost_matrix must be 2-dimensional.")
    ri, ci = linear_sum_assignment(mat)
    pairs = [{"row": int(r), "col": int(c), "cost": float(mat[r, c])} for r, c in zip(ri, ci)]
    return {"assignments": pairs, "total_cost": round(float(mat[ri, ci].sum()), 5)}
