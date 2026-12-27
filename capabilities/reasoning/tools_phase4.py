"""Phase 4 expanded verified capabilities for Reasoning & Optimization."""

from __future__ import annotations

import heapq
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "reasoning.graph.bellman_ford_neg_cycle",
    "name": "Bellman-Ford Shortest Paths & Negative Cycle Detector",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "search_planning",
    "description": "Compute single-source shortest paths over signed edge weights and detect reachable negative-weight cycles.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Bellman-Ford Dynamic Programming Shortest Paths"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["nodes", "edges", "source"],
        "properties": {
            "nodes": {"type": "array", "minItems": 1, "items": {"type": "string"}},
            "edges": {"type": "array", "items": {"type": "object", "required": ["u", "v", "w"]}},
            "source": {"type": "string", "minLength": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["negative_cycle_detected", "distances"],
        "properties": {"negative_cycle_detected": {"type": "boolean"}, "distances": {"type": "object"}},
    },
})
def bellman_ford_neg_cycle(nodes: list[str], edges: list[dict[str, Any]], source: str) -> dict[str, Any]:
    """Run Bellman-Ford relaxation and check for negative cycles."""
    if source not in nodes:
        raise ValueError(f"Unknown source node: {source!r}")
    dist: dict[str, float] = {n: float("inf") for n in nodes}
    dist[source] = 0.0
    for _ in range(len(nodes) - 1):
        for e in edges:
            u, v, w = str(e["u"]), str(e["v"]), float(e["w"])
            if dist[u] != float("inf") and dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
    neg_cycle = any(
        dist[str(e["u"])] != float("inf") and dist[str(e["u"])] + float(e["w"]) < dist[str(e["v"])]
        for e in edges
    )
    clean_dist = {k: (None if v == float("inf") else round(v, 5)) for k, v in dist.items()}
    return {"negative_cycle_detected": neg_cycle, "distances": clean_dist}


@capability_tool({
    "tool_id": "reasoning.decision.regret_minimax",
    "name": "Savage Minimax Regret Decision Criterion Solver",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "decision_analysis",
    "description": "Compute column-wise opportunity loss regret table and select the alternative minimizing worst-case regret.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Savage (1951) Minimax Regret Decision Theory"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["alternatives", "payoff_matrix"],
        "properties": {
            "alternatives": {"type": "array", "minItems": 2, "items": {"type": "string"}},
            "payoff_matrix": {"type": "array", "minItems": 2},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["best_alternative", "minimax_regret", "max_regrets"],
        "properties": {"best_alternative": {"type": "string"}, "minimax_regret": {"type": "number"}, "max_regrets": {"type": "object"}},
    },
})
def regret_minimax(alternatives: list[str], payoff_matrix: list[list[float]]) -> dict[str, Any]:
    """Select robust choice under uncertainty via Savage Minimax Regret."""
    if len(alternatives) != len(payoff_matrix):
        raise ValueError("alternatives count must equal payoff_matrix row count.")
    cols = len(payoff_matrix[0])
    col_best = [max(row[c] for row in payoff_matrix) for c in range(cols)]
    max_regrets = {}
    for alt, row in zip(alternatives, payoff_matrix):
        max_regrets[alt] = round(max(col_best[c] - row[c] for c in range(cols)), 4)
    best = min(max_regrets.items(), key=lambda kv: kv[1])
    return {"best_alternative": best[0], "minimax_regret": best[1], "max_regrets": max_regrets}


@capability_tool({
    "tool_id": "reasoning.scheduling.interval_partition_rooms",
    "name": "Minimum Resource / Interval Graph Coloring Solver",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "planning_scheduling",
    "description": "Compute exact minimum parallel workers or rooms required to schedule overlapping [start, end] tasks greedily.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Greedy Earliest-Finish Interval Graph Coloring"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["intervals"],
        "properties": {"intervals": {"type": "array", "minItems": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["min_resources_required", "peak_overlap"],
        "properties": {"min_resources_required": {"type": "integer"}, "peak_overlap": {"type": "integer"}},
    },
})
def interval_partition_rooms(intervals: list[list[float]]) -> dict[str, Any]:
    """Compute minimum rooms/workers required across overlapping intervals."""
    ordered = sorted((float(a), float(b)) for a, b in intervals)
    heap: list[float] = []
    for start, end in ordered:
        if end < start:
            raise ValueError(f"Invalid interval [{start}, {end}].")
        if heap and heap[0] <= start:
            heapq.heappop(heap)
        heapq.heappush(heap, end)
    return {"min_resources_required": len(heap), "peak_overlap": len(heap)}
