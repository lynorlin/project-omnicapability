"""Phase 9 expanded verified capabilities for Data Science & Analytics."""

from __future__ import annotations

import csv
import io
import re
from datetime import datetime
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "data_science.statistics_outliers.cosine_distance_matrix",
    "name": "NumPy Pairwise Vector Cosine Distance & Nearest-Neighbor Matrix",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "statistics_outliers",
    "description": "Compute exact pairwise cosine distance (1 - cos) matrix across embedding or numeric rows via NumPy.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Vector Space Pairwise Cosine Dissimilarity"],
    "dependencies": ["numpy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["vectors"],
        "properties": {"vectors": {"type": "array", "minItems": 2}},
    },
    "output_schema": {
        "type": "object",
        "required": ["distance_matrix", "row_count"],
        "properties": {"distance_matrix": {"type": "array"}, "row_count": {"type": "integer"}},
    },
})
def cosine_distance_matrix(vectors: list[list[float]]) -> dict[str, Any]:
    """Compute N x N cosine distance matrix cleanly via NumPy."""
    import numpy as np

    mat = np.asarray(vectors, dtype=np.float64)
    if mat.ndim != 2 or mat.shape[0] < 2:
        raise ValueError("Expected 2D matrix with >= 2 vector rows.")
    norms = np.linalg.norm(mat, axis=1, keepdims=True)
    if np.any(norms <= 1e-12):
        raise ValueError("Zero-norm vector cannot produce finite cosine distance.")
    normed = mat / norms
    dist = np.clip(1.0 - (normed @ normed.T), 0.0, 2.0)
    return {"distance_matrix": [[round(float(x), 5) for x in row] for row in dist], "row_count": int(mat.shape[0])}


@capability_tool({
    "tool_id": "data_science.tabular_formats.csv_delimiter_dialect_sniffer",
    "name": "Delimited Text (CSV/TSV/Semicolon/Pipe) Dialect Sniffer",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "tabular_formats",
    "description": "Infer likely field separator character (comma, tab, semicolon, pipe) and parsed column count cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Python csv.Sniffer Delimited Dialect Detection"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["sample_text"],
        "properties": {"sample_text": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["delimiter", "columns_first_row"],
        "properties": {"delimiter": {"type": "string"}, "columns_first_row": {"type": "integer"}},
    },
})
def csv_delimiter_dialect_sniffer(sample_text: str) -> dict[str, Any]:
    """Detect tabular text delimiter and column count cleanly."""
    if not sample_text.strip():
        raise ValueError("sample_text must not be empty.")
    sniffer = csv.Sniffer()
    dialect = sniffer.sniff(sample_text, delimiters=",\t;|")
    first = next(csv.reader(io.StringIO(sample_text.strip()), dialect=dialect))
    return {"delimiter": dialect.delimiter, "columns_first_row": len(first)}


@capability_tool({
    "tool_id": "data_science.forecasting_ml.seasonal_naive_lag_eval",
    "name": "Seasonal Naive Baseline & Mean Absolute Scaled Error (MASE)",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "forecasting_ml",
    "description": "Evaluate forecast accuracy relative to in-sample naive seasonal lag-m step error using Hyndman MASE.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Hyndman & Koehler (2006) MASE Forecast Scale-Free Metric"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["train_history", "actual", "forecast"],
        "properties": {
            "train_history": {"type": "array", "minItems": 3, "items": {"type": "number"}},
            "actual": {"type": "array", "minItems": 1, "items": {"type": "number"}},
            "forecast": {"type": "array", "minItems": 1, "items": {"type": "number"}},
            "season_lag": {"type": "integer", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["mase", "beats_naive_baseline"],
        "properties": {"mase": {"type": "number"}, "beats_naive_baseline": {"type": "boolean"}},
    },
})
def seasonal_naive_lag_eval(
    train_history: list[float], actual: list[float], forecast: list[float], season_lag: int = 1
) -> dict[str, Any]:
    """Compute Hyndman scale-free MASE (<1 beats naive seasonal baseline)."""
    if len(actual) != len(forecast) or len(train_history) <= season_lag:
        raise ValueError("Incompatible series lengths for requested season_lag.")
    naive_diffs = [abs(train_history[i] - train_history[i - season_lag]) for i in range(season_lag, len(train_history))]
    scale = sum(naive_diffs) / len(naive_diffs)
    if scale <= 1e-12:
        raise ValueError("In-sample seasonal naive scale denominator is zero.")
    mae = sum(abs(a - f) for a, f in zip(actual, forecast)) / len(actual)
    mase = mae / scale
    return {"mase": round(mase, 5), "beats_naive_baseline": mase < 1.0}


@capability_tool({
    "tool_id": "data_science.statistics_outliers.gini_lorenz_inequality",
    "name": "Distribution Concentration Gini Coefficient Calculator",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "statistics_outliers",
    "description": "Compute exact sample Gini inequality coefficient [0, 1] over non-negative numeric values via NumPy.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Lorenz Curve Mean Absolute Difference Gini Formula"],
    "dependencies": ["numpy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["values"],
        "properties": {"values": {"type": "array", "minItems": 2, "items": {"type": "number", "minimum": 0}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["gini_coefficient"],
        "properties": {"gini_coefficient": {"type": "number"}},
    },
})
def gini_lorenz_inequality(values: list[float]) -> dict[str, Any]:
    """Compute exact discrete Gini concentration index cleanly."""
    import numpy as np

    arr = np.sort(np.asarray(values, dtype=np.float64))
    tot = float(arr.sum())
    if tot <= 0:
        raise ValueError("Sum of non-negative values must be positive.")
    n = len(arr)
    idx = np.arange(1, n + 1, dtype=np.float64)
    gini = float(((2.0 * idx - n - 1.0) * arr).sum() / (n * tot))
    return {"gini_coefficient": round(gini, 5)}


@capability_tool({
    "tool_id": "data_science.tabular_formats.date_column_iso_normalize",
    "name": "Mixed Format Date Array to ISO-8601 Normalizer",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "tabular_formats",
    "description": "Parse heterogeneous date strings (YYYY-MM-DD, MM/DD/YYYY, YYYY/MM/DD) cleanly into canonical YYYY-MM-DD.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["ISO 8601 Date Canonicalization Pipeline"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["raw_dates"],
        "properties": {"raw_dates": {"type": "array", "minItems": 1, "items": {"type": "string"}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["iso_dates", "count"],
        "properties": {"iso_dates": {"type": "array"}, "count": {"type": "integer"}},
    },
})
def date_column_iso_normalize(raw_dates: list[str]) -> dict[str, Any]:
    """Standardize mixed date string notations cleanly into ISO YYYY-MM-DD."""
    fmts = ("%Y-%m-%d", "%Y/%m/%d", "%m/%d/%Y", "%d-%m-%Y")
    out: list[str] = []
    for raw in raw_dates:
        s = raw.strip()
        parsed = None
        for fmt in fmts:
            try:
                parsed = datetime.strptime(s, fmt).date().isoformat()
                break
            except ValueError:
                continue
        if parsed is None:
            raise ValueError(f"Unrecognized date format: {raw!r}")
        out.append(parsed)
    return {"iso_dates": out, "count": len(out)}
