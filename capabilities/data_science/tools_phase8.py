"""Phase 8 expanded verified capabilities for Data Science & Analytics."""

from __future__ import annotations

from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "data_science.statistics_outliers.weighted_quantile_calc",
    "name": "Exact Sample-Weighted Quantile & Median Estimator",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "statistics_outliers",
    "description": "Compute linear-interpolated weighted quantiles (e.g. 0.25, 0.5, 0.75) from paired observation values and positive weights.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["NumPy Cumulative-Weight Interpolated Quantiles"],
    "dependencies": ["numpy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["values", "weights", "quantiles"],
        "properties": {
            "values": {"type": "array", "minItems": 2, "items": {"type": "number"}},
            "weights": {"type": "array", "minItems": 2, "items": {"type": "number", "minimum": 0}},
            "quantiles": {"type": "array", "minItems": 1, "items": {"type": "number", "minimum": 0, "maximum": 1}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["results"],
        "properties": {"results": {"type": "object"}},
    },
})
def weighted_quantile_calc(
    values: list[float], weights: list[float], quantiles: list[float]
) -> dict[str, Any]:
    """Compute exact linear-interpolated sample-weighted quantiles."""
    import numpy as np

    if len(values) != len(weights):
        raise ValueError("values and weights must have equal length.")
    v = np.asarray(values, dtype=np.float64)
    w = np.asarray(weights, dtype=np.float64)
    if float(w.sum()) <= 0:
        raise ValueError("Total weight must be positive.")
    order = np.argsort(v)
    v, w = v[order], w[order]
    cum = np.cumsum(w) - 0.5 * w
    cum /= float(w.sum())
    res = {str(q): round(float(np.interp(q, cum, v)), 5) for q in quantiles}
    return {"results": res}


@capability_tool({
    "tool_id": "data_science.tabular_formats.schema_type_infer_rows",
    "name": "Tabular Row Array Column Type & Nullable Profiler",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "tabular_formats",
    "description": "Infer strict primitive types (integer/number/boolean/string) and nullability flags for every column across JSON rows.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Tabular Structural Schema Inference"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["rows"],
        "properties": {"rows": {"type": "array", "minItems": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["columns", "column_count"],
        "properties": {"columns": {"type": "object"}, "column_count": {"type": "integer"}},
    },
})
def schema_type_infer_rows(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Infer column primitive types and nullability cleanly."""
    cols = sorted({k for r in rows for k in r.keys()})
    summary: dict[str, dict[str, Any]] = {}
    for col in cols:
        types: set[str] = set()
        nullable = False
        for r in rows:
            val = r.get(col)
            if val is None:
                nullable = True
            elif isinstance(val, bool):
                types.add("boolean")
            elif isinstance(val, int):
                types.add("integer")
            elif isinstance(val, float):
                types.add("number")
            else:
                types.add("string")
        if types == {"integer", "number"}:
            types = {"number"}
        inferred = next(iter(types)) if len(types) == 1 else ("mixed" if types else "null")
        summary[col] = {"type": inferred, "nullable": nullable}
    return {"columns": summary, "column_count": len(summary)}


@capability_tool({
    "tool_id": "data_science.forecasting_ml.holt_double_exp_smooth",
    "name": "Holt Linear-Trend Double Exponential Smoothing Forecaster",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "forecasting_ml",
    "description": "Fit additive Holt linear trend filter (level + slope) over time series y and project h future steps.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Holt (1957) Two-Parameter Exponential Trend Forecasting"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["series", "horizon"],
        "properties": {
            "series": {"type": "array", "minItems": 3, "items": {"type": "number"}},
            "horizon": {"type": "integer", "minimum": 1, "maximum": 60},
            "alpha": {"type": "number", "minimum": 0.01, "maximum": 0.99},
            "beta": {"type": "number", "minimum": 0.01, "maximum": 0.99},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["forecast", "final_level", "final_trend"],
        "properties": {"forecast": {"type": "array"}, "final_level": {"type": "number"}, "final_trend": {"type": "number"}},
    },
})
def holt_double_exp_smooth(
    series: list[float], horizon: int, alpha: float = 0.4, beta: float = 0.2
) -> dict[str, Any]:
    """Forecast trend-following time series using Holt double smoothing."""
    level = float(series[0])
    trend = float(series[1] - series[0])
    for y in series[1:]:
        prev_level = level
        level = alpha * y + (1.0 - alpha) * (level + trend)
        trend = beta * (level - prev_level) + (1.0 - beta) * trend
    fc = [round(level + h * trend, 4) for h in range(1, horizon + 1)]
    return {"forecast": fc, "final_level": round(level, 4), "final_trend": round(trend, 4)}


@capability_tool({
    "tool_id": "data_science.statistics_outliers.zscore_winsorize_clip",
    "name": "Percentile Tail Winsorization & Clamping Preprocessor",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "statistics_outliers",
    "description": "Winsorize extreme sample tails to [p_low, p_high] empirical percentiles via NumPy without dropping rows.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Winsorized Distribution Clamping for Robust ML Preprocessing"],
    "dependencies": ["numpy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["values", "low_pct", "high_pct"],
        "properties": {
            "values": {"type": "array", "minItems": 4, "items": {"type": "number"}},
            "low_pct": {"type": "number", "minimum": 0, "maximum": 45},
            "high_pct": {"type": "number", "minimum": 55, "maximum": 100},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["winsorized", "clipped_count"],
        "properties": {"winsorized": {"type": "array"}, "clipped_count": {"type": "integer"}},
    },
})
def zscore_winsorize_clip(values: list[float], low_pct: float, high_pct: float) -> dict[str, Any]:
    """Clamp extreme sample tails to percentile thresholds via NumPy."""
    import numpy as np

    arr = np.asarray(values, dtype=np.float64)
    lo, hi = np.percentile(arr, [low_pct, high_pct])
    clipped = np.clip(arr, lo, hi)
    changed = int(np.sum(clipped != arr))
    return {"winsorized": [round(float(x), 5) for x in clipped], "clipped_count": changed}
