"""Phase 7 expanded verified capabilities for Mathematics & Engineering."""

from __future__ import annotations

import math
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "math.symbolic.matrix_determinant_trace_inv",
    "name": "Exact Square Matrix Determinant, Trace & Inverse Solver",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "symbolic_calculus",
    "description": "Compute exact trace, determinant, and inverse matrix (when invertible) via NumPy linear algebra.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Linear Algebra Matrix Determinant & Invertibility"],
    "dependencies": ["numpy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["matrix"],
        "properties": {"matrix": {"type": "array", "minItems": 2}},
    },
    "output_schema": {
        "type": "object",
        "required": ["determinant", "trace", "invertible", "inverse"],
        "properties": {"determinant": {"type": "number"}, "trace": {"type": "number"}, "invertible": {"type": "boolean"}, "inverse": {"type": ["array", "null"]}},
    },
})
def matrix_determinant_trace_inv(matrix: list[list[float]]) -> dict[str, Any]:
    """Calculate matrix trace, determinant, and inverse cleanly via NumPy."""
    import numpy as np

    a = np.asarray(matrix, dtype=np.float64)
    if a.ndim != 2 or a.shape[0] != a.shape[1]:
        raise ValueError("Matrix must be square 2D.")
    det = float(np.linalg.det(a))
    tr = float(np.trace(a))
    inv = None
    inv_ok = abs(det) > 1e-10
    if inv_ok:
        inv = [[round(float(x), 6) for x in row] for row in np.linalg.inv(a)]
    return {"determinant": round(det, 6), "trace": round(tr, 6), "invertible": inv_ok, "inverse": inv}


@capability_tool({
    "tool_id": "math.numerical.trapezoidal_cumul_integral",
    "name": "Composite Trapezoidal Cumulative Definite Integrator",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "numerical_geometry",
    "description": "Compute running cumulative definite integral sequence and total integral area over (x, y) samples via SciPy.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SciPy cumulative_trapezoid Numerical Integration"],
    "dependencies": ["scipy", "numpy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["x", "y"],
        "properties": {"x": {"type": "array", "minItems": 2, "items": {"type": "number"}}, "y": {"type": "array", "minItems": 2, "items": {"type": "number"}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["cumulative", "total_area"],
        "properties": {"cumulative": {"type": "array"}, "total_area": {"type": "number"}},
    },
})
def trapezoidal_cumul_integral(x: list[float], y: list[float]) -> dict[str, Any]:
    """Compute cumulative trapezoidal integral cleanly via SciPy."""
    import numpy as np
    from scipy.integrate import cumulative_trapezoid

    if len(x) != len(y):
        raise ValueError("x and y arrays must share equal length.")
    xv = np.asarray(x, dtype=np.float64)
    if np.any(np.diff(xv) <= 0):
        raise ValueError("x coordinates must be strictly increasing.")
    cum = cumulative_trapezoid(np.asarray(y, dtype=np.float64), xv, initial=0.0)
    vals = [round(float(v), 6) for v in cum]
    return {"cumulative": vals, "total_area": vals[-1]}


@capability_tool({
    "tool_id": "math.engineering.parallel_resistors_thermal",
    "name": "Parallel Resistor Network Equivalent Resistance & Power",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "engineering_units",
    "description": "Calculate equivalent parallel resistance R_eq, total supply current, and thermal power dissipation V^2 / R_eq.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["DC Parallel Ohm's Law Circuit Analysis"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["resistors_ohm", "voltage_v"],
        "properties": {
            "resistors_ohm": {"type": "array", "minItems": 1, "items": {"type": "number", "minimum": 0.01}},
            "voltage_v": {"type": "number", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["equivalent_ohm", "total_current_a", "total_power_w"],
        "properties": {"equivalent_ohm": {"type": "number"}, "total_current_a": {"type": "number"}, "total_power_w": {"type": "number"}},
    },
})
def parallel_resistors_thermal(resistors_ohm: list[float], voltage_v: float) -> dict[str, Any]:
    """Solve parallel DC resistor network current and Joule heat."""
    inv_sum = sum(1.0 / r for r in resistors_ohm)
    r_eq = 1.0 / inv_sum
    i_tot = voltage_v / r_eq
    p_tot = voltage_v * i_tot
    return {"equivalent_ohm": round(r_eq, 6), "total_current_a": round(i_tot, 6), "total_power_w": round(p_tot, 6)}


@capability_tool({
    "tool_id": "math.probability.poisson_tail_probs",
    "name": "Exact Poisson Distribution PMF, CDF & Upper Tail Calculator",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "numerical_geometry",
    "description": "Compute exact Poisson probability P(X=k), cumulative P(X<=k), and exceedance P(X>k) for event rate lambda.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Poisson Counting Process Probability Distribution"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["lam", "k"],
        "properties": {"lam": {"type": "number", "minimum": 0.01, "maximum": 100}, "k": {"type": "integer", "minimum": 0, "maximum": 200}},
    },
    "output_schema": {
        "type": "object",
        "required": ["pmf", "cdf_le_k", "upper_gt_k"],
        "properties": {"pmf": {"type": "number"}, "cdf_le_k": {"type": "number"}, "upper_gt_k": {"type": "number"}},
    },
})
def poisson_tail_probs(lam: float, k: int) -> dict[str, Any]:
    """Compute exact Poisson probabilities cleanly via math.exp/factorial."""
    e_l = math.exp(-lam)
    pmf = e_l * (lam ** k) / math.factorial(k)
    cdf = sum(e_l * (lam ** i) / math.factorial(i) for i in range(k + 1))
    cdf = min(1.0, cdf)
    return {"pmf": round(pmf, 6), "cdf_le_k": round(cdf, 6), "upper_gt_k": round(max(0.0, 1.0 - cdf), 6)}
