"""SciPy & SymPy advanced numerical/symbolic capabilities for Mathematics & Engineering."""

from __future__ import annotations

from typing import Any

import numpy as np
import sympy as sp
from scipy import integrate, optimize, signal

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "math.numerical.scipy_quad_integrate",
    "name": "SciPy Adaptive Gauss-Kronrod Numerical Integrator",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "numerical_geometry",
    "description": "Numerically integrate a mathematical expression over [lower, upper] using SciPy QUADPACK without eval().",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SciPy integrate.quad (QUADPACK)", "SymPy lambdify"],
    "dependencies": ["scipy", "sympy"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["expression", "lower", "upper"],
        "properties": {
            "expression": {"type": "string", "minLength": 1},
            "lower": {"type": "number"},
            "upper": {"type": "number"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["integral", "abs_error"],
        "properties": {"integral": {"type": "number"}, "abs_error": {"type": "number"}},
    },
})
def scipy_quad_integrate(expression: str, lower: float, upper: float) -> dict[str, Any]:
    x = sp.Symbol("x")
    expr = sp.sympify(expression)
    fn = sp.lambdify(x, expr, modules=["numpy"])
    val, err = integrate.quad(fn, lower, upper)
    return {"integral": round(float(val), 8), "abs_error": float(err)}


@capability_tool({
    "tool_id": "math.optimization.scipy_curve_fit",
    "name": "SciPy Nonlinear Least-Squares Exponential Curve Fit",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "numerical_geometry",
    "description": "Fit y = a * exp(b * x) + c to observed (x, y) coordinates via SciPy Levenberg-Marquardt nonlinear least squares.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SciPy optimize.curve_fit"],
    "dependencies": ["scipy", "numpy"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["x", "y"],
        "properties": {
            "x": {"type": "array", "items": {"type": "number"}, "minItems": 4},
            "y": {"type": "array", "items": {"type": "number"}, "minItems": 4},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["params", "rmse"],
        "properties": {"params": {"type": "object"}, "rmse": {"type": "number"}},
    },
})
def scipy_curve_fit(x: list[float], y: list[float]) -> dict[str, Any]:
    xa, ya = np.array(x, dtype=float), np.array(y, dtype=float)

    def model(xv: np.ndarray, a: float, b: float, c: float) -> np.ndarray:
        return a * np.exp(b * xv) + c

    popt, _ = optimize.curve_fit(model, xa, ya, p0=(1.0, 0.1, 0.0), maxfev=5000)
    preds = model(xa, *popt)
    rmse = float(np.sqrt(np.mean((ya - preds) ** 2)))
    return {
        "params": {"a": round(float(popt[0]), 6), "b": round(float(popt[1]), 6), "c": round(float(popt[2]), 6)},
        "rmse": round(rmse, 6),
    }


@capability_tool({
    "tool_id": "math.signal.scipy_butter_lowpass",
    "name": "SciPy Zero-Phase Butterworth Low-Pass Filter",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "numerical_geometry",
    "description": "Design and apply a zero-phase digital Butterworth low-pass filter (filtfilt) to smooth high-frequency signal noise.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SciPy signal.butter & filtfilt"],
    "dependencies": ["scipy", "numpy"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["samples", "sample_rate_hz", "cutoff_hz"],
        "properties": {
            "samples": {"type": "array", "items": {"type": "number"}, "minItems": 16},
            "sample_rate_hz": {"type": "number", "exclusiveMinimum": 0},
            "cutoff_hz": {"type": "number", "exclusiveMinimum": 0},
            "order": {"type": "integer", "minimum": 1, "maximum": 6},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["filtered", "variance_reduction_pct"],
        "properties": {"filtered": {"type": "array"}, "variance_reduction_pct": {"type": "number"}},
    },
})
def scipy_butter_lowpass(
    samples: list[float], sample_rate_hz: float, cutoff_hz: float, order: int = 2
) -> dict[str, Any]:
    nyq = 0.5 * sample_rate_hz
    if cutoff_hz >= nyq:
        raise ValueError("cutoff_hz must be < Nyquist frequency (sample_rate_hz / 2).")
    b, a = signal.butter(order, cutoff_hz / nyq, btype="low")
    arr = np.array(samples, dtype=float)
    filt = signal.filtfilt(b, a, arr)
    v_in = float(np.var(arr))
    v_out = float(np.var(filt))
    red = ((v_in - v_out) / v_in * 100.0) if v_in > 0 else 0.0
    return {"filtered": [round(float(v), 5) for v in filt], "variance_reduction_pct": round(red, 2)}


@capability_tool({
    "tool_id": "math.symbolic.sympy_taylor_series",
    "name": "SymPy Symbolic Taylor Series Expander",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "symbolic_calculus",
    "description": "Compute exact symbolic Taylor polynomial expansion of an expression around x0 up to degree N via SymPy.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SymPy Expr.series"],
    "dependencies": ["sympy"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["expression", "order"],
        "properties": {
            "expression": {"type": "string", "minLength": 1},
            "x0": {"type": "number"},
            "order": {"type": "integer", "minimum": 1, "maximum": 12},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["polynomial"],
        "properties": {"polynomial": {"type": "string"}},
    },
})
def sympy_taylor_series(expression: str, order: int = 4, x0: float = 0.0) -> dict[str, Any]:
    x = sp.Symbol("x")
    expr = sp.sympify(expression)
    ser = expr.series(x, x0, order + 1).removeO()
    return {"polynomial": str(ser)}


@capability_tool({
    "tool_id": "math.symbolic.sympy_matrix_rref",
    "name": "SymPy Exact Matrix RREF & Rank Solver",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "symbolic_calculus",
    "description": "Compute exact Reduced Row Echelon Form (RREF), pivot columns, and matrix rank using SymPy rational arithmetic.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SymPy Matrix.rref"],
    "dependencies": ["sympy"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["matrix"],
        "properties": {"matrix": {"type": "array", "items": {"type": "array"}, "minItems": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["rref", "pivots", "rank"],
        "properties": {"rref": {"type": "array"}, "pivots": {"type": "array"}, "rank": {"type": "integer"}},
    },
})
def sympy_matrix_rref(matrix: list[list[Any]]) -> dict[str, Any]:
    m = sp.Matrix(matrix)
    rref_mat, pivots = m.rref()
    rows = [[str(rref_mat[r, c]) for c in range(rref_mat.cols)] for r in range(rref_mat.rows)]
    return {"rref": rows, "pivots": list(pivots), "rank": len(pivots)}
