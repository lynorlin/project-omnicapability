"""Phase 11 expanded verified capabilities for Mathematics & Engineering."""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "math.symbolic_calculus.simpson_adaptive_integral_est",
    "name": "Uniform Grid Composite Simpson 1/3 vs Trapezoidal Quadrature",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "symbolic_calculus",
    "description": "Compute Composite Simpson 1/3 definite integral over odd-count samples and report Trapezoidal error gap.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Newton-Cotes Composite Simpson 1/3 Rule"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["y_values", "step_h"],
        "properties": {"y_values": {"type": "array", "minItems": 3}, "step_h": {"type": "number", "exclusiveMinimum": 0}},
    },
    "output_schema": {
        "type": "object",
        "required": ["simpson_integral", "trapezoidal_integral", "discrepancy"],
        "properties": {"simpson_integral": {"type": "number"}, "trapezoidal_integral": {"type": "number"}, "discrepancy": {"type": "number"}},
    },
})
def simpson_adaptive_integral_est(y_values: list[float], step_h: float) -> dict[str, Any]:
    """Integrate odd-length uniform grid values via Composite Simpson 1/3 rule."""
    ys = [float(y) for y in y_values]
    if len(ys) < 3 or len(ys) % 2 == 0:
        raise ValueError("Composite Simpson requires an odd number of samples >= 3.")
    simp = ys[0] + ys[-1] + sum(4.0 * ys[i] if i % 2 == 1 else 2.0 * ys[i] for i in range(1, len(ys) - 1))
    simp *= step_h / 3.0
    trap = step_h * (0.5 * (ys[0] + ys[-1]) + sum(ys[1:-1]))
    return {"simpson_integral": round(simp, 8), "trapezoidal_integral": round(trap, 8), "discrepancy": round(abs(simp - trap), 8)}


@capability_tool({
    "tool_id": "math.numerical_geometry.circle_circle_intersect_2d",
    "name": "Exact 2D Two-Circle Intersection Points Solver",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "numerical_geometry",
    "description": "Compute 0, 1 (tangent), or 2 Euclidean intersection points between two 2D circles (x1,y1,r1) and (x2,y2,r2).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Analytical Planar Circle-Circle Intersection"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["x1", "y1", "r1", "x2", "y2", "r2"],
        "properties": {
            "x1": {"type": "number"}, "y1": {"type": "number"}, "r1": {"type": "number", "exclusiveMinimum": 0},
            "x2": {"type": "number"}, "y2": {"type": "number"}, "r2": {"type": "number", "exclusiveMinimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["intersection_count", "points"],
        "properties": {"intersection_count": {"type": "integer"}, "points": {"type": "array"}},
    },
})
def circle_circle_intersect_2d(x1: float, y1: float, r1: float, x2: float, y2: float, r2: float) -> dict[str, Any]:
    """Solve planar intersection coordinates of two distinct circles."""
    d = math.hypot(x2 - x1, y2 - y1)
    if d == 0 and math.isclose(r1, r2):
        raise ValueError("Coincident identical circles have infinite intersections.")
    if d > r1 + r2 + 1e-9 or d < abs(r1 - r2) - 1e-9 or d == 0:
        return {"intersection_count": 0, "points": []}
    a = (r1 * r1 - r2 * r2 + d * d) / (2.0 * d)
    h2 = max(0.0, r1 * r1 - a * a)
    h = math.sqrt(h2)
    px = x1 + a * (x2 - x1) / d
    py = y1 + a * (y2 - y1) / d
    if h <= 1e-9:
        return {"intersection_count": 1, "points": [[round(px, 6), round(py, 6)]]}
    rx = -(y2 - y1) * (h / d)
    ry = (x2 - x1) * (h / d)
    return {
        "intersection_count": 2,
        "points": [[round(px + rx, 6), round(py + ry, 6)], [round(px - rx, 6), round(py - ry, 6)]],
    }


@capability_tool({
    "tool_id": "math.engineering_units.awg_wire_resistance_drop",
    "name": "DC Copper Conductor Voltage Drop & I^2*R Heat Dissipation",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "engineering_units",
    "description": "Compute round-trip copper DC resistance, voltage drop %, and I^2R heat loss from conductor mm^2 area and current.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["NEC / IEC Copper Resistivity DC Voltage Drop (1.68e-8 ohm*m)"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["area_mm2", "one_way_meters", "current_amps", "supply_volts"],
        "properties": {
            "area_mm2": {"type": "number", "exclusiveMinimum": 0},
            "one_way_meters": {"type": "number", "exclusiveMinimum": 0},
            "current_amps": {"type": "number", "minimum": 0},
            "supply_volts": {"type": "number", "exclusiveMinimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["loop_ohms", "voltage_drop_v", "voltage_drop_pct", "heat_loss_watts"],
        "properties": {"loop_ohms": {"type": "number"}, "voltage_drop_v": {"type": "number"}, "voltage_drop_pct": {"type": "number"}, "heat_loss_watts": {"type": "number"}},
    },
})
def awg_wire_resistance_drop(
    area_mm2: float,
    one_way_meters: float,
    current_amps: float,
    supply_volts: float,
) -> dict[str, Any]:
    """Compute round-trip copper DC cable resistance, voltage drop, and Joule loss."""
    rho_cu = 1.68e-8
    area_m2 = area_mm2 * 1e-6
    ohms = rho_cu * (2.0 * one_way_meters) / area_m2
    v_drop = current_amps * ohms
    watts = (current_amps ** 2) * ohms
    return {
        "loop_ohms": round(ohms, 5),
        "voltage_drop_v": round(v_drop, 4),
        "voltage_drop_pct": round((v_drop / supply_volts) * 100.0, 3),
        "heat_loss_watts": round(watts, 3),
    }


@capability_tool({
    "tool_id": "math.symbolic_calculus.continued_fraction_rational_approx",
    "name": "Stern-Brocot / Fraction Best Rational Approximant",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "symbolic_calculus",
    "description": "Find exact lowest-terms best rational fraction p/q <= max_denominator approximating any real float.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Euclidean Continued Fraction Best Rational Approximations"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["value", "max_denominator"],
        "properties": {"value": {"type": "number"}, "max_denominator": {"type": "integer", "minimum": 1, "maximum": 1000000}},
    },
    "output_schema": {
        "type": "object",
        "required": ["numerator", "denominator", "approx_value", "abs_error"],
        "properties": {"numerator": {"type": "integer"}, "denominator": {"type": "integer"}, "approx_value": {"type": "number"}, "abs_error": {"type": "number"}},
    },
})
def continued_fraction_rational_approx(value: float, max_denominator: int = 1000) -> dict[str, Any]:
    """Compute best rational p/q approximation with bounded denominator."""
    if not math.isfinite(value):
        raise ValueError("value must be finite.")
    frac = Fraction(value).limit_denominator(max_denominator)
    approx = frac.numerator / frac.denominator
    return {
        "numerator": frac.numerator,
        "denominator": frac.denominator,
        "approx_value": round(approx, 10),
        "abs_error": round(abs(value - approx), 12),
    }


@capability_tool({
    "tool_id": "math.numerical_geometry.barycentric_triangle_coords",
    "name": "2D Triangle Barycentric Coordinates & Interior Point Test",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "numerical_geometry",
    "description": "Compute signed area and exact barycentric coordinates (u, v, w) for point P wrt triangle (A, B, C).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Barycentric Triangle Interpolation Coordinates"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["p", "a", "b", "c"],
        "properties": {
            "p": {"type": "array", "minItems": 2, "maxItems": 2},
            "a": {"type": "array", "minItems": 2, "maxItems": 2},
            "b": {"type": "array", "minItems": 2, "maxItems": 2},
            "c": {"type": "array", "minItems": 2, "maxItems": 2},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["weights", "inside_triangle"],
        "properties": {"weights": {"type": "array"}, "inside_triangle": {"type": "boolean"}},
    },
})
def barycentric_triangle_coords(p: list[float], a: list[float], b: list[float], c: list[float]) -> dict[str, Any]:
    """Compute barycentric weights (u, v, w) summing to 1 over 2D triangle ABC."""
    v0x, v0y = b[0] - a[0], b[1] - a[1]
    v1x, v1y = c[0] - a[0], c[1] - a[1]
    v2x, v2y = p[0] - a[0], p[1] - a[1]
    denom = v0x * v1y - v1x * v0y
    if abs(denom) < 1e-12:
        raise ValueError("Degenerate collinear triangle vertices.")
    v = (v2x * v1y - v1x * v2y) / denom
    w = (v0x * v2y - v2x * v0y) / denom
    u = 1.0 - v - w
    inside = (u >= -1e-9) and (v >= -1e-9) and (w >= -1e-9)
    return {"weights": [round(u, 6), round(v, 6), round(w, 6)], "inside_triangle": inside}
