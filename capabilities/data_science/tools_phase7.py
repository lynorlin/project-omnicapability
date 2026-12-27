"""Phase 7 expanded verified capabilities for Data Science & Analytics."""

from __future__ import annotations

from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "data_science.statistics.pearson_spearman_compare",
    "name": "Pearson Linear vs Spearman Rank Non-Linearity Comparator",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "statistics_outliers",
    "description": "Compute Pearson r and Spearman rho side by side via SciPy to detect non-linear monotonic distortion.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SciPy pearsonr & spearmanr Monotonic Comparison"],
    "dependencies": ["scipy"],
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
        "required": ["pearson_r", "spearman_rho", "abs_gap"],
        "properties": {"pearson_r": {"type": "number"}, "spearman_rho": {"type": "number"}, "abs_gap": {"type": "number"}},
    },
})
def pearson_spearman_compare(x: list[float], y: list[float]) -> dict[str, Any]:
    """Compare Pearson linear vs Spearman rank correlations cleanly via SciPy."""
    from scipy.stats import pearsonr, spearmanr

    if len(x) != len(y):
        raise ValueError("x and y must share equal length.")
    pr = float(pearsonr(x, y).statistic)
    sr = float(spearmanr(x, y).statistic)
    return {"pearson_r": round(pr, 5), "spearman_rho": round(sr, 5), "abs_gap": round(abs(sr - pr), 5)}


@capability_tool({
    "tool_id": "data_science.forecasting.mape_smape_wmape",
    "name": "Time-Series Forecast Error Suite (MAE, RMSE, sMAPE, WMAPE)",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "forecasting_ml",
    "description": "Compute MAE, RMSE, Symmetric MAPE (%), and Weighted MAPE (%) comparing forecast values against actuals.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Makridakis M-Competition sMAPE & WMAPE Forecast Error"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["actual", "forecast"],
        "properties": {
            "actual": {"type": "array", "minItems": 1, "items": {"type": "number"}},
            "forecast": {"type": "array", "minItems": 1, "items": {"type": "number"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["mae", "rmse", "smape_pct", "wmape_pct"],
        "properties": {"mae": {"type": "number"}, "rmse": {"type": "number"}, "smape_pct": {"type": "number"}, "wmape_pct": {"type": "number"}},
    },
})
def mape_smape_wmape(actual: list[float], forecast: list[float]) -> dict[str, Any]:
    """Calculate scale-invariant and volume-weighted forecast errors."""
    if len(actual) != len(forecast) or not actual:
        raise ValueError("actual and forecast must have matching non-zero length.")
    n = len(actual)
    abs_err = [abs(a - f) for a, f in zip(actual, forecast)]
    mae = sum(abs_err) / n
    rmse = (sum((a - f) ** 2 for a, f in zip(actual, forecast)) / n) ** 0.5
    smape = (sum((2.0 * abs(a - f)) / max(1e-12, abs(a) + abs(f)) for a, f in zip(actual, forecast)) / n) * 100.0
    wmape = (sum(abs_err) / max(1e-12, sum(abs(a) for a in actual))) * 100.0
    return {"mae": round(mae, 4), "rmse": round(rmse, 4), "smape_pct": round(smape, 2), "wmape_pct": round(wmape, 2)}


@capability_tool({
    "tool_id": "data_science.tabular.cardinality_key_uniqueness",
    "name": "Tabular Column Cardinality & Candidate Primary-Key Profiler",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "tabular_formats",
    "description": "Compute distinct value counts, uniqueness ratios, constant columns, and unique candidate primary keys across rows.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Schema Profiling Cardinality & Key Discovery"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["rows"],
        "properties": {"rows": {"type": "array", "minItems": 2}},
    },
    "output_schema": {
        "type": "object",
        "required": ["distinct_counts", "candidate_keys", "constant_columns"],
        "properties": {"distinct_counts": {"type": "object"}, "candidate_keys": {"type": "array"}, "constant_columns": {"type": "array"}},
    },
})
def cardinality_key_uniqueness(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Identify unique candidate keys and zero-variance columns."""
    cols = sorted({k for r in rows for k in r.keys()})
    n = len(rows)
    distinct: dict[str, int] = {}
    cand: list[str] = []
    const: list[str] = []
    for c in cols:
        vals = [r.get(c) for r in rows]
        u = len(set(repr(v) for v in vals))
        distinct[c] = u
        if u == n and all(v is not None for v in vals):
            cand.append(c)
        if u <= 1:
            const.append(c)
    return {"distinct_counts": distinct, "candidate_keys": cand, "constant_columns": const}


@capability_tool({
    "tool_id": "data_science.statistics.iqr_fence_outlier_filter",
    "name": "Tukey 1.5x IQR Fence Outlier Bound & Index Filter",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "statistics_outliers",
    "description": "Calculate Q1, Q3, IQR, lower/upper Tukey fences, and outlier index list via NumPy quantiles.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Tukey (1977) Exploratory Data Analysis Boxplot Fences"],
    "dependencies": ["numpy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["values"],
        "properties": {"values": {"type": "array", "minItems": 4, "items": {"type": "number"}}, "k": {"type": "number", "minimum": 0.5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["lower_fence", "upper_fence", "outlier_indices"],
        "properties": {"lower_fence": {"type": "number"}, "upper_fence": {"type": "number"}, "outlier_indices": {"type": "array"}},
    },
})
def iqr_fence_outlier_filter(values: list[float], k: float = 1.5) -> dict[str, Any]:
    """Compute exact NumPy Tukey IQR fences and outlier element indices."""
    import numpy as np

    arr = np.asarray(values, dtype=np.float64)
    q1, q3 = np.percentile(arr, [25.0, 75.0])
    iqr = float(q3 - q1)
    lo = float(q1 - k * iqr)
    hi = float(q3 + k * iqr)
    idxs = [int(i) for i, v in enumerate(arr) if v < lo or v > hi]
    return {"lower_fence": round(lo, 5), "upper_fence": round(hi, 5), "outlier_indices": idxs}
