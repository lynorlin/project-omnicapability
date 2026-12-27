"""Phase 6 expanded verified capabilities for Reasoning & Optimization."""

from __future__ import annotations

import bisect
import math
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "reasoning.graph.topological_sources_sinks",
    "name": "DAG Topological Lexicographical Sort & Source/Sink Classifier",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "search_planning",
    "description": "Compute lexicographically smallest topological sort of a directed graph and identify source/sink vertices.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Kahn Lexicographical Topological Order"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["nodes", "edges"],
        "properties": {"nodes": {"type": "array", "minItems": 1, "items": {"type": "string"}}, "edges": {"type": "array"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["acyclic", "order", "sources", "sinks"],
        "properties": {"acyclic": {"type": "boolean"}, "order": {"type": "array"}, "sources": {"type": "array"}, "sinks": {"type": "array"}},
    },
})
def topological_sources_sinks(nodes: list[str], edges: list[list[str]]) -> dict[str, Any]:
    """Produce lexicographically smallest topological order over DAG edges."""
    import heapq

    adj: dict[str, list[str]] = {n: [] for n in nodes}
    indeg: dict[str, int] = {n: 0 for n in nodes}
    outdeg: dict[str, int] = {n: 0 for n in nodes}
    for u, v in edges:
        adj[u].append(v)
        indeg[v] += 1
        outdeg[u] += 1
    sources = sorted(n for n, d in indeg.items() if d == 0)
    sinks = sorted(n for n, d in outdeg.items() if d == 0)
    heap = list(sources)
    heapq.heapify(heap)
    order: list[str] = []
    while heap:
        u = heapq.heappop(heap)
        order.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                heapq.heappush(heap, v)
    return {"acyclic": len(order) == len(nodes), "order": order, "sources": sources, "sinks": sinks}


@capability_tool({
    "tool_id": "reasoning.decision.borda_rank_aggregate",
    "name": "Borda Count & Majority Social-Choice Rank Aggregator",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "decision_analysis",
    "description": "Aggregate ranked preference ballots using Borda count scoring and report consensus winner.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Borda (1781) Positional Voting Aggregation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["ballots"],
        "properties": {"ballots": {"type": "array", "minItems": 1, "items": {"type": "array", "minItems": 2, "items": {"type": "string"}}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["winner", "scores"],
        "properties": {"winner": {"type": "string"}, "scores": {"type": "object"}},
    },
})
def borda_rank_aggregate(ballots: list[list[str]]) -> dict[str, Any]:
    """Compute positional Borda count scores across preference rankings."""
    scores: dict[str, int] = {}
    for b in ballots:
        m = len(b)
        for idx, cand in enumerate(b):
            scores[cand] = scores.get(cand, 0) + (m - 1 - idx)
    ordered = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))
    return {"winner": ordered[0][0], "scores": dict(ordered)}


@capability_tool({
    "tool_id": "reasoning.probabilistic.entropy_kl_divergence",
    "name": "Discrete Shannon Entropy & KL Divergence Calculator",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "probabilistic",
    "description": "Compute Shannon entropy H(P), cross-entropy, and Kullback-Leibler divergence D_KL(P || Q) in bits cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Cover & Thomas Elements of Information Theory"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["p", "q"],
        "properties": {
            "p": {"type": "array", "minItems": 2, "items": {"type": "number", "minimum": 0}},
            "q": {"type": "array", "minItems": 2, "items": {"type": "number", "minimum": 1e-12}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["entropy_bits", "kl_divergence_bits"],
        "properties": {"entropy_bits": {"type": "number"}, "kl_divergence_bits": {"type": "number"}},
    },
})
def entropy_kl_divergence(p: list[float], q: list[float]) -> dict[str, Any]:
    """Calculate discrete entropy and KL divergence in base-2 bits."""
    if len(p) != len(q):
        raise ValueError("Distributions p and q must have identical support size.")
    sp_v, sq_v = sum(p), sum(q)
    pn = [x / sp_v for x in p]
    qn = [x / sq_v for x in q]
    h = -sum(pi * math.log2(pi) for pi in pn if pi > 0)
    kl = sum(pi * math.log2(pi / qi) for pi, qi in zip(pn, qn) if pi > 0)
    return {"entropy_bits": round(h, 5), "kl_divergence_bits": round(kl, 5)}


@capability_tool({
    "tool_id": "reasoning.scheduling.weighted_interval_dp",
    "name": "Weighted Interval Maximum-Value DP Scheduler",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "planning_scheduling",
    "description": "Solve exact maximum-value set of non-overlapping [start, end, weight] jobs via DP + binary search.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Kleinberg & Tardos Weighted Interval Scheduling DP"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["jobs"],
        "properties": {
            "jobs": {
                "type": "array",
                "minItems": 1,
                "items": {"type": "object", "required": ["id", "start", "end", "weight"]},
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["max_weight", "selected_ids"],
        "properties": {"max_weight": {"type": "number"}, "selected_ids": {"type": "array", "items": {"type": "string"}}},
    },
})
def weighted_interval_dp(jobs: list[dict[str, Any]]) -> dict[str, Any]:
    """Select non-overlapping jobs maximizing total weight via O(n log n) DP."""
    ordered = sorted(jobs, key=lambda j: float(j["end"]))
    ends = [float(j["end"]) for j in ordered]
    n = len(ordered)
    dp = [0.0] * (n + 1)
    chosen = [False] * n
    prev_idx = [-1] * n
    for i, j in enumerate(ordered):
        p = bisect.bisect_right(ends, float(j["start"]), 0, i) - 1
        prev_idx[i] = p
        take = float(j["weight"]) + (dp[p + 1] if p >= 0 else 0.0)
        skip = dp[i]
        if take >= skip:
            dp[i + 1] = take
            chosen[i] = True
        else:
            dp[i + 1] = skip
    sel: list[str] = []
    i = n - 1
    while i >= 0:
        if chosen[i]:
            sel.append(str(ordered[i]["id"]))
            i = prev_idx[i]
        else:
            i -= 1
    sel.reverse()
    return {"max_weight": round(dp[n], 4), "selected_ids": sel}
