"""Phase 11 expanded verified capabilities for Data Science & Analytics."""

from __future__ import annotations

import json
import math
from collections import defaultdict
from typing import Any

from core.runtime.engine import capability_tool


def _hypergeom_pmf(k: int, row1: int, col1: int, total: int) -> float:
    return (math.comb(col1, k) * math.comb(total - col1, row1 - k)) / math.comb(total, row1)


@capability_tool({
    "tool_id": "data_science.statistics_outliers.fisher_exact_two_by_two",
    "name": "Exact 2x2 Hypergeometric Fisher's Exact Two-Sided P-Value",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "statistics_outliers",
    "description": "Compute exact odds ratio and hypergeometric two-sided Fisher exact p-value for small-sample 2x2 contingency tables.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Fisher (1935) Hypergeometric Exact Test"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["a", "b", "c", "d"],
        "properties": {
            "a": {"type": "integer", "minimum": 0},
            "b": {"type": "integer", "minimum": 0},
            "c": {"type": "integer", "minimum": 0},
            "d": {"type": "integer", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["p_value_two_sided", "odds_ratio"],
        "properties": {"p_value_two_sided": {"type": "number"}, "odds_ratio": {"type": "number"}},
    },
})
def fisher_exact_two_by_two(a: int, b: int, c: int, d: int) -> dict[str, Any]:
    """Compute two-sided Fisher's exact p-value using pure combinatorial math."""
    row1 = a + b
    col1 = a + c
    total = a + b + c + d
    if total <= 0 or row1 <= 0 or col1 <= 0:
        raise ValueError("Table margins must be positive.")
    p_obs = _hypergeom_pmf(a, row1, col1, total)
    lo = max(0, row1 + col1 - total)
    hi = min(row1, col1)
    p_val = sum(
        p for k in range(lo, hi + 1)
        if (p := _hypergeom_pmf(k, row1, col1, total)) <= p_obs + 1e-12
    )
    odds = (a * d) / (b * c) if (b * c) > 0 else float("inf")
    return {"p_value_two_sided": round(min(1.0, p_val), 6), "odds_ratio": round(odds, 5) if math.isfinite(odds) else 999999.0}


@capability_tool({
    "tool_id": "data_science.tabular_formats.jsonl_schema_field_coverage",
    "name": "NDJSON / JSONL Record Key Presence & Type Coverage Profiler",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "tabular_formats",
    "description": "Parse JSONL lines and compute per-key non-null coverage percentages and observed data types.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["JSON Lines Schema Profiling"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["jsonl_text"],
        "properties": {"jsonl_text": {"type": "string", "minLength": 2}},
    },
    "output_schema": {
        "type": "object",
        "required": ["record_count", "fields"],
        "properties": {"record_count": {"type": "integer"}, "fields": {"type": "object"}},
    },
})
def jsonl_schema_field_coverage(jsonl_text: str) -> dict[str, Any]:
    """Profile JSONL objects for key presence and value types."""
    lines = [ln.strip() for ln in jsonl_text.splitlines() if ln.strip()]
    if not lines:
        raise ValueError("jsonl_text must contain at least one JSON object line.")
    presence: dict[str, int] = defaultdict(int)
    types: dict[str, set[str]] = defaultdict(set)
    for ln in lines:
        obj = json.loads(ln)
        if not isinstance(obj, dict):
            raise ValueError("Each JSONL line must decode to an object.")
        for k, v in obj.items():
            if v is not None:
                presence[k] += 1
            types[k].add(type(v).__name__)
    n = len(lines)
    summary = {
        k: {"non_null_pct": round((presence[k] / n) * 100.0, 2), "types": sorted(types[k])}
        for k in sorted(types)
    }
    return {"record_count": n, "fields": summary}


@capability_tool({
    "tool_id": "data_science.forecasting_ml.precision_recall_threshold_sweep",
    "name": "Binary Classifier Decision Threshold Optimal-F1 Sweep",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "forecasting_ml",
    "description": "Sweep decision thresholds [0.1..0.9] over predicted probabilities vs true binary labels returning optimal F1 cutoff.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Binary Classification Threshold Calibration"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["scores", "labels"],
        "properties": {"scores": {"type": "array", "minItems": 2}, "labels": {"type": "array", "minItems": 2}},
    },
    "output_schema": {
        "type": "object",
        "required": ["best_threshold", "best_f1", "curve"],
        "properties": {"best_threshold": {"type": "number"}, "best_f1": {"type": "number"}, "curve": {"type": "array"}},
    },
})
def precision_recall_threshold_sweep(scores: list[float], labels: list[int]) -> dict[str, Any]:
    """Evaluate precision, recall, and F1 across thresholds 0.1..0.9."""
    if len(scores) != len(labels) or len(scores) < 2:
        raise ValueError("scores and labels must have equal length >= 2.")
    curve = []
    best_th, best_f1 = 0.5, -1.0
    for step in range(1, 10):
        th = round(step * 0.1, 1)
        tp = sum(1 for s, y in zip(scores, labels) if s >= th and y == 1)
        fp = sum(1 for s, y in zip(scores, labels) if s >= th and y == 0)
        fn = sum(1 for s, y in zip(scores, labels) if s < th and y == 1)
        prec = tp / (tp + fp) if (tp + fp) else 0.0
        rec = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) else 0.0
        curve.append({"threshold": th, "precision": round(prec, 4), "recall": round(rec, 4), "f1": round(f1, 4)})
        if f1 > best_f1:
            best_f1, best_th = f1, th
    return {"best_threshold": best_th, "best_f1": round(best_f1, 4), "curve": curve}


@capability_tool({
    "tool_id": "data_science.statistics_outliers.huber_location_estimator",
    "name": "Iteratively Reweighted Huber M-Estimator Robust Location",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "statistics_outliers",
    "description": "Compute robust Huber M-estimator center using IRLS downweighting extreme outliers relative to MAD scale.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Huber (1964) Robust Estimation of a Location Parameter"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["values"],
        "properties": {"values": {"type": "array", "minItems": 3}, "k": {"type": "number", "exclusiveMinimum": 0}},
    },
    "output_schema": {
        "type": "object",
        "required": ["huber_mean", "sample_mean", "downweighted_count"],
        "properties": {"huber_mean": {"type": "number"}, "sample_mean": {"type": "number"}, "downweighted_count": {"type": "integer"}},
    },
})
def huber_location_estimator(values: list[float], k: float = 1.345) -> dict[str, Any]:
    """Estimate robust Huber M-location via IRLS starting from sample median."""
    xs = sorted(float(v) for v in values)
    n = len(xs)
    if n < 3:
        raise ValueError("Need at least 3 numeric values.")
    med = xs[n // 2] if n % 2 else 0.5 * (xs[n // 2 - 1] + xs[n // 2])
    devs = sorted(abs(x - med) for x in xs)
    mad = devs[n // 2] if n % 2 else 0.5 * (devs[n // 2 - 1] + devs[n // 2])
    scale = 1.4826 * mad
    if scale <= 1e-12:
        return {"huber_mean": round(med, 6), "sample_mean": round(sum(xs) / n, 6), "downweighted_count": 0}
    mu = med
    cutoff = k * scale
    for _ in range(25):
        ws = [1.0 if abs(x - mu) <= cutoff else cutoff / abs(x - mu) for x in xs]
        new_mu = sum(w * x for w, x in zip(ws, xs)) / sum(ws)
        if abs(new_mu - mu) < 1e-9:
            mu = new_mu
            break
        mu = new_mu
    down = sum(1 for x in xs if abs(x - mu) > cutoff)
    return {"huber_mean": round(mu, 6), "sample_mean": round(sum(xs) / n, 6), "downweighted_count": down}


@capability_tool({
    "tool_id": "data_science.tabular_formats.pivot_crosstab_counts",
    "name": "Categorical Row-by-Column Contingency Crosstab & Marginals",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "tabular_formats",
    "description": "Build a 2D frequency table from parallel row/col category lists with total marginal counts.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Categorical Contingency Cross-Tabulation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["row_labels", "col_labels"],
        "properties": {"row_labels": {"type": "array", "minItems": 1}, "col_labels": {"type": "array", "minItems": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["table", "row_totals", "col_totals", "grand_total"],
        "properties": {"table": {"type": "object"}, "row_totals": {"type": "object"}, "col_totals": {"type": "object"}, "grand_total": {"type": "integer"}},
    },
})
def pivot_crosstab_counts(row_labels: list[str], col_labels: list[str]) -> dict[str, Any]:
    """Compute 2D contingency counts and row/column marginals."""
    if len(row_labels) != len(col_labels) or not row_labels:
        raise ValueError("row_labels and col_labels must have matching positive length.")
    r_keys = sorted(set(str(r) for r in row_labels))
    c_keys = sorted(set(str(c) for c in col_labels))
    tbl: dict[str, dict[str, int]] = {r: {c: 0 for c in c_keys} for r in r_keys}
    r_tot: dict[str, int] = {r: 0 for r in r_keys}
    c_tot: dict[str, int] = {c: 0 for c in c_keys}
    for r, c in zip(row_labels, col_labels):
        rs, cs = str(r), str(c)
        tbl[rs][cs] += 1
        r_tot[rs] += 1
        c_tot[cs] += 1
    return {"table": tbl, "row_totals": r_tot, "col_totals": c_tot, "grand_total": len(row_labels)}
