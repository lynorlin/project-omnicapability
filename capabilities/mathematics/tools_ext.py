"""Mathematics and Engineering Phase 2 capabilities (RK4 ODE, probability, convex hull, roots, Kruskal MST)."""

from __future__ import annotations

import math
from typing import Any

import numpy as np

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "math.numerical.ode_rk4_linear",
    "name": "Runge-Kutta 4th-Order Linear ODE Solver",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "numerical_geometry",
    "description": "Solve first-order linear ODE dy/dt = a*y + b*t + c from t0 to t1 using classical 4th-order Runge-Kutta (RK4).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Classical RK4 numerical integration"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["a", "b", "c", "y0", "t0", "t1", "steps"],
        "properties": {
            "a": {"type": "number"},
            "b": {"type": "number"},
            "c": {"type": "number"},
            "y0": {"type": "number"},
            "t0": {"type": "number"},
            "t1": {"type": "number"},
            "steps": {"type": "integer", "minimum": 1, "maximum": 5000},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["y_final", "samples"],
        "properties": {"y_final": {"type": "number"}, "samples": {"type": "array"}},
    },
})
def ode_rk4_linear(a: float, b: float, c: float, y0: float, t0: float, t1: float, steps: int = 20) -> dict[str, Any]:
    def f(t: float, y: float) -> float:
        return a * y + b * t + c

    h = (t1 - t0) / steps
    t, y = float(t0), float(y0)
    samples = [{"t": round(t, 6), "y": round(y, 6)}]
    for _ in range(steps):
        k1 = f(t, y)
        k2 = f(t + 0.5 * h, y + 0.5 * h * k1)
        k3 = f(t + 0.5 * h, y + 0.5 * h * k2)
        k4 = f(t + h, y + h * k3)
        y = y + (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        t += h
        samples.append({"t": round(t, 6), "y": round(y, 6)})
    return {"y_final": round(y, 6), "samples": samples}


@capability_tool({
    "tool_id": "math.probability.binomial_normal",
    "name": "Binomial & Normal Distribution Evaluator",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "numerical_geometry",
    "description": "Compute exact Binomial PMF/CDF (for k successes in n trials) and Normal PDF/CDF via math.erf.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Exact discrete Binomial & Gaussian CDF"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["distribution"],
        "properties": {
            "distribution": {"type": "string", "enum": ["binomial", "normal"]},
            "n": {"type": "integer", "minimum": 1, "maximum": 500},
            "p": {"type": "number", "minimum": 0, "maximum": 1},
            "k": {"type": "integer", "minimum": 0},
            "x": {"type": "number"},
            "mean": {"type": "number"},
            "std": {"type": "number", "exclusiveMinimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["density_or_pmf", "cdf"],
        "properties": {"density_or_pmf": {"type": "number"}, "cdf": {"type": "number"}},
    },
})
def binomial_normal(
    distribution: str,
    n: int = 10,
    p: float = 0.5,
    k: int = 5,
    x: float = 0.0,
    mean: float = 0.0,
    std: float = 1.0,
) -> dict[str, Any]:
    if distribution == "binomial":
        pmf = math.comb(n, k) * (p ** k) * ((1.0 - p) ** (n - k))
        cdf = sum(math.comb(n, i) * (p ** i) * ((1.0 - p) ** (n - i)) for i in range(0, min(k, n) + 1))
        return {"density_or_pmf": round(pmf, 8), "cdf": round(cdf, 8)}
    z = (x - mean) / std
    pdf = math.exp(-0.5 * z * z) / (std * math.sqrt(2.0 * math.pi))
    cdf = 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))
    return {"density_or_pmf": round(pdf, 8), "cdf": round(cdf, 8)}


@capability_tool({
    "tool_id": "math.geometry.convex_hull_2d",
    "name": "2D Convex Hull (Andrew's Monotone Chain)",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "numerical_geometry",
    "description": "Compute the counter-clockwise 2D convex hull vertices and enclosed area for a set of 2D points.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Andrew 1979 Monotone Chain Convex Hull"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["points"],
        "properties": {
            "points": {
                "type": "array",
                "minItems": 3,
                "items": {"type": "array", "items": {"type": "number"}, "minItems": 2, "maxItems": 2},
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["hull_vertices", "hull_area"],
        "properties": {"hull_vertices": {"type": "array"}, "hull_area": {"type": "number"}},
    },
})
def convex_hull_2d(points: list[list[float]]) -> dict[str, Any]:
    pts = sorted({(float(p[0]), float(p[1])) for p in points})
    if len(pts) <= 2:
        return {"hull_vertices": [[p[0], p[1]] for p in pts], "hull_area": 0.0}

    def cross(o: tuple[float, float], a: tuple[float, float], b: tuple[float, float]) -> float:
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower: list[tuple[float, float]] = []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper: list[tuple[float, float]] = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    hull = lower[:-1] + upper[:-1]
    area = 0.5 * abs(sum(hull[i][0] * hull[(i + 1) % len(hull)][1] - hull[(i + 1) % len(hull)][0] * hull[i][1] for i in range(len(hull))))
    return {"hull_vertices": [[p[0], p[1]] for p in hull], "hull_area": round(area, 6)}


@capability_tool({
    "tool_id": "math.numerical.polynomial_roots",
    "name": "NumPy Polynomial Real & Complex Root Finder",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "numerical_geometry",
    "description": "Compute all roots (real parts and imaginary parts) of a univariate polynomial given descending coefficients via NumPy.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["NumPy companion matrix eigenvalues (roots)"],
    "dependencies": ["numpy"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["coefficients"],
        "properties": {"coefficients": {"type": "array", "items": {"type": "number"}, "minItems": 2}},
    },
    "output_schema": {
        "type": "object",
        "required": ["roots", "real_roots"],
        "properties": {"roots": {"type": "array"}, "real_roots": {"type": "array"}},
    },
})
def polynomial_roots(coefficients: list[float]) -> dict[str, Any]:
    rts = np.roots(coefficients)
    formatted = [{"real": round(float(r.real), 6), "imag": round(float(r.imag), 6)} for r in rts]
    reals = sorted(round(float(r.real), 6) for r in rts if abs(r.imag) < 1e-7)
    return {"roots": formatted, "real_roots": reals}


@capability_tool({
    "tool_id": "math.graph.mst_kruskal",
    "name": "Kruskal Minimum Spanning Tree Solver",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "numerical_geometry",
    "description": "Compute a Minimum Spanning Tree (MST) over an undirected weighted graph using Union-Find and Kruskal's algorithm.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Kruskal 1956 Minimum Spanning Tree"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["edges"],
        "properties": {
            "edges": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "required": ["u", "v", "w"],
                    "properties": {"u": {"type": "string"}, "v": {"type": "string"}, "w": {"type": "number"}},
                },
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["mst_edges", "total_weight"],
        "properties": {"mst_edges": {"type": "array"}, "total_weight": {"type": "number"}},
    },
})
def mst_kruskal(edges: list[dict[str, Any]]) -> dict[str, Any]:
    parent: dict[str, str] = {}

    def find(x: str) -> str:
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    mst = []
    total = 0.0
    for e in sorted(edges, key=lambda item: float(item["w"])):
        ru, rv = find(e["u"]), find(e["v"])
        if ru != rv:
            parent[ru] = rv
            mst.append(e)
            total += float(e["w"])
    return {"mst_edges": mst, "total_weight": round(total, 6)}
