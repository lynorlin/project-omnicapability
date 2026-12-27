"""Phase 9 expanded verified capabilities for Mathematics & Engineering."""

from __future__ import annotations

import math
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "math.symbolic_calculus.fibonacci_lucas_matrix_exp",
    "name": "Fast O(log n) Matrix Exponentiation Fibonacci & Lucas Solver",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "symbolic_calculus",
    "description": "Compute exact arbitrary-precision n-th Fibonacci F(n) and Lucas L(n) numbers via fast doubling recursion.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Fast Doubling Dijkstra O(log n) Fibonacci Identities"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["n"],
        "properties": {"n": {"type": "integer", "minimum": 0, "maximum": 500}},
    },
    "output_schema": {
        "type": "object",
        "required": ["n", "fibonacci_str", "lucas_str"],
        "properties": {"n": {"type": "integer"}, "fibonacci_str": {"type": "string"}, "lucas_str": {"type": "string"}},
    },
})
def fibonacci_lucas_matrix_exp(n: int) -> dict[str, Any]:
    """Compute exact F(n) and L(n) via O(log n) fast doubling."""
    def _fib_pair(k: int) -> tuple[int, int]:
        if k == 0:
            return (0, 1)
        a, b = _fib_pair(k >> 1)
        c = a * ((b << 1) - a)
        d = a * a + b * b
        return (d, c + d) if (k & 1) else (c, d)

    fn, fn1 = _fib_pair(n)
    ln = 2 if n == 0 else (2 * fn1 - fn)
    return {"n": n, "fibonacci_str": str(fn), "lucas_str": str(ln)}


@capability_tool({
    "tool_id": "math.numerical_geometry.haversine_great_circle_km",
    "name": "WGS84 Spherical Haversine Great-Circle Distance & Bearing",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "numerical_geometry",
    "description": "Calculate great-circle distance (km, miles, nmi) and initial azimuth bearing between two lat/lon decimal degree points.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Haversine Great-Circle Geodesic Distance"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["lat1", "lon1", "lat2", "lon2"],
        "properties": {
            "lat1": {"type": "number", "minimum": -90, "maximum": 90},
            "lon1": {"type": "number", "minimum": -180, "maximum": 180},
            "lat2": {"type": "number", "minimum": -90, "maximum": 90},
            "lon2": {"type": "number", "minimum": -180, "maximum": 180},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["distance_km", "distance_miles", "initial_bearing_deg"],
        "properties": {"distance_km": {"type": "number"}, "distance_miles": {"type": "number"}, "initial_bearing_deg": {"type": "number"}},
    },
})
def haversine_great_circle_km(lat1: float, lon1: float, lat2: float, lon2: float) -> dict[str, Any]:
    """Compute exact spherical geodesic distance and forward bearing."""
    r = 6371.0088
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * (math.sin(dl / 2) ** 2)
    d_km = 2.0 * r * math.asin(min(1.0, math.sqrt(a)))
    y = math.sin(dl) * math.cos(p2)
    x = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    brg = (math.degrees(math.atan2(y, x)) + 360.0) % 360.0
    return {"distance_km": round(d_km, 4), "distance_miles": round(d_km * 0.621371, 4), "initial_bearing_deg": round(brg, 2)}


@capability_tool({
    "tool_id": "math.engineering_units.decibel_power_voltage_gain",
    "name": "RF / Signal Linear Ratio to Power & Amplitude Decibels (dB)",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "engineering_units",
    "description": "Convert linear output/input power or voltage ratio cleanly into 10*log10 (power) and 20*log10 (amplitude) decibels.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["IEEE / RF Engineering Decibel Power & Field Ratio"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["linear_ratio", "quantity_kind"],
        "properties": {"linear_ratio": {"type": "number", "minimum": 1e-12}, "quantity_kind": {"type": "string", "enum": ["power", "voltage"]}},
    },
    "output_schema": {
        "type": "object",
        "required": ["db", "quantity_kind"],
        "properties": {"db": {"type": "number"}, "quantity_kind": {"type": "string"}},
    },
})
def decibel_power_voltage_gain(linear_ratio: float, quantity_kind: str) -> dict[str, Any]:
    """Convert linear power or amplitude ratios to logarithmic decibels."""
    mult = 10.0 if quantity_kind == "power" else 20.0
    return {"db": round(mult * math.log10(linear_ratio), 4), "quantity_kind": quantity_kind}


@capability_tool({
    "tool_id": "math.numerical_geometry.point_segment_distance_2d",
    "name": "2D Point-to-Finite-Segment Distance & Orthogonal Projection",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "numerical_geometry",
    "description": "Compute closest point on segment [A, B] to query point P and exact Euclidean distance cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Computational Geometry Clamped Dot-Product Segment Projection"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["p", "a", "b"],
        "properties": {"p": {"type": "array", "minItems": 2}, "a": {"type": "array", "minItems": 2}, "b": {"type": "array", "minItems": 2}},
    },
    "output_schema": {
        "type": "object",
        "required": ["distance", "closest_point"],
        "properties": {"distance": {"type": "number"}, "closest_point": {"type": "array"}},
    },
})
def point_segment_distance_2d(p: list[float], a: list[float], b: list[float]) -> dict[str, Any]:
    """Project 2D point P onto clamped segment AB and compute distance."""
    vx, vy = b[0] - a[0], b[1] - a[1]
    wx, wy = p[0] - a[0], p[1] - a[1]
    len2 = vx * vx + vy * vy
    t = 0.0 if len2 <= 1e-14 else max(0.0, min(1.0, (wx * vx + wy * vy) / len2))
    cx, cy = a[0] + t * vx, a[1] + t * vy
    return {"distance": round(math.hypot(p[0] - cx, p[1] - cy), 6), "closest_point": [round(cx, 6), round(cy, 6)]}


@capability_tool({
    "tool_id": "math.symbolic_calculus.combinatorics_ncr_npr",
    "name": "Exact Integer Combinatorial nCr Binomial & nPr Permutations",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "symbolic_calculus",
    "description": "Compute exact integer C(n, k) combinations and P(n, k) permutations via Python math.comb/perm without overflow.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Exact Discrete Combinatorics math.comb & math.perm"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["n", "k"],
        "properties": {"n": {"type": "integer", "minimum": 0, "maximum": 1000}, "k": {"type": "integer", "minimum": 0, "maximum": 1000}},
    },
    "output_schema": {
        "type": "object",
        "required": ["n_choose_k_str", "n_perm_k_str"],
        "properties": {"n_choose_k_str": {"type": "string"}, "n_perm_k_str": {"type": "string"}},
    },
})
def combinatorics_ncr_npr(n: int, k: int) -> dict[str, Any]:
    """Calculate exact integer combinations and permutations safely."""
    if k > n:
        raise ValueError("k cannot exceed n.")
    return {"n_choose_k_str": str(math.comb(n, k)), "n_perm_k_str": str(math.perm(n, k))}
