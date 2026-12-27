"""Mathematics and Engineering department capabilities (SymPy, NumPy, SciPy, dimensional physics)."""

from __future__ import annotations

import math
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "math.symbolic.solve_equation",
    "name": "SymPy Symbolic Equation Solver",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "symbolic_calculus",
    "description": "Solve a symbolic algebraic equation (expr = 0) for a given variable using SymPy.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SymPy symbolic algebra engine"],
    "dependencies": ["sympy"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["expression", "variable"],
        "properties": {
            "expression": {"type": "string", "minLength": 1},
            "variable": {"type": "string", "minLength": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["solutions"],
        "properties": {"solutions": {"type": "array", "items": {"type": "string"}}},
    },
})
def solve_equation(expression: str, variable: str = "x") -> dict[str, Any]:
    import sympy as sp

    sym = sp.Symbol(variable)
    if "=" in expression:
        lhs_s, rhs_s = expression.split("=", 1)
        expr = sp.sympify(lhs_s) - sp.sympify(rhs_s)
    else:
        expr = sp.sympify(expression)
    sols = sp.solve(expr, sym)
    return {"solutions": [str(s) for s in sols]}


@capability_tool({
    "tool_id": "math.symbolic.calculus_diff_int",
    "name": "SymPy Symbolic Derivative & Integral",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "symbolic_calculus",
    "description": "Compute exact symbolic derivative or indefinite/definite integral of a mathematical expression via SymPy.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SymPy calculus"],
    "dependencies": ["sympy"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["expression", "variable", "operation"],
        "properties": {
            "expression": {"type": "string"},
            "variable": {"type": "string"},
            "operation": {"type": "string", "enum": ["diff", "integrate"]},
            "lower": {"type": "number"},
            "upper": {"type": "number"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["result"],
        "properties": {"result": {"type": "string"}},
    },
})
def calculus_diff_int(
    expression: str,
    variable: str,
    operation: str,
    lower: float | None = None,
    upper: float | None = None,
) -> dict[str, Any]:
    import sympy as sp

    sym = sp.Symbol(variable)
    expr = sp.sympify(expression)
    if operation == "diff":
        res = sp.diff(expr, sym)
    else:
        if lower is not None and upper is not None:
            res = sp.integrate(expr, (sym, lower, upper))
        else:
            res = sp.integrate(expr, sym)
    return {"result": str(sp.simplify(res))}


@capability_tool({
    "tool_id": "math.linear_algebra.matrix_solve_eigen",
    "name": "NumPy Linear System & Eigenvalue Solver",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "numerical_geometry",
    "description": "Compute determinant, eigenvalues, and solve linear system Ax = b for a square numeric matrix A using NumPy.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["NumPy linalg"],
    "dependencies": ["numpy"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["matrix_a"],
        "properties": {
            "matrix_a": {"type": "array", "items": {"type": "array", "items": {"type": "number"}}, "minItems": 1},
            "vector_b": {"type": "array", "items": {"type": "number"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["determinant", "eigenvalues_real", "solution_x"],
        "properties": {
            "determinant": {"type": "number"},
            "eigenvalues_real": {"type": "array"},
            "solution_x": {"type": ["array", "null"]},
        },
    },
})
def matrix_solve_eigen(matrix_a: list[list[float]], vector_b: list[float] | None = None) -> dict[str, Any]:
    import numpy as np

    a = np.array(matrix_a, dtype=float)
    det = float(np.linalg.det(a))
    eigvals = np.linalg.eigvals(a)
    sol = None
    if vector_b is not None and abs(det) > 1e-12:
        b = np.array(vector_b, dtype=float)
        sol = [round(float(v), 6) for v in np.linalg.solve(a, b)]
    return {
        "determinant": round(det, 6),
        "eigenvalues_real": [round(float(ev.real), 6) for ev in eigvals],
        "solution_x": sol,
    }


@capability_tool({
    "tool_id": "math.signal.fft_dominant_freq",
    "name": "Real FFT Dominant Frequency Analyzer",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "numerical_geometry",
    "description": "Compute real Fast Fourier Transform spectrum of a time-domain signal and return top dominant frequencies.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["NumPy rfft Cooley-Tukey FFT"],
    "dependencies": ["numpy"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["signal", "sample_rate_hz"],
        "properties": {
            "signal": {"type": "array", "items": {"type": "number"}, "minItems": 4},
            "sample_rate_hz": {"type": "number", "exclusiveMinimum": 0},
            "top_k": {"type": "integer", "minimum": 1, "maximum": 10},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["dominant_frequencies"],
        "properties": {"dominant_frequencies": {"type": "array"}},
    },
})
def fft_dominant_freq(signal: list[float], sample_rate_hz: float, top_k: int = 3) -> dict[str, Any]:
    import numpy as np

    arr = np.array(signal, dtype=float)
    arr = arr - np.mean(arr)
    spec = np.abs(np.fft.rfft(arr))
    freqs = np.fft.rfftfreq(len(arr), d=1.0 / sample_rate_hz)
    idxs = np.argsort(spec)[::-1][:top_k]
    peaks = [{"freq_hz": round(float(freqs[i]), 3), "magnitude": round(float(spec[i]), 3)} for i in idxs]
    return {"dominant_frequencies": peaks}


@capability_tool({
    "tool_id": "math.geometry.polygon_metrics",
    "name": "2D Polygon Area, Perimeter & Centroid",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "numerical_geometry",
    "description": "Calculate area, perimeter, and centroid of a simple 2D polygon using the Gauss shoelace formula.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Shoelace Polygon Area Formula"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["vertices"],
        "properties": {
            "vertices": {
                "type": "array",
                "minItems": 3,
                "items": {"type": "array", "items": {"type": "number"}, "minItems": 2, "maxItems": 2},
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["area", "perimeter", "centroid"],
        "properties": {"area": {"type": "number"}, "perimeter": {"type": "number"}, "centroid": {"type": "array"}},
    },
})
def polygon_metrics(vertices: list[list[float]]) -> dict[str, Any]:
    n = len(vertices)
    signed_area = 0.0
    cx = 0.0
    cy = 0.0
    perim = 0.0
    for i in range(n):
        x0, y0 = vertices[i]
        x1, y1 = vertices[(i + 1) % n]
        cross = x0 * y1 - x1 * y0
        signed_area += cross
        cx += (x0 + x1) * cross
        cy += (y0 + y1) * cross
        perim += math.hypot(x1 - x0, y1 - y0)
    signed_area *= 0.5
    if abs(signed_area) < 1e-12:
        return {"area": 0.0, "perimeter": round(perim, 5), "centroid": [0.0, 0.0]}
    return {
        "area": round(abs(signed_area), 5),
        "perimeter": round(perim, 5),
        "centroid": [round(cx / (6.0 * signed_area), 5), round(cy / (6.0 * signed_area), 5)],
    }


@capability_tool({
    "tool_id": "math.units.dimensional_convert",
    "name": "Engineering & SI Unit Converter",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "engineering_units",
    "description": "Convert values across SI and Imperial units for length, mass, temperature, energy, and pressure.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["NIST SI Unit Conversion Factors"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["value", "from_unit", "to_unit"],
        "properties": {
            "value": {"type": "number"},
            "from_unit": {"type": "string"},
            "to_unit": {"type": "string"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["value", "unit"],
        "properties": {"value": {"type": "number"}, "unit": {"type": "string"}},
    },
})
def dimensional_convert(value: float, from_unit: str, to_unit: str) -> dict[str, Any]:
    fu, tu = from_unit.lower(), to_unit.lower()
    if fu in ("c", "f", "k") and tu in ("c", "f", "k"):
        c = value if fu == "c" else (value - 273.15 if fu == "k" else (value - 32.0) * 5.0 / 9.0)
        res = c if tu == "c" else (c + 273.15 if tu == "k" else c * 9.0 / 5.0 + 32.0)
        return {"value": round(res, 6), "unit": to_unit}
    groups = [
        {"m": 1.0, "km": 1000.0, "cm": 0.01, "mm": 0.001, "in": 0.0254, "ft": 0.3048, "mi": 1609.344},
        {"kg": 1.0, "g": 0.001, "mg": 1e-6, "lb": 0.45359237, "oz": 0.028349523125},
        {"j": 1.0, "kj": 1000.0, "cal": 4.184, "kcal": 4184.0, "wh": 3600.0, "kwh": 3_600_000.0},
        {"pa": 1.0, "kpa": 1000.0, "bar": 100000.0, "atm": 101325.0, "psi": 6894.75729},
    ]
    for g in groups:
        if fu in g and tu in g:
            base = value * g[fu]
            return {"value": round(base / g[tu], 8), "unit": to_unit}
    raise ValueError(f"Incompatible or unsupported unit conversion: {from_unit} -> {to_unit}")


@capability_tool({
    "tool_id": "math.engineering.ohms_rlc_resonance",
    "name": "Series RLC Resonance & Impedance Calculator",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "engineering_units",
    "description": "Compute resonant frequency f0, quality factor Q, bandwidth, and impedance magnitude for a series RLC circuit.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Electrical engineering AC RLC theory"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["resistance_ohm", "inductance_h", "capacitance_f"],
        "properties": {
            "resistance_ohm": {"type": "number", "exclusiveMinimum": 0},
            "inductance_h": {"type": "number", "exclusiveMinimum": 0},
            "capacitance_f": {"type": "number", "exclusiveMinimum": 0},
            "freq_hz": {"type": "number", "exclusiveMinimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["resonant_freq_hz", "q_factor", "bandwidth_hz", "impedance_ohm"],
        "properties": {
            "resonant_freq_hz": {"type": "number"},
            "q_factor": {"type": "number"},
            "bandwidth_hz": {"type": "number"},
            "impedance_ohm": {"type": "number"},
        },
    },
})
def ohms_rlc_resonance(
    resistance_ohm: float, inductance_h: float, capacitance_f: float, freq_hz: float | None = None
) -> dict[str, Any]:
    f0 = 1.0 / (2.0 * math.pi * math.sqrt(inductance_h * capacitance_f))
    q = (1.0 / resistance_ohm) * math.sqrt(inductance_h / capacitance_f)
    bw = f0 / q
    f = freq_hz or f0
    xl = 2.0 * math.pi * f * inductance_h
    xc = 1.0 / (2.0 * math.pi * f * capacitance_f)
    z = math.sqrt(resistance_ohm ** 2 + (xl - xc) ** 2)
    return {
        "resonant_freq_hz": round(f0, 4),
        "q_factor": round(q, 4),
        "bandwidth_hz": round(bw, 4),
        "impedance_ohm": round(z, 4),
    }


@capability_tool({
    "tool_id": "math.engineering.beam_simply_supported",
    "name": "Simply Supported Beam Deflection & Moment",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "engineering_units",
    "description": "Compute max bending moment, max shear force, and midspan deflection for a simply supported beam under uniform distributed load.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Euler-Bernoulli beam theory"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["length_m", "load_n_per_m", "youngs_modulus_pa", "inertia_m4"],
        "properties": {
            "length_m": {"type": "number", "exclusiveMinimum": 0},
            "load_n_per_m": {"type": "number", "minimum": 0},
            "youngs_modulus_pa": {"type": "number", "exclusiveMinimum": 0},
            "inertia_m4": {"type": "number", "exclusiveMinimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["max_shear_n", "max_moment_nm", "max_deflection_m"],
        "properties": {
            "max_shear_n": {"type": "number"},
            "max_moment_nm": {"type": "number"},
            "max_deflection_m": {"type": "number"},
        },
    },
})
def beam_simply_supported(
    length_m: float, load_n_per_m: float, youngs_modulus_pa: float, inertia_m4: float
) -> dict[str, Any]:
    v_max = (load_n_per_m * length_m) / 2.0
    m_max = (load_n_per_m * (length_m ** 2)) / 8.0
    delta_max = (5.0 * load_n_per_m * (length_m ** 4)) / (384.0 * youngs_modulus_pa * inertia_m4)
    return {
        "max_shear_n": round(v_max, 4),
        "max_moment_nm": round(m_max, 4),
        "max_deflection_m": round(delta_max, 8),
    }
