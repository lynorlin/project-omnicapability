"""Reasoning and Optimization Phase 2 capabilities (TOPSIS, Alpha-Beta Minimax, EDF, Horn logic, Tarjan SCC)."""

from __future__ import annotations

import math
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "reasoning.decision.topsis_rank",
    "name": "TOPSIS Multi-Criteria Decision Ranker",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "probabilistic_decision",
    "description": "Rank decision alternatives using TOPSIS (Euclidean distance to positive and negative ideal solutions).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Hwang & Yoon 1981 TOPSIS MCDA"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["alternatives", "weights", "benefit_criteria"],
        "properties": {
            "alternatives": {
                "type": "array",
                "minItems": 2,
                "items": {
                    "type": "object",
                    "required": ["id", "values"],
                    "properties": {"id": {"type": "string"}, "values": {"type": "array", "items": {"type": "number"}}},
                },
            },
            "weights": {"type": "array", "minItems": 1, "items": {"type": "number", "minimum": 0}},
            "benefit_criteria": {"type": "array", "minItems": 1, "items": {"type": "boolean"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["ranking", "best_id"],
        "properties": {"ranking": {"type": "array"}, "best_id": {"type": "string"}},
    },
})
def topsis_rank(
    alternatives: list[dict[str, Any]], weights: list[float], benefit_criteria: list[bool]
) -> dict[str, Any]:
    if len(weights) != len(benefit_criteria):
        raise ValueError("weights and benefit_criteria must have matching length.")
    m = len(alternatives)
    n = len(weights)
    w_sum = sum(weights) or 1.0
    wn = [w / w_sum for w in weights]
    norms = [math.sqrt(sum(float(a["values"][j]) ** 2 for a in alternatives)) or 1.0 for j in range(n)]
    weighted = [[(float(a["values"][j]) / norms[j]) * wn[j] for j in range(n)] for a in alternatives]
    ideal_best = [
        (max(weighted[i][j] for i in range(m)) if benefit_criteria[j] else min(weighted[i][j] for i in range(m)))
        for j in range(n)
    ]
    ideal_worst = [
        (min(weighted[i][j] for i in range(m)) if benefit_criteria[j] else max(weighted[i][j] for i in range(m)))
        for j in range(n)
    ]
    ranked = []
    for i, a in enumerate(alternatives):
        d_pos = math.sqrt(sum((weighted[i][j] - ideal_best[j]) ** 2 for j in range(n)))
        d_neg = math.sqrt(sum((weighted[i][j] - ideal_worst[j]) ** 2 for j in range(n)))
        score = d_neg / (d_pos + d_neg) if (d_pos + d_neg) > 0 else 0.5
        ranked.append({"id": a["id"], "closeness": round(score, 5)})
    ranked.sort(key=lambda r: -r["closeness"])
    return {"ranking": ranked, "best_id": ranked[0]["id"]}


@capability_tool({
    "tool_id": "reasoning.search.minimax_alphabeta",
    "name": "Alpha-Beta Pruning Minimax Game-Tree Solver",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "search_graphs",
    "description": "Evaluate a zero-sum two-player game tree using Minimax with Alpha-Beta pruning, returning optimal root value and move.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Knuth & Moore 1975 Alpha-Beta Pruning"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["tree"],
        "properties": {"tree": {"type": "object", "minProperties": 1}, "maximizing": {"type": "boolean"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["optimal_value", "best_move", "nodes_evaluated"],
        "properties": {
            "optimal_value": {"type": "number"},
            "best_move": {"type": ["string", "null"]},
            "nodes_evaluated": {"type": "integer"},
        },
    },
})
def minimax_alphabeta(tree: dict[str, Any], maximizing: bool = True) -> dict[str, Any]:
    evals = 0

    def ab(node: Any, alpha: float, beta: float, is_max: bool) -> tuple[float, str | None]:
        nonlocal evals
        evals += 1
        if isinstance(node, (int, float)):
            return float(node), None
        if "value" in node and "children" not in node:
            return float(node["value"]), None
        children = node.get("children", {})
        best_move: str | None = None
        if is_max:
            val = float("-inf")
            for move, child in children.items():
                cv, _ = ab(child, alpha, beta, False)
                if cv > val:
                    val = cv
                    best_move = str(move)
                alpha = max(alpha, val)
                if beta <= alpha:
                    break
            return val, best_move
        val = float("inf")
        for move, child in children.items():
            cv, _ = ab(child, alpha, beta, True)
            if cv < val:
                val = cv
                best_move = str(move)
            beta = min(beta, val)
            if beta <= alpha:
                break
        return val, best_move

    opt, move = ab(tree, float("-inf"), float("inf"), maximizing)
    return {"optimal_value": opt, "best_move": move, "nodes_evaluated": evals}


@capability_tool({
    "tool_id": "reasoning.constraints.job_schedule_edf",
    "name": "Earliest Deadline First (EDF) Task Scheduler",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "constraints_lp",
    "description": "Schedule single-machine jobs via Earliest Deadline First (minimizing max lateness) and report completion times and tardiness.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Jackson 1955 EDD / Liu & Layland EDF"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["jobs"],
        "properties": {
            "jobs": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "required": ["id", "duration", "deadline"],
                    "properties": {
                        "id": {"type": "string"},
                        "duration": {"type": "number", "exclusiveMinimum": 0},
                        "deadline": {"type": "number"},
                    },
                },
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["schedule", "max_lateness", "all_on_time"],
        "properties": {
            "schedule": {"type": "array"},
            "max_lateness": {"type": "number"},
            "all_on_time": {"type": "boolean"},
        },
    },
})
def job_schedule_edf(jobs: list[dict[str, Any]]) -> dict[str, Any]:
    ordered = sorted(jobs, key=lambda j: (float(j["deadline"]), float(j["duration"])))
    t = 0.0
    max_late = 0.0
    sched = []
    for j in ordered:
        start = t
        end = t + float(j["duration"])
        late = max(0.0, end - float(j["deadline"]))
        max_late = max(max_late, late)
        sched.append({"id": j["id"], "start": round(start, 3), "end": round(end, 3), "lateness": round(late, 3)})
        t = end
    return {"schedule": sched, "max_lateness": round(max_late, 3), "all_on_time": max_late == 0.0}


@capability_tool({
    "tool_id": "reasoning.symbolic.horn_forward_chain",
    "name": "Propositional Horn-Clause Forward Chainer",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "constraints_lp",
    "description": "Execute deterministic forward-chaining modus ponens over propositional Horn rules (if premises then conclusion) from initial facts.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Russell & Norvig PL-FC-Entails"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["facts", "rules"],
        "properties": {
            "facts": {"type": "array", "items": {"type": "string"}},
            "rules": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["if_all", "then"],
                    "properties": {"if_all": {"type": "array", "items": {"type": "string"}}, "then": {"type": "string"}},
                },
            },
            "query": {"type": "string"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["entailed_facts", "derivation_steps", "query_proved"],
        "properties": {
            "entailed_facts": {"type": "array"},
            "derivation_steps": {"type": "array"},
            "query_proved": {"type": "boolean"},
        },
    },
})
def horn_forward_chain(facts: list[str], rules: list[dict[str, Any]], query: str = "") -> dict[str, Any]:
    known = set(facts)
    steps: list[dict[str, Any]] = []
    changed = True
    while changed:
        changed = False
        for r in rules:
            concl = r["then"]
            if concl not in known and all(p in known for p in r["if_all"]):
                known.add(concl)
                steps.append({"fired_rule": r, "derived": concl})
                changed = True
    return {
        "entailed_facts": sorted(known),
        "derivation_steps": steps,
        "query_proved": (query in known) if query else True,
    }


@capability_tool({
    "tool_id": "reasoning.graph.tarjan_scc",
    "name": "Tarjan Strongly Connected Components Analyzer",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "search_graphs",
    "description": "Compute Strongly Connected Components (SCCs) of a directed graph in O(V + E) time using Tarjan's algorithm.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Tarjan 1972 Strongly Connected Components"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["adjacency"],
        "properties": {
            "adjacency": {"type": "object", "minProperties": 1, "additionalProperties": {"type": "array", "items": {"type": "string"}}}
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["sccs", "has_cycles"],
        "properties": {"sccs": {"type": "array"}, "has_cycles": {"type": "boolean"}},
    },
})
def tarjan_scc(adjacency: dict[str, list[str]]) -> dict[str, Any]:
    index_counter = 0
    indices: dict[str, int] = {}
    lowlink: dict[str, int] = {}
    stack: list[str] = []
    on_stack: set[str] = set()
    sccs: list[list[str]] = []

    all_nodes = sorted(set(adjacency.keys()) | {v for vs in adjacency.values() for v in vs})

    def strongconnect(v: str) -> None:
        nonlocal index_counter
        indices[v] = index_counter
        lowlink[v] = index_counter
        index_counter += 1
        stack.append(v)
        on_stack.add(v)
        for w in adjacency.get(v, []):
            if w not in indices:
                strongconnect(w)
                lowlink[v] = min(lowlink[v], lowlink[w])
            elif w in on_stack:
                lowlink[v] = min(lowlink[v], indices[w])
        if lowlink[v] == indices[v]:
            comp = []
            while True:
                w = stack.pop()
                on_stack.remove(w)
                comp.append(w)
                if w == v:
                    break
            sccs.append(sorted(comp))

    for node in all_nodes:
        if node not in indices:
            strongconnect(node)
    has_cycles = any(len(c) > 1 or (len(c) == 1 and c[0] in adjacency.get(c[0], [])) for c in sccs)
    return {"sccs": sccs, "has_cycles": has_cycles}
