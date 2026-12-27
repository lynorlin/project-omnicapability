"""Phase 7 expanded verified capabilities for Reasoning & Optimization."""

from __future__ import annotations

from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "reasoning.search.levenshtein_edit_ops",
    "name": "Levenshtein Edit Distance & Step-by-Step Script Alignment",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "search_graphs",
    "description": "Compute minimum Wagner-Fischer Levenshtein edit distance and explicit match/substitute/insert/delete edit sequence.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Wagner-Fischer Dynamic Programming String Edit Distance"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["source_text", "target_text"],
        "properties": {"source_text": {"type": "string", "minLength": 1}, "target_text": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["distance", "operations"],
        "properties": {"distance": {"type": "integer"}, "operations": {"type": "array"}},
    },
})
def levenshtein_edit_ops(source_text: str, target_text: str) -> dict[str, Any]:
    """Compute optimal edit distance and operation trace via DP backtrace."""
    n, m = len(source_text), len(target_text)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        dp[i][0] = i
    for j in range(m + 1):
        dp[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost = 0 if source_text[i - 1] == target_text[j - 1] else 1
            dp[i][j] = min(dp[i - 1][j] + 1, dp[i][j - 1] + 1, dp[i - 1][j - 1] + cost)
    ops: list[str] = []
    i, j = n, m
    while i > 0 or j > 0:
        if i > 0 and j > 0 and source_text[i - 1] == target_text[j - 1]:
            ops.append(f"keep:{source_text[i - 1]}")
            i -= 1
            j -= 1
        elif i > 0 and j > 0 and dp[i][j] == dp[i - 1][j - 1] + 1:
            ops.append(f"sub:{source_text[i - 1]}->{target_text[j - 1]}")
            i -= 1
            j -= 1
        elif i > 0 and dp[i][j] == dp[i - 1][j] + 1:
            ops.append(f"del:{source_text[i - 1]}")
            i -= 1
        else:
            ops.append(f"ins:{target_text[j - 1]}")
            j -= 1
    ops.reverse()
    return {"distance": dp[n][m], "operations": ops}


@capability_tool({
    "tool_id": "reasoning.constraints.exact_cover_subset_sum",
    "name": "Exact Positive-Integer Subset-Sum DP Witness Solver",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "constraints_lp",
    "description": "Solve whether a positive integer subset sums exactly to target S via dynamic programming and return witness subset.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Exact Pseudopolynomial Subset-Sum DP Reconstruction"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["numbers", "target"],
        "properties": {
            "numbers": {"type": "array", "minItems": 1, "items": {"type": "integer", "minimum": 1}},
            "target": {"type": "integer", "minimum": 1, "maximum": 100000},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["feasible", "witness_subset"],
        "properties": {"feasible": {"type": "boolean"}, "witness_subset": {"type": "array", "items": {"type": "integer"}}},
    },
})
def exact_cover_subset_sum(numbers: list[int], target: int) -> dict[str, Any]:
    """Find an exact subset summing to target via reachable-sum parent map."""
    reachable: dict[int, tuple[int, int] | None] = {0: None}
    for idx, num in enumerate(numbers):
        for s in sorted(list(reachable.keys()), reverse=True):
            nxt = s + num
            if nxt <= target and nxt not in reachable:
                reachable[nxt] = (s, idx)
    if target not in reachable:
        return {"feasible": False, "witness_subset": []}
    witness: list[int] = []
    cur = target
    while cur > 0:
        prev, idx = reachable[cur]  # type: ignore[misc]
        witness.append(numbers[idx])
        cur = prev
    witness.reverse()
    return {"feasible": True, "witness_subset": witness}


@capability_tool({
    "tool_id": "reasoning.probabilistic.markov_absorption_steps",
    "name": "Absorbing Markov Chain Fundamental Matrix & Expected Steps Solver",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "probabilistic_decision",
    "description": "Given transient transition submatrix Q and absorbing matrix R, compute fundamental N=(I-Q)^(-1), expected steps, and absorption probs.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Kemeny & Snell Finite Absorbing Markov Chains"],
    "dependencies": ["numpy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["q_matrix", "r_matrix"],
        "properties": {"q_matrix": {"type": "array", "minItems": 1}, "r_matrix": {"type": "array", "minItems": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["expected_steps", "absorption_probabilities"],
        "properties": {"expected_steps": {"type": "array"}, "absorption_probabilities": {"type": "array"}},
    },
})
def markov_absorption_steps(q_matrix: list[list[float]], r_matrix: list[list[float]]) -> dict[str, Any]:
    """Solve absorbing Markov expected hitting times and terminal probabilities."""
    import numpy as np

    q = np.asarray(q_matrix, dtype=np.float64)
    r = np.asarray(r_matrix, dtype=np.float64)
    if q.ndim != 2 or q.shape[0] != q.shape[1] or r.shape[0] != q.shape[0]:
        raise ValueError("Q must be square NxN matching R's N rows.")
    n_mat = np.linalg.inv(np.eye(q.shape[0]) - q)
    steps = n_mat.sum(axis=1)
    b_mat = n_mat @ r
    return {
        "expected_steps": [round(float(x), 5) for x in steps],
        "absorption_probabilities": [[round(float(x), 5) for x in row] for row in b_mat],
    }


@capability_tool({
    "tool_id": "reasoning.decision.condorcet_pairwise_winner",
    "name": "Condorcet Pairwise Tournament Preference Matrix & Winner Solver",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "probabilistic_decision",
    "description": "Compute pairwise head-to-head ballot wins across ranked choices and detect strict Condorcet winner or cycle.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Condorcet (1785) Pairwise Majority Social Choice Criterion"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["ballots"],
        "properties": {"ballots": {"type": "array", "minItems": 1, "items": {"type": "array", "minItems": 2, "items": {"type": "string"}}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["condorcet_winner", "has_winner", "pairwise_wins"],
        "properties": {"condorcet_winner": {"type": ["string", "null"]}, "has_winner": {"type": "boolean"}, "pairwise_wins": {"type": "object"}},
    },
})
def condorcet_pairwise_winner(ballots: list[list[str]]) -> dict[str, Any]:
    """Identify strict pairwise majority Condorcet winner over ranked ballots."""
    cands = sorted({c for b in ballots for c in b})
    wins: dict[str, int] = {c: 0 for c in cands}
    for a in cands:
        for b in cands:
            if a == b:
                continue
            a_over_b = sum(1 for bal in ballots if bal.index(a) < bal.index(b))
            b_over_a = len(ballots) - a_over_b
            if a_over_b > b_over_a:
                wins[a] += 1
    needed = len(cands) - 1
    winner = next((c for c, w in wins.items() if w == needed), None)
    return {"condorcet_winner": winner, "has_winner": winner is not None, "pairwise_wins": wins}
