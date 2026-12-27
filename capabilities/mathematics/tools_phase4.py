"""Phase 4 expanded verified capabilities for Mathematics & Engineering."""

from __future__ import annotations

import math
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "math.linalg.cholesky_spd_check",
    "name": "Cholesky Symmetric Positive-Definite & Log-Det Analyzer",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "linear_algebra",
    "description": "Test matrix symmetry and attempt Cholesky decomposition L @ L.T via NumPy, returning log-determinant when SPD.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Golub & Van Loan Cholesky Factorization"],
    "dependencies": ["numpy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["matrix"],
        "properties": {"matrix": {"type": "array", "minItems": 1, "items": {"type": "array", "minItems": 1, "items": {"type": "number"}}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["is_spd", "symmetric", "log_det"],
        "properties": {"is_spd": {"type": "boolean"}, "symmetric": {"type": "boolean"}, "log_det": {"type": ["number", "null"]}},
    },
})
def cholesky_spd_check(matrix: list[list[float]]) -> dict[str, Any]:
    """Verify matrix SPD property via Cholesky decomposition."""
    import numpy as np

    a = np.asarray(matrix, dtype=np.float64)
    if a.ndim != 2 or a.shape[0] != a.shape[1]:
        raise ValueError("Matrix must be square.")
    sym = bool(np.allclose(a, a.T, atol=1e-8))
    if not sym:
        return {"is_spd": False, "symmetric": False, "log_det": None}
    try:
        l_mat = np.linalg.cholesky(a)
        log_det = 2.0 * float(np.sum(np.log(np.diag(l_mat))))
        return {"is_spd": True, "symmetric": True, "log_det": round(log_det, 6)}
    except np.linalg.LinAlgError:
        return {"is_spd": False, "symmetric": True, "log_det": None}


@capability_tool({
    "tool_id": "math.numerical.simpson_tabular_integrate",
    "name": "Tabular Data Simpson & Trapezoidal Integrator",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "numerical_methods",
    "description": "Integrate experimental (x, y) sample arrays using SciPy Simpson and Trapezoidal quadrature rules.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SciPy integrate.simpson & trapezoid"],
    "dependencies": ["scipy", "numpy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["x", "y"],
        "properties": {
            "x": {"type": "array", "minItems": 3, "items": {"type": "number"}},
            "y": {"type": "array", "minItems": 3, "items": {"type": "number"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["simpson_integral", "trapezoid_integral"],
        "properties": {"simpson_integral": {"type": "number"}, "trapezoid_integral": {"type": "number"}},
    },
})
def simpson_tabular_integrate(x: list[float], y: list[float]) -> dict[str, Any]:
    """Numerically integrate discrete tabular curves cleanly."""
    from scipy.integrate import simpson, trapezoid

    if len(x) != len(y) or len(x) < 3:
        raise ValueError("x and y must share equal length >= 3.")
    simp = float(simpson(y, x=x))
    trap = float(trapezoid(y, x=x))
    return {"simpson_integral": round(simp, 6), "trapezoid_integral": round(trap, 6)}


@capability_tool({
    "tool_id": "math.engineering.heat_conduction_fourier",
    "name": "Multi-Layer 1D Fourier Steady-State Heat Transfer",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "engineering_physics",
    "description": "Compute composite slab thermal resistance R_total and steady-state Fourier heat transfer watts across material layers.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Incropera & DeWitt Fundamentals of Heat Transfer"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["area_m2", "delta_t_k", "layers"],
        "properties": {
            "area_m2": {"type": "number", "minimum": 0.0001},
            "delta_t_k": {"type": "number"},
            "layers": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["thickness_m", "k_w_mk"]}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["r_total_k_w", "heat_rate_w"],
        "properties": {"r_total_k_w": {"type": "number"}, "heat_rate_w": {"type": "number"}},
    },
})
def heat_conduction_fourier(area_m2: float, delta_t_k: float, layers: list[dict[str, float]]) -> dict[str, Any]:
    """Calculate multi-layer composite wall Fourier conduction rate."""
    r_tot = sum(float(l["thickness_m"]) / (float(l["k_w_mk"]) * area_m2) for l in layers)
    if r_tot <= 0:
        raise ValueError("Total thermal resistance must be positive.")
    return {"r_total_k_w": round(r_tot, 6), "heat_rate_w": round(delta_t_k / r_tot, 4)}
