"""Data Science Phase 2 capabilities (SMA/EMA, K-Means, SQL safety lint, Chi-Square GOF, scaling)."""

from __future__ import annotations

import math
import re
from typing import Any

import numpy as np

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "data_science.timeseries.moving_average",
    "name": "Time-Series SMA & EMA Smoother",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "forecasting_ml",
    "description": "Compute Simple Moving Average (SMA) and Exponential Moving Average (EMA) over a numeric time series.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Time-series moving average smoothing"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["values", "window"],
        "properties": {
            "values": {"type": "array", "items": {"type": "number"}, "minItems": 2},
            "window": {"type": "integer", "minimum": 1, "maximum": 100},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["sma", "ema"],
        "properties": {"sma": {"type": "array"}, "ema": {"type": "array"}},
    },
})
def moving_average(values: list[float], window: int) -> dict[str, Any]:
    sma: list[float | None] = []
    for i in range(len(values)):
        if i + 1 < window:
            sma.append(None)
        else:
            sma.append(round(sum(values[i + 1 - window : i + 1]) / window, 4))
    alpha = 2.0 / (window + 1.0)
    ema = [round(float(values[0]), 4)]
    for v in values[1:]:
        ema.append(round(alpha * float(v) + (1.0 - alpha) * ema[-1], 4))
    return {"sma": sma, "ema": ema}


@capability_tool({
    "tool_id": "data_science.ml.kmeans_cluster",
    "name": "NumPy K-Means Clustering",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "forecasting_ml",
    "description": "Partition multi-dimensional numeric points into K clusters using Lloyd's K-Means algorithm.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Lloyd 1982 K-Means"],
    "dependencies": ["numpy"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["points", "k"],
        "properties": {
            "points": {"type": "array", "items": {"type": "array", "items": {"type": "number"}}, "minItems": 2},
            "k": {"type": "integer", "minimum": 1, "maximum": 20},
            "max_iter": {"type": "integer", "minimum": 5, "maximum": 200},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["labels", "centroids", "inertia"],
        "properties": {"labels": {"type": "array"}, "centroids": {"type": "array"}, "inertia": {"type": "number"}},
    },
})
def kmeans_cluster(points: list[list[float]], k: int, max_iter: int = 50) -> dict[str, Any]:
    pts = np.array(points, dtype=float)
    if k > len(pts):
        raise ValueError("k cannot exceed number of points.")
    # Deterministic evenly spaced initial centroids
    idx = np.linspace(0, len(pts) - 1, k, dtype=int)
    centroids = pts[idx].copy()
    labels = np.zeros(len(pts), dtype=int)
    for _ in range(max_iter):
        dists = np.linalg.norm(pts[:, None, :] - centroids[None, :, :], axis=2)
        new_labels = np.argmin(dists, axis=1)
        if np.array_equal(new_labels, labels):
            break
        labels = new_labels
        for c in range(k):
            members = pts[labels == c]
            if len(members) > 0:
                centroids[c] = members.mean(axis=0)
    inertia = float(np.sum((pts - centroids[labels]) ** 2))
    return {
        "labels": [int(x) for x in labels],
        "centroids": [[round(float(v), 5) for v in row] for row in centroids],
        "inertia": round(inertia, 5),
    }


@capability_tool({
    "tool_id": "data_science.sql.query_safety_lint",
    "name": "SQL Query Safety & Quality Linter",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "tabular_formats",
    "description": "Audit SQL statements for DELETE/UPDATE missing WHERE clauses, SELECT *, and unparameterized interpolation.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SQL injection & query hygiene rules"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["sql"],
        "properties": {"sql": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["warnings", "safe"],
        "properties": {"warnings": {"type": "array"}, "safe": {"type": "boolean"}},
    },
})
def sql_safety_lint(sql: str) -> dict[str, Any]:
    warnings: list[str] = []
    norm = " ".join(sql.strip().split())
    up = norm.upper()
    if re.search(r"\bSELECT\s+\*", up):
        warnings.append("Avoid SELECT *; specify explicit column names.")
    if re.search(r"\b(DELETE\s+FROM|UPDATE\s+\S+\s+SET)\b", up) and " WHERE " not in up:
        warnings.append("High risk: DELETE or UPDATE statement lacks a WHERE clause.")
    if re.search(r"(\{|\}|\$\{|%s\s*')", norm):
        warnings.append("Possible string interpolation inside SQL; use bound parameters.")
    return {"warnings": warnings, "safe": len(warnings) == 0}


@capability_tool({
    "tool_id": "data_science.stats.chi_square_gof",
    "name": "Chi-Square Goodness-of-Fit Calculator",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "statistics_outliers",
    "description": "Compute Pearson's Chi-Square statistic and degrees of freedom comparing observed vs expected counts.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Pearson 1900 Chi-Square Test"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["observed", "expected"],
        "properties": {
            "observed": {"type": "array", "items": {"type": "number", "minimum": 0}, "minItems": 2},
            "expected": {"type": "array", "items": {"type": "number", "exclusiveMinimum": 0}, "minItems": 2},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["chi_square", "degrees_of_freedom"],
        "properties": {"chi_square": {"type": "number"}, "degrees_of_freedom": {"type": "integer"}},
    },
})
def chi_square_gof(observed: list[float], expected: list[float]) -> dict[str, Any]:
    if len(observed) != len(expected):
        raise ValueError("observed and expected must have equal length.")
    chi2 = sum(((o - e) ** 2) / e for o, e in zip(observed, expected))
    return {"chi_square": round(chi2, 6), "degrees_of_freedom": len(observed) - 1}


@capability_tool({
    "tool_id": "data_science.transforms.minmax_zscore_scale",
    "name": "Numeric Feature Scaler (Min-Max / Z-Score)",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "statistics_outliers",
    "description": "Scale numeric feature arrays using Min-Max [0, 1] normalization or Z-score standardization with fitted parameters.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Standard feature scaling"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["values", "method"],
        "properties": {
            "values": {"type": "array", "items": {"type": "number"}, "minItems": 2},
            "method": {"type": "string", "enum": ["minmax", "zscore"]},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["scaled", "params"],
        "properties": {"scaled": {"type": "array"}, "params": {"type": "object"}},
    },
})
def minmax_zscore_scale(values: list[float], method: str) -> dict[str, Any]:
    if method == "minmax":
        lo, hi = min(values), max(values)
        span = hi - lo
        scaled = [round((v - lo) / span, 6) if span > 0 else 0.0 for v in values]
        return {"scaled": scaled, "params": {"min": lo, "max": hi}}
    mean = sum(values) / len(values)
    std = math.sqrt(sum((v - mean) ** 2 for v in values) / len(values))
    scaled = [round((v - mean) / std, 6) if std > 0 else 0.0 for v in values]
    return {"scaled": scaled, "params": {"mean": round(mean, 6), "std": round(std, 6)}}
