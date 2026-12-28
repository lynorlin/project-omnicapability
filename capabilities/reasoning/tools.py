"""Reasoning and Optimization department capabilities (real search, SAT, CSP, DP, LP, Bayes, Pareto)."""

from __future__ import annotations

import heapq
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "reasoning.search.astar_grid",
    "name": "A* 2D Grid Shortest-Path Solver",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "search_graphs",
    "description": "Find an optimal shortest path on a 2D occupancy grid (0=open, 1=blocked) using A* with Manhattan heuristic.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Hart, Nilsson, Raphael 1968 A*"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["grid", "start", "goal"],
        "properties": {
            "grid": {"type": "array", "items": {"type": "array", "items": {"type": "integer"}}},
            "start": {"type": "array", "items": {"type": "integer"}, "minItems": 2, "maxItems": 2},
            "goal": {"type": "array", "items": {"type": "integer"}, "minItems": 2, "maxItems": 2},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["found", "path", "cost"],
        "properties": {"found": {"type": "boolean"}, "path": {"type": "array"}, "cost": {"type": ["integer", "null"]}},
    },
})
def astar_grid(grid: list[list[int]], start: list[int], goal: list[int]) -> dict[str, Any]:
    rows, cols = len(grid), len(grid[0])
    sr, sc = start
    gr, gc = goal
    if grid[sr][sc] != 0 or grid[gr][gc] != 0:
        return {"found": False, "path": [], "cost": None}

    def h(r: int, c: int) -> int:
        return abs(r - gr) + abs(c - gc)

    pq: list[tuple[int, int, tuple[int, int]]] = [(h(sr, sc), 0, (sr, sc))]
    g_score: dict[tuple[int, int], int] = {(sr, sc): 0}
    parent: dict[tuple[int, int], tuple[int, int] | None] = {(sr, sc): None}

    while pq:
        _, g, cur = heapq.heappop(pq)
        if cur == (gr, gc):
            path = []
            node: tuple[int, int] | None = cur
            while node is not None:
                path.append([node[0], node[1]])
                node = parent[node]
            path.reverse()
            return {"found": True, "path": path, "cost": g}
        if g > g_score.get(cur, 10**9):
            continue
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = cur[0] + dr, cur[1] + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 0:
                ng = g + 1
                if ng < g_score.get((nr, nc), 10**9):
                    g_score[(nr, nc)] = ng
                    parent[(nr, nc)] = cur
                    heapq.heappush(pq, (ng + h(nr, nc), ng, (nr, nc)))
    return {"found": False, "path": [], "cost": None}


@capability_tool({
    "tool_id": "reasoning.search.dijkstra_graph",
    "name": "Dijkstra Weighted Directed Graph Shortest Path",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "search_graphs",
    "description": "Compute shortest weighted path and distance between source and target nodes in a non-negative weighted graph.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Dijkstra 1959"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["edges", "source", "target"],
        "properties": {
            "edges": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["u", "v", "w"],
                    "properties": {"u": {"type": "string"}, "v": {"type": "string"}, "w": {"type": "number", "minimum": 0}},
                },
            },
            "source": {"type": "string"},
            "target": {"type": "string"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["reachable", "distance", "path"],
        "properties": {"reachable": {"type": "boolean"}, "distance": {"type": ["number", "null"]}, "path": {"type": "array"}},
    },
})
def dijkstra_graph(edges: list[dict[str, Any]], source: str, target: str) -> dict[str, Any]:
    adj: dict[str, list[tuple[str, float]]] = {}
    for e in edges:
        adj.setdefault(e["u"], []).append((e["v"], float(e["w"])))
    dist: dict[str, float] = {source: 0.0}
    prev: dict[str, str | None] = {source: None}
    pq: list[tuple[float, str]] = [(0.0, source)]
    while pq:
        d, u = heapq.heappop(pq)
        if u == target:
            path = []
            cur: str | None = target
            while cur is not None:
                path.append(cur)
                cur = prev.get(cur)
            path.reverse()
            return {"reachable": True, "distance": round(d, 6), "path": path}
        if d > dist.get(u, float("inf")):
            continue
        for v, w in adj.get(u, []):
            nd = d + w
            if nd < dist.get(v, float("inf")):
                dist[v] = nd
                prev[v] = u
                heapq.heappush(pq, (nd, v))
    return {"reachable": False, "distance": None, "path": []}


@capability_tool({
    "tool_id": "reasoning.constraints.dpll_sat_solve",
    "name": "DPLL Boolean SAT Solver (CNF)",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "constraints_lp",
    "description": "Solve a Boolean Conjunctive Normal Form (CNF) formula using Davis-Putnam-Logemann-Loveland (DPLL) with unit propagation.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Davis, Logemann, Loveland 1962 DPLL"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["clauses"],
        "properties": {
            "clauses": {"type": "array", "items": {"type": "array", "items": {"type": "integer"}}, "minItems": 1}
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["satisfiable", "assignment"],
        "properties": {"satisfiable": {"type": "boolean"}, "assignment": {"type": ["object", "null"]}},
    },
})
def dpll_sat_solve(clauses: list[list[int]]) -> dict[str, Any]:
    def simplify(cnf: list[list[int]], lit: int) -> list[list[int]] | None:
        new_cnf = []
        for cl in cnf:
            if lit in cl:
                continue
            reduced = [x for x in cl if x != -lit]
            if not reduced:
                return None
            new_cnf.append(reduced)
        return new_cnf

    def dpll(cnf: list[list[int]], assign: dict[int, bool]) -> dict[int, bool] | None:
        # Unit propagation
        changed = True
        while changed:
            changed = False
            for cl in cnf:
                if len(cl) == 1:
                    unit = cl[0]
                    assign[abs(unit)] = unit > 0
                    nxt = simplify(cnf, unit)
                    if nxt is None:
                        return None
                    cnf = nxt
                    changed = True
                    break
        if not cnf:
            return assign
        var = abs(cnf[0][0])
        for val in (True, False):
            lit = var if val else -var
            nxt = simplify(cnf, lit)
            if nxt is not None:
                res = dpll(nxt, {**assign, var: val})
                if res is not None:
                    return res
        return None

    all_vars = sorted({abs(x) for cl in clauses for x in cl})
    sol = dpll([list(set(c)) for c in clauses], {})
    if sol is None:
        return {"satisfiable": False, "assignment": None}
    full = {str(v): sol.get(v, True) for v in all_vars}
    return {"satisfiable": True, "assignment": full}


@capability_tool({
    "tool_id": "reasoning.constraints.csp_map_color",
    "name": "CSP Backtracking + MRV Graph Assignment Solver",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "constraints_lp",
    "description": "Solve a finite-domain graph coloring / inequality Constraint Satisfaction Problem using backtracking with Minimum Remaining Values.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Russell & Norvig CSP MRV Backtracking"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["variables", "domain", "neq_edges"],
        "properties": {
            "variables": {"type": "array", "items": {"type": "string"}, "minItems": 1},
            "domain": {"type": "array", "minItems": 1},
            "neq_edges": {"type": "array", "items": {"type": "array", "items": {"type": "string"}, "minItems": 2, "maxItems": 2}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["solved", "assignment"],
        "properties": {"solved": {"type": "boolean"}, "assignment": {"type": ["object", "null"]}},
    },
})
def csp_map_color(variables: list[str], domain: list[Any], neq_edges: list[list[str]]) -> dict[str, Any]:
    adj: dict[str, set[str]] = {v: set() for v in variables}
    for a, b in neq_edges:
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)

    assign: dict[str, Any] = {}

    def consistent(var: str, val: Any) -> bool:
        return all(assign.get(nb) != val for nb in adj.get(var, set()))

    def solve() -> bool:
        unassigned = [v for v in variables if v not in assign]
        if not unassigned:
            return True
        # MRV heuristic
        var = min(unassigned, key=lambda v: sum(1 for val in domain if consistent(v, val)))
        for val in domain:
            if consistent(var, val):
                assign[var] = val
                if solve():
                    return True
                del assign[var]
        return False

    ok = solve()
    return {"solved": ok, "assignment": dict(assign) if ok else None}


@capability_tool({
    "tool_id": "reasoning.optimization.knapsack_dp",
    "name": "0/1 Knapsack Dynamic Programming Optimizer",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "constraints_lp",
    "description": "Find the exact maximum-value subset of items fitting within integer weight capacity via dynamic programming.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["0/1 Knapsack Bellman DP"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["capacity", "items"],
        "properties": {
            "capacity": {"type": "integer", "minimum": 0, "maximum": 10000},
            "items": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "required": ["id", "weight", "value"],
                    "properties": {
                        "id": {"type": "string"},
                        "weight": {"type": "integer", "minimum": 1},
                        "value": {"type": "number", "minimum": 0},
                    },
                },
            },
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["max_value", "selected_ids", "total_weight"],
        "properties": {"max_value": {"type": "number"}, "selected_ids": {"type": "array"}, "total_weight": {"type": "integer"}},
    },
})
def knapsack_dp(capacity: int, items: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(items)
    dp = [[0.0] * (capacity + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        w = int(items[i - 1]["weight"])
        v = float(items[i - 1]["value"])
        for cap in range(capacity + 1):
            dp[i][cap] = dp[i - 1][cap]
            if w <= cap:
                dp[i][cap] = max(dp[i][cap], dp[i - 1][cap - w] + v)
    chosen = []
    cap = capacity
    total_w = 0
    for i in range(n, 0, -1):
        if dp[i][cap] != dp[i - 1][cap]:
            chosen.append(items[i - 1]["id"])
            w = int(items[i - 1]["weight"])
            cap -= w
            total_w += w
    chosen.reverse()
    return {"max_value": round(dp[n][capacity], 4), "selected_ids": chosen, "total_weight": total_w}


@capability_tool({
    "tool_id": "reasoning.optimization.linear_program",
    "name": "SciPy HiGHS Linear Programming Solver",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "constraints_lp",
    "description": "Minimize c^T x subject to A_ub x <= b_ub and non-negativity bounds using SciPy's HiGHS LP solver.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SciPy optimize.linprog (HiGHS)"],
    "dependencies": ["scipy"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["c", "a_ub", "b_ub"],
        "properties": {
            "c": {"type": "array", "items": {"type": "number"}, "minItems": 1},
            "a_ub": {"type": "array", "minItems": 1, "items": {"type": "array", "items": {"type": "number"}}},
            "b_ub": {"type": "array", "minItems": 1, "items": {"type": "number"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["success", "objective_value", "x"],
        "properties": {"success": {"type": "boolean"}, "objective_value": {"type": ["number", "null"]}, "x": {"type": ["array", "null"]}},
    },
})
def linear_program(c: list[float], a_ub: list[list[float]], b_ub: list[float]) -> dict[str, Any]:
    from scipy.optimize import linprog

    res = linprog(c=c, A_ub=a_ub, b_ub=b_ub, method="highs")
    return {
        "success": bool(res.success),
        "objective_value": round(float(res.fun), 6) if res.success else None,
        "x": [round(float(v), 6) for v in res.x] if res.success else None,
    }


@capability_tool({
    "tool_id": "reasoning.probabilistic.bayesian_update",
    "name": "Discrete Bayesian Posterior Updater",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "probabilistic_decision",
    "description": "Compute exact normalized Bayesian posterior probabilities over hypotheses given priors and likelihoods.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Bayes Theorem"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["priors", "likelihoods"],
        "properties": {
            "priors": {"type": "object", "minProperties": 1, "additionalProperties": {"type": "number", "minimum": 0}},
            "likelihoods": {"type": "object", "minProperties": 1, "additionalProperties": {"type": "number", "minimum": 0}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["posteriors", "map_hypothesis"],
        "properties": {"posteriors": {"type": "object"}, "map_hypothesis": {"type": "string"}},
    },
})
def bayesian_update(priors: dict[str, float], likelihoods: dict[str, float]) -> dict[str, Any]:
    unnorm = {h: float(priors[h]) * float(likelihoods.get(h, 0.0)) for h in priors}
    evidence = sum(unnorm.values())
    if evidence <= 0:
        raise ValueError("Total evidence P(E) is zero; cannot normalize posterior.")
    post = {h: round(v / evidence, 6) for h, v in unnorm.items()}
    best_h = max(post.items(), key=lambda kv: kv[1])[0]
    return {"posteriors": post, "map_hypothesis": best_h}


@capability_tool({
    "tool_id": "reasoning.decision.pareto_frontier",
    "name": "Multi-Objective Pareto Frontier Extractor",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "probabilistic_decision",
    "description": "Identify non-dominated Pareto-optimal candidates across multiple numeric minimization/maximization objectives.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Pareto Dominance Multi-Objective Optimization"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["candidates", "maximize"],
        "properties": {
            "candidates": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "required": ["id", "scores"],
                    "properties": {"id": {"type": "string"}, "scores": {"type": "array", "items": {"type": "number"}}},
                },
            },
            "maximize": {"type": "array", "minItems": 1, "items": {"type": "boolean"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["pareto_ids", "dominated_ids"],
        "properties": {"pareto_ids": {"type": "array"}, "dominated_ids": {"type": "array"}},
    },
})
def pareto_frontier(candidates: list[dict[str, Any]], maximize: list[bool]) -> dict[str, Any]:
    def dominates(a: list[float], b: list[float]) -> bool:
        better_eq = True
        strictly_better = False
        for va, vb, mx in zip(a, b, maximize):
            if mx:
                if va < vb:
                    better_eq = False
                    break
                if va > vb:
                    strictly_better = True
            else:
                if va > vb:
                    better_eq = False
                    break
                if va < vb:
                    strictly_better = True
        return better_eq and strictly_better

    pareto = []
    dominated = []
    for c in candidates:
        is_dom = any(
            o["id"] != c["id"] and dominates(o["scores"], c["scores"]) for o in candidates
        )
        if is_dom:
            dominated.append(c["id"])
        else:
            pareto.append(c["id"])
    return {"pareto_ids": pareto, "dominated_ids": dominated}
