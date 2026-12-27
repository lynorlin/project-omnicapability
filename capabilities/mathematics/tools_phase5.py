"""Phase 5 expanded verified capabilities for Mathematics & Engineering."""

from __future__ import annotations

import math
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "math.probability.markov_steady_state",
    "name": "Finite Markov Chain Stationary Distribution Solver",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "probability_statistics",
    "description": "Compute stationary distribution pi satisfying pi @ P = pi for a row-stochastic Markov transition matrix via NumPy.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Linear Algebra Markov Stationary Distribution"],
    "dependencies": ["numpy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["transition_matrix"],
        "properties": {"transition_matrix": {"type": "array", "minItems": 2}},
    },
    "output_schema": {
        "type": "object",
        "required": ["stationary_distribution", "row_sums_valid"],
        "properties": {"stationary_distribution": {"type": "array", "items": {"type": "number"}}, "row_sums_valid": {"type": "boolean"}},
    },
})
def markov_steady_state(transition_matrix: list[list[float]]) -> dict[str, Any]:
    """Solve pi @ P = pi with sum(pi) = 1 cleanly via least-squares linear system."""
    import numpy as np

    p = np.asarray(transition_matrix, dtype=np.float64)
    if p.ndim != 2 or p.shape[0] != p.shape[1]:
        raise ValueError("transition_matrix must be square.")
    row_ok = bool(np.allclose(p.sum(axis=1), 1.0, atol=1e-4))
    n = p.shape[0]
    a = np.vstack([p.T - np.eye(n), np.ones(n)])
    b = np.zeros(n + 1)
    b[-1] = 1.0
    pi, _, _, _ = np.linalg.lstsq(a, b, rcond=None)
    return {"stationary_distribution": [round(float(x), 6) for x in pi], "row_sums_valid": row_ok}


@capability_tool({
    "tool_id": "math.calculus.newton_raphson_root",
    "name": "Symbolic Derivative Newton-Raphson Scalar Root Finder",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "numerical_methods",
    "description": "Differentiate scalar expression f(x) via SymPy and run Newton-Raphson iterations from initial_x cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SymPy Exact Derivative Newton-Raphson"],
    "dependencies": ["sympy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["expression", "initial_x"],
        "properties": {
            "expression": {"type": "string", "minLength": 1},
            "initial_x": {"type": "number"},
            "tol": {"type": "number", "minimum": 1e-12},
            "max_iter": {"type": "integer", "minimum": 1, "maximum": 100},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["root", "residual", "iterations", "converged"],
        "properties": {"root": {"type": "number"}, "residual": {"type": "number"}, "iterations": {"type": "integer"}, "converged": {"type": "boolean"}},
    },
})
def newton_raphson_root(
    expression: str, initial_x: float, tol: float = 1e-9, max_iter: int = 40
) -> dict[str, Any]:
    """Find a scalar root cleanly using analytical derivative via SymPy."""
    import sympy as sp

    x = sp.Symbol("x")
    expr = sp.sympify(expression)
    dexpr = sp.diff(expr, x)
    cur = float(initial_x)
    it = 0
    converged = False
    for it in range(1, max_iter + 1):
        fv = float(expr.subs(x, cur))
        if abs(fv) <= tol:
            converged = True
            break
        dfv = float(dexpr.subs(x, cur))
        if abs(dfv) < 1e-14:
            raise ValueError("Zero derivative encountered during Newton-Raphson.")
        nxt = cur - fv / dfv
        cur = nxt
        if abs(float(expr.subs(x, cur))) <= tol:
            converged = True
            break
    res = abs(float(expr.subs(x, cur)))
    return {"root": round(cur, 8), "residual": res, "iterations": it, "converged": converged}


@capability_tool({
    "tool_id": "math.geometry.point_in_polygon_wn",
    "name": "Winding-Number 2D Point-in-Polygon Inclusion Test",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "geometry_units",
    "description": "Determine whether a 2D test point lies inside an arbitrary simple polygon using Dan Sunday's winding number algorithm.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Dan Sunday Exact 2D Winding Number Algorithm"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["point", "polygon"],
        "properties": {
            "point": {"type": "array", "minItems": 2, "maxItems": 2, "items": {"type": "number"}},
            "polygon": {"type": "array", "minItems": 3},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["inside", "winding_number"],
        "properties": {"inside": {"type": "boolean"}, "winding_number": {"type": "integer"}},
    },
})
def point_in_polygon_wn(point: list[float], polygon: list[list[float]]) -> dict[str, Any]:
    """Compute exact 2D polygon inclusion via signed winding number."""
    px, py = float(point[0]), float(point[1])
    wn = 0
    n = len(polygon)

    def _is_left(x0: float, y0: float, x1: float, y1: float) -> float:
        return (x1 - x0) * (py - y0) - (px - x0) * (y1 - y0)

    for i in range(n):
        x0, y0 = float(polygon[i][0]), float(polygon[i][1])
        x1, y1 = float(polygon[(i + 1) % n][0]), float(polygon[(i + 1) % n][1])
        if y0 <= py:
            if y1 > py and _is_left(x0, y0, x1, y1) > 0:
                wn += 1
        elif y1 <= py and _is_left(x0, y0, x1, y1) < 0:
            wn -= 1
    return {"inside": wn != 0, "winding_number": wn}
