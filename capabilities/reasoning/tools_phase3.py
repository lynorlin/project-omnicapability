"""Phase 3 expanded verified capabilities for Reasoning & Optimization."""

from __future__ import annotations

import itertools
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "reasoning.game.nash_2x2_mixed",
    "name": "2x2 Normal-Form Mixed Nash Equilibrium Solver",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "decision_analysis",
    "description": "Compute exact indifference mixed-strategy probabilities and expected payoffs for a 2x2 bi-matrix game.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Von Neumann / Nash 2x2 Bi-Matrix Indifference Equations"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["row_payoffs", "col_payoffs"],
        "properties": {
            "row_payoffs": {"type": "array", "minItems": 2, "maxItems": 2},
            "col_payoffs": {"type": "array", "minItems": 2, "maxItems": 2},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["has_interior_mixed", "row_p", "col_q"],
        "properties": {"has_interior_mixed": {"type": "boolean"}, "row_p": {"type": ["number", "null"]}, "col_q": {"type": ["number", "null"]}},
    },
})
def nash_2x2_mixed(row_payoffs: list[list[float]], col_payoffs: list[list[float]]) -> dict[str, Any]:
    """Solve for unique interior mixed-strategy Nash equilibrium if one exists."""
    a, b = row_payoffs[0]
    c, d = row_payoffs[1]
    e, f = col_payoffs[0]
    g, h = col_payoffs[1]
    denom_q = (a - b - c + d)
    denom_p = (e - f - g + h)
    if abs(denom_q) < 1e-12 or abs(denom_p) < 1e-12:
        return {"has_interior_mixed": False, "row_p": None, "col_q": None}
    q = (d - b) / denom_q
    p = (h - g) / denom_p
    interior = 0.0 < p < 1.0 and 0.0 < q < 1.0
    return {
        "has_interior_mixed": interior,
        "row_p": round(p, 5) if interior else None,
        "col_q": round(q, 5) if interior else None,
    }


@capability_tool({
    "tool_id": "reasoning.schedule.critical_path_cpm",
    "name": "Critical Path Method (CPM) Slack & Bottleneck Solver",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "planning_scheduling",
    "description": "Compute forward/backward passes (ES, EF, LS, LF, total float) across a task DAG and return critical-path tasks.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Kelley & Walker Critical Path Method (CPM)"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["tasks"],
        "properties": {
            "tasks": {
                "type": "array",
                "minItems": 1,
                "items": {"type": "object", "required": ["id", "duration"]},
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["project_duration", "critical_path", "slack_by_task"],
        "properties": {
            "project_duration": {"type": "number"},
            "critical_path": {"type": "array", "items": {"type": "string"}},
            "slack_by_task": {"type": "object"},
        },
    },
})
def critical_path_cpm(tasks: list[dict[str, Any]]) -> dict[str, Any]:
    """Solve project critical path and per-task float cleanly."""
    dur = {t["id"]: float(t["duration"]) for t in tasks}
    preds = {t["id"]: list(t.get("depends_on", [])) for t in tasks}
    succs: dict[str, list[str]] = {tid: [] for tid in dur}
    for tid, ps in preds.items():
        for p in ps:
            if p not in dur:
                raise ValueError(f"Unknown predecessor {p!r}")
            succs[p].append(tid)

    # Topological order
    indeg = {tid: len(ps) for tid, ps in preds.items()}
    ready = sorted(tid for tid, d in indeg.items() if d == 0)
    topo: list[str] = []
    while ready:
        u = ready.pop(0)
        topo.append(u)
        for v in succs[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                ready.append(v)
    if len(topo) != len(dur):
        raise ValueError("Task graph contains a cycle.")

    es: dict[str, float] = {}
    ef: dict[str, float] = {}
    for u in topo:
        es[u] = max((ef[p] for p in preds[u]), default=0.0)
        ef[u] = es[u] + dur[u]
    proj_dur = max(ef.values(), default=0.0)

    ls: dict[str, float] = {}
    lf: dict[str, float] = {}
    for u in reversed(topo):
        lf[u] = min((ls[v] for v in succs[u]), default=proj_dur)
        ls[u] = lf[u] - dur[u]

    slack = {u: round(ls[u] - es[u], 4) for u in topo}
    crit = [u for u in topo if abs(slack[u]) < 1e-6]
    return {"project_duration": round(proj_dur, 4), "critical_path": crit, "slack_by_task": slack}


@capability_tool({
    "tool_id": "reasoning.search.beam_search_graph",
    "name": "Bounded-Width Heuristic Beam Search Solver",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "search_planning",
    "description": "Search a weighted state graph using fixed beam width B with per-state heuristic evaluation.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Bounded Heuristic Beam Search"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["start", "goal", "edges", "heuristics", "beam_width"],
        "properties": {
            "start": {"type": "string", "minLength": 1},
            "goal": {"type": "string", "minLength": 1},
            "edges": {"type": "object", "minProperties": 1},
            "heuristics": {"type": "object", "minProperties": 1},
            "beam_width": {"type": "integer", "minimum": 1, "maximum": 20},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["found", "path", "total_cost"],
        "properties": {"found": {"type": "boolean"}, "path": {"type": "array", "items": {"type": "string"}}, "total_cost": {"type": ["number", "null"]}},
    },
})
def beam_search_graph(
    start: str,
    goal: str,
    edges: dict[str, list[dict[str, Any]]],
    heuristics: dict[str, float],
    beam_width: int,
) -> dict[str, Any]:
    """Run deterministic heuristic beam search from start to goal."""
    beam: list[tuple[float, float, str, list[str]]] = [(float(heuristics.get(start, 0.0)), 0.0, start, [start])]
    for _ in range(max(10, len(heuristics) + 5)):
        if not beam:
            break
        for _f, g, node, path in beam:
            if node == goal:
                return {"found": True, "path": path, "total_cost": round(g, 4)}
        candidates: list[tuple[float, float, str, list[str]]] = []
        for _f, g, node, path in beam:
            for e in edges.get(node, []):
                nxt = str(e["to"])
                if nxt in path:
                    continue
                ng = g + float(e.get("cost", 1.0))
                nf = ng + float(heuristics.get(nxt, 0.0))
                candidates.append((nf, ng, nxt, path + [nxt]))
        candidates.sort(key=lambda x: x[0])
        beam = candidates[:beam_width]
    return {"found": False, "path": [], "total_cost": None}


@capability_tool({
    "tool_id": "reasoning.logic.truth_table_verify",
    "name": "Propositional Formula Tautology & Satisfiability Checker",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "constraints_sat",
    "description": "Exhaustively evaluate a propositional expression over boolean variables via SymPy logic to classify tautology/contradiction/contingent.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Propositional Boolean Truth Table Verification"],
    "dependencies": ["sympy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["variables", "formula"],
        "properties": {
            "variables": {"type": "array", "minItems": 1, "maxItems": 6, "items": {"type": "string"}},
            "formula": {"type": "string", "minLength": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["classification", "true_rows", "total_rows", "satisfiable"],
        "properties": {
            "classification": {"type": "string"},
            "true_rows": {"type": "integer"},
            "total_rows": {"type": "integer"},
            "satisfiable": {"type": "boolean"},
        },
    },
})
def truth_table_verify(variables: list[str], formula: str) -> dict[str, Any]:
    """Evaluate boolean propositional expressions exhaustively via SymPy logic."""
    from sympy.parsing.sympy_parser import parse_expr

    expr = parse_expr(formula)
    true_cnt = 0
    total = 1 << len(variables)
    for combo in itertools.product([False, True], repeat=len(variables)):
        env = dict(zip(variables, combo))
        if bool(expr.subs(env)):
            true_cnt += 1
    cls = "tautology" if true_cnt == total else ("contradiction" if true_cnt == 0 else "contingent")
    return {"classification": cls, "true_rows": true_cnt, "total_rows": total, "satisfiable": true_cnt > 0}
