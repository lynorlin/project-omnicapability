"""Phase 10 expanded verified capabilities for Data Science & Analytics."""

from __future__ import annotations

import csv
import io
import math
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "data_science.statistics_outliers.mahalanobis_1d_robust_mad",
    "name": "Median & MAD Robust Modified Z-Score Outlier Detector",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "statistics_outliers",
    "description": "Compute Iglewicz & Hoaglin Median Absolute Deviation modified Z-scores cleanly via NumPy flagging |M_i| > 3.5.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Iglewicz & Hoaglin Modified Z-Score MAD Outlier Rule"],
    "dependencies": ["numpy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["values"],
        "properties": {"values": {"type": "array", "minItems": 4, "items": {"type": "number"}}, "threshold": {"type": "number", "minimum": 1.5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["median", "mad", "outlier_indices"],
        "properties": {"median": {"type": "number"}, "mad": {"type": "number"}, "outlier_indices": {"type": "array"}},
    },
})
def mahalanobis_1d_robust_mad(values: list[float], threshold: float = 3.5) -> dict[str, Any]:
    """Identify outliers robustly via MAD modified z-score cleanly."""
    import numpy as np

    arr = np.asarray(values, dtype=np.float64)
    med = float(np.median(arr))
    mad = float(np.median(np.abs(arr - med)))
    if mad <= 1e-12:
        raise ValueError("MAD is zero; modified z-score undefined for constant core.")
    mz = 0.6745 * (arr - med) / mad
    idxs = [int(i) for i, z in enumerate(mz) if abs(float(z)) > threshold]
    return {"median": round(med, 5), "mad": round(mad, 5), "outlier_indices": idxs}


@capability_tool({
    "tool_id": "data_science.tabular_formats.json_unflatten_dotpath",
    "name": "Flat Dotted-Key Dictionary to Nested JSON Structure Inverter",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "tabular_formats",
    "description": "Reconstruct nested hierarchical JSON dictionaries cleanly from flat dot-separated key-value dictionaries.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Hierarchical Key Unflattening Transformation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["flat_map"],
        "properties": {"flat_map": {"type": "object", "minProperties": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["nested", "top_level_keys"],
        "properties": {"nested": {"type": "object"}, "top_level_keys": {"type": "array"}},
    },
})
def json_unflatten_dotpath(flat_map: dict[str, Any]) -> dict[str, Any]:
    """Unflatten dot-separated KV mappings back into nested JSON dicts."""
    if not flat_map:
        raise ValueError("flat_map must not be empty.")
    root: dict[str, Any] = {}
    for dotted_key, val in flat_map.items():
        parts = [p for p in str(dotted_key).split(".") if p]
        if not parts:
            raise ValueError(f"Invalid empty dotted key: {dotted_key!r}")
        cur = root
        for seg in parts[:-1]:
            if seg not in cur or not isinstance(cur[seg], dict):
                cur[seg] = {}
            cur = cur[seg]
        cur[parts[-1]] = val
    return {"nested": root, "top_level_keys": sorted(root.keys())}


@capability_tool({
    "tool_id": "data_science.forecasting_ml.exponential_decay_weights",
    "name": "Sum-to-One Exponential Time-Recency Sample Weight Generator",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "forecasting_ml",
    "description": "Generate normalized chronological recency weights w_t proportional to exp(-lambda * age) for weighted regression.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Exponentially Recency-Weighted Least Squares"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["n_observations", "decay_lambda"],
        "properties": {"n_observations": {"type": "integer", "minimum": 2, "maximum": 500}, "decay_lambda": {"type": "number", "minimum": 0.001, "maximum": 2.0}},
    },
    "output_schema": {
        "type": "object",
        "required": ["weights", "latest_to_oldest_ratio"],
        "properties": {"weights": {"type": "array"}, "latest_to_oldest_ratio": {"type": "number"}},
    },
})
def exponential_decay_weights(n_observations: int, decay_lambda: float) -> dict[str, Any]:
    """Compute chronological sample weights summing strictly to 1.0."""
    raw = [math.exp(-decay_lambda * (n_observations - 1 - t)) for t in range(n_observations)]
    s = sum(raw)
    w = [round(x / s, 6) for x in raw]
    return {"weights": w, "latest_to_oldest_ratio": round(raw[-1] / raw[0], 3)}


@capability_tool({
    "tool_id": "data_science.statistics_outliers.wasserstein_1d_distance",
    "name": "1D Wasserstein Earth Mover's Distribution Shift Distance",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "statistics_outliers",
    "description": "Compute exact first Wasserstein (Earth Mover's) distance between two empirical feature arrays cleanly via SciPy.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SciPy wasserstein_distance Data Drift Metric"],
    "dependencies": ["scipy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["sample_u", "sample_v"],
        "properties": {"sample_u": {"type": "array", "minItems": 2, "items": {"type": "number"}}, "sample_v": {"type": "array", "minItems": 2, "items": {"type": "number"}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["wasserstein_distance"],
        "properties": {"wasserstein_distance": {"type": "number"}},
    },
})
def wasserstein_1d_distance(sample_u: list[float], sample_v: list[float]) -> dict[str, Any]:
    """Compute exact 1D Wasserstein Earth Mover's distance via SciPy."""
    from scipy.stats import wasserstein_distance

    dist = float(wasserstein_distance(sample_u, sample_v))
    return {"wasserstein_distance": round(dist, 5)}


@capability_tool({
    "tool_id": "data_science.tabular_formats.csv_column_type_coerce_audit",
    "name": "CSV Column Strict Type Validation & Malformed Row Auditor",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "tabular_formats",
    "description": "Validate CSV data columns against declared int/float/bool type expectations flagging failing row numbers.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Strict ETL CSV Column Type Verification"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["csv_text", "expected_types"],
        "properties": {"csv_text": {"type": "string", "minLength": 5}, "expected_types": {"type": "object"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["errors", "row_count", "valid"],
        "properties": {"errors": {"type": "array"}, "row_count": {"type": "integer"}, "valid": {"type": "boolean"}},
    },
})
def csv_column_type_coerce_audit(csv_text: str, expected_types: dict[str, str]) -> dict[str, Any]:
    """Verify CSV cell values parse cleanly as expected primitive types."""
    if not csv_text.strip() or not expected_types:
        raise ValueError("Non-blank csv_text and non-empty expected_types required.")
    reader = csv.DictReader(io.StringIO(csv_text.strip()))
    errs: list[dict[str, Any]] = []
    cnt = 0
    for r_idx, row in enumerate(reader, start=2):
        cnt += 1
        for col, tname in expected_types.items():
            val = (row.get(col) or "").strip()
            try:
                if tname == "int":
                    int(val)
                elif tname == "float":
                    float(val)
                elif tname == "bool" and val.lower() not in ("true", "false", "0", "1"):
                    raise ValueError("not bool")
            except ValueError:
                errs.append({"row": r_idx, "column": col, "value": val, "expected": tname})
    if cnt == 0:
        raise ValueError("CSV contains no data rows.")
    return {"errors": errs, "row_count": cnt, "valid": len(errs) == 0}
