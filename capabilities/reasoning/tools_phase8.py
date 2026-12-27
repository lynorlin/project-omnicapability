"""Phase 8 expanded verified capabilities for Reasoning & Optimization."""

from __future__ import annotations

import math
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "reasoning.search_graphs.longest_common_subseq_dp",
    "name": "Dynamic Programming Longest Common Subsequence (LCS) Solver",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "search_graphs",
    "description": "Compute exact Longest Common Subsequence length and reconstructed sequence between two token/item lists.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["CLRS Dynamic Programming Longest Common Subsequence"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["seq_a", "seq_b"],
        "properties": {"seq_a": {"type": "array", "minItems": 1}, "seq_b": {"type": "array", "minItems": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["lcs_length", "lcs_sequence"],
        "properties": {"lcs_length": {"type": "integer"}, "lcs_sequence": {"type": "array"}},
    },
})
def longest_common_subseq_dp(seq_a: list[Any], seq_b: list[Any]) -> dict[str, Any]:
    """Solve exact LCS length and witness sequence via O(nm) DP."""
    n, m = len(seq_a), len(seq_b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n):
        for j in range(m):
            dp[i + 1][j + 1] = dp[i][j] + 1 if seq_a[i] == seq_b[j] else max(dp[i][j + 1], dp[i + 1][j])
    out: list[Any] = []
    i, j = n, m
    while i > 0 and j > 0:
        if seq_a[i - 1] == seq_b[j - 1]:
            out.append(seq_a[i - 1])
            i -= 1
            j -= 1
        elif dp[i - 1][j] >= dp[i][j - 1]:
            i -= 1
        else:
            j -= 1
    out.reverse()
    return {"lcs_length": dp[n][m], "lcs_sequence": out}


@capability_tool({
    "tool_id": "reasoning.constraints_lp.activity_selection_greedy",
    "name": "Earliest-Finish Unweighted Interval Activity Selector",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "constraints_lp",
    "description": "Find maximum cardinality non-overlapping activity schedule via greedy earliest-finish ordering.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["CLRS Greedy Activity-Selection Proof"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["activities"],
        "properties": {"activities": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["id", "start", "end"]}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["selected_ids", "count"],
        "properties": {"selected_ids": {"type": "array"}, "count": {"type": "integer"}},
    },
})
def activity_selection_greedy(activities: list[dict[str, Any]]) -> dict[str, Any]:
    """Select maximum set of mutually compatible intervals cleanly."""
    ordered = sorted(activities, key=lambda a: (float(a["end"]), float(a["start"])))
    sel: list[str] = []
    last_end = float("-inf")
    for act in ordered:
        st, en = float(act["start"]), float(act["end"])
        if en < st:
            raise ValueError(f"Activity '{act['id']}' has end < start.")
        if st >= last_end:
            sel.append(str(act["id"]))
            last_end = en
    return {"selected_ids": sel, "count": len(sel)}


@capability_tool({
    "tool_id": "reasoning.probabilistic_decision.bayes_factor_evidence_update",
    "name": "Sequential Bayes-Factor Hypothesis Odds Updater",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "probabilistic_decision",
    "description": "Update prior hypothesis probability across sequential independent likelihood-ratio Bayes factors cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Jeffreys Log-Odds Bayesian Hypothesis Evidence Accumulation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["prior_prob", "bayes_factors"],
        "properties": {
            "prior_prob": {"type": "number", "minimum": 1e-6, "maximum": 0.999999},
            "bayes_factors": {"type": "array", "minItems": 1, "items": {"type": "number", "minimum": 1e-6}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["posterior_prob", "combined_bf", "log10_bf"],
        "properties": {"posterior_prob": {"type": "number"}, "combined_bf": {"type": "number"}, "log10_bf": {"type": "number"}},
    },
})
def bayes_factor_evidence_update(prior_prob: float, bayes_factors: list[float]) -> dict[str, Any]:
    """Chain sequential Bayes factor evidence odds cleanly."""
    odds = prior_prob / (1.0 - prior_prob)
    comb_bf = 1.0
    for bf in bayes_factors:
        comb_bf *= bf
        odds *= bf
    post = odds / (1.0 + odds)
    return {"posterior_prob": round(post, 6), "combined_bf": round(comb_bf, 5), "log10_bf": round(math.log10(comb_bf), 4)}


@capability_tool({
    "tool_id": "reasoning.search_graphs.kahns_cycle_witness_extract",
    "name": "Directed Graph Acyclicity & Explicit Cycle Witness Extractor",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "search_graphs",
    "description": "Check directed graph acyclicity and extract a concrete closed cycle path [u, ..., u] whenever a cycle exists.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Directed DFS 3-Color Cycle Witness Reconstruction"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["nodes", "edges"],
        "properties": {"nodes": {"type": "array", "minItems": 1}, "edges": {"type": "array"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["is_dag", "cycle_witness"],
        "properties": {"is_dag": {"type": "boolean"}, "cycle_witness": {"type": "array"}},
    },
})
def kahns_cycle_witness_extract(nodes: list[str], edges: list[list[str]]) -> dict[str, Any]:
    """Verify DAG property or return exact directed cycle witness."""
    adj: dict[str, list[str]] = {n: [] for n in nodes}
    for u, v in edges:
        adj.setdefault(u, []).append(v)
    color: dict[str, int] = {}
    stack: list[str] = []

    def _dfs(u: str) -> list[str] | None:
        color[u] = 1
        stack.append(u)
        for v in adj.get(u, []):
            c = color.get(v, 0)
            if c == 1:
                return stack[stack.index(v) :] + [v]
            if c == 0:
                res = _dfs(v)
                if res:
                    return res
        stack.pop()
        color[u] = 2
        return None

    for n in nodes:
        if color.get(n, 0) == 0:
            wit = _dfs(n)
            if wit:
                return {"is_dag": False, "cycle_witness": wit}
    return {"is_dag": True, "cycle_witness": []}
