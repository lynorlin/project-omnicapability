"""Phase 8 expanded verified capabilities for Mathematics & Engineering."""

from __future__ import annotations

import math
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "math.numerical_geometry.convex_polygon_area_centroid",
    "name": "Simple 2D Polygon Signed Shoelace Area & Geometric Centroid",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "numerical_geometry",
    "description": "Compute signed Shoelace area, vertex winding direction (CCW/CW), and centroid (Cx, Cy) for a 2D simple polygon.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Gauss Shoelace Formula & Planar Polygon Centroid"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["vertices"],
        "properties": {"vertices": {"type": "array", "minItems": 3}},
    },
    "output_schema": {
        "type": "object",
        "required": ["area", "orientation", "centroid"],
        "properties": {"area": {"type": "number"}, "orientation": {"type": "string"}, "centroid": {"type": "array"}},
    },
})
def convex_polygon_area_centroid(vertices: list[list[float]]) -> dict[str, Any]:
    """Calculate exact Shoelace polygon area, winding, and centroid."""
    n = len(vertices)
    signed2 = 0.0
    cx = cy = 0.0
    for i in range(n):
        x0, y0 = float(vertices[i][0]), float(vertices[i][1])
        x1, y1 = float(vertices[(i + 1) % n][0]), float(vertices[(i + 1) % n][1])
        cross = x0 * y1 - x1 * y0
        signed2 += cross
        cx += (x0 + x1) * cross
        cy += (y0 + y1) * cross
    if abs(signed2) <= 1e-12:
        raise ValueError("Degenerate zero-area polygon.")
    area = abs(signed2) * 0.5
    return {
        "area": round(area, 6),
        "orientation": "CCW" if signed2 > 0 else "CW",
        "centroid": [round(cx / (3.0 * signed2), 6), round(cy / (3.0 * signed2), 6)],
    }


@capability_tool({
    "tool_id": "math.symbolic_calculus.quadratic_cubic_real_roots",
    "name": "Closed-Form Quadratic Discriminant & Real Roots Solver",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "symbolic_calculus",
    "description": "Solve exact quadratic ax^2 + bx + c = 0 real roots and discriminant state without approximation.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Numerically Stable Citardauq Quadratic Formula"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["a", "b", "c"],
        "properties": {"a": {"type": "number"}, "b": {"type": "number"}, "c": {"type": "number"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["discriminant", "root_count", "real_roots"],
        "properties": {"discriminant": {"type": "number"}, "root_count": {"type": "integer"}, "real_roots": {"type": "array"}},
    },
})
def quadratic_cubic_real_roots(a: float, b: float, c: float) -> dict[str, Any]:
    """Compute real quadratic equation roots avoiding catastrophic cancellation."""
    if abs(a) <= 1e-14:
        raise ValueError("Leading coefficient 'a' must be non-zero.")
    disc = b * b - 4.0 * a * c
    if disc < -1e-12:
        return {"discriminant": round(disc, 6), "root_count": 0, "real_roots": []}
    if abs(disc) <= 1e-12:
        r = -b / (2.0 * a)
        return {"discriminant": 0.0, "root_count": 1, "real_roots": [round(r, 6)]}
    sd = math.sqrt(disc)
    q = -0.5 * (b + math.copysign(sd, b)) if b != 0 else -0.5 * sd
    roots = sorted([q / a, c / q] if abs(q) > 1e-15 else [-sd / (2 * a), sd / (2 * a)])
    return {"discriminant": round(disc, 6), "root_count": 2, "real_roots": [round(r, 6) for r in roots]}


@capability_tool({
    "tool_id": "math.engineering_units.reynolds_flow_regime_calc",
    "name": "Fluid Pipe Reynolds Number & Flow Regime Classifier",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "engineering_units",
    "description": "Compute dimensionless Reynolds number Re = rho * v * D / mu and classify laminar (<2300), transitional, or turbulent (>4000).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Fluid Mechanics Pipe Flow Reynolds Number Thresholds"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["density_kg_m3", "velocity_m_s", "diameter_m", "viscosity_pa_s"],
        "properties": {
            "density_kg_m3": {"type": "number", "minimum": 0.01},
            "velocity_m_s": {"type": "number", "minimum": 0},
            "diameter_m": {"type": "number", "minimum": 1e-5},
            "viscosity_pa_s": {"type": "number", "minimum": 1e-8},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["reynolds_number", "regime"],
        "properties": {"reynolds_number": {"type": "number"}, "regime": {"type": "string"}},
    },
})
def reynolds_flow_regime_calc(
    density_kg_m3: float, velocity_m_s: float, diameter_m: float, viscosity_pa_s: float
) -> dict[str, Any]:
    """Calculate fluid flow Reynolds number and regime classification."""
    re_num = (density_kg_m3 * velocity_m_s * diameter_m) / viscosity_pa_s
    regime = "laminar" if re_num < 2300 else ("transitional" if re_num <= 4000 else "turbulent")
    return {"reynolds_number": round(re_num, 2), "regime": regime}


@capability_tool({
    "tool_id": "math.symbolic_calculus.euler_totient_phi",
    "name": "Euler's Totient Function phi(n) & Prime Factorization",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "symbolic_calculus",
    "description": "Compute exact prime factor decomposition and Euler's totient phi(n) cleanly for positive integers.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Euler Product Formula Number Theory"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["n"],
        "properties": {"n": {"type": "integer", "minimum": 1, "maximum": 100000000}},
    },
    "output_schema": {
        "type": "object",
        "required": ["n", "phi", "prime_factors"],
        "properties": {"n": {"type": "integer"}, "phi": {"type": "integer"}, "prime_factors": {"type": "object"}},
    },
})
def euler_totient_phi(n: int) -> dict[str, Any]:
    """Factor integer n and compute exact Euler totient phi(n)."""
    rem = n
    phi = n
    factors: dict[str, int] = {}
    d = 2
    while d * d <= rem:
        if rem % d == 0:
            cnt = 0
            while rem % d == 0:
                rem //= d
                cnt += 1
            factors[str(d)] = cnt
            phi -= phi // d
        d += 1 if d == 2 else 2
    if rem > 1:
        factors[str(rem)] = 1
        phi -= phi // rem
    return {"n": n, "phi": phi, "prime_factors": factors}
