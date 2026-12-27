"""Phase 5 expanded verified capabilities for Data Science & Analytics."""

from __future__ import annotations

from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "data_science.stats.anova_oneway_f",
    "name": "One-Way ANOVA F-Test Across Multiple Experiment Arms",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "statistics",
    "description": "Compute SciPy one-way ANOVA F-statistic and p-value across 3 or more experimental groups.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SciPy f_oneway Parametric Variance Analysis"],
    "dependencies": ["scipy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["groups"],
        "properties": {"groups": {"type": "array", "minItems": 3, "items": {"type": "array", "minItems": 2, "items": {"type": "number"}}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["f_statistic", "p_value", "significant_95"],
        "properties": {"f_statistic": {"type": "number"}, "p_value": {"type": "number"}, "significant_95": {"type": "boolean"}},
    },
})
def anova_oneway_f(groups: list[list[float]]) -> dict[str, Any]:
    """Run one-way ANOVA across multi-arm numeric experiment samples."""
    from scipy.stats import f_oneway

    res = f_oneway(*groups)
    return {
        "f_statistic": round(float(res.statistic), 5),
        "p_value": round(float(res.pvalue), 6),
        "significant_95": bool(res.pvalue < 0.05),
    }


@capability_tool({
    "tool_id": "data_science.stats.shapiro_normality",
    "name": "Shapiro-Wilk Sample Gaussian Normality Test",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "statistics",
    "description": "Run SciPy Shapiro-Wilk normality hypothesis test returning W-statistic, p-value, and normality check.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Shapiro & Wilk (1965) Biometrika Normality Test"],
    "dependencies": ["scipy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["values"],
        "properties": {"values": {"type": "array", "minItems": 3, "items": {"type": "number"}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["w_statistic", "p_value", "looks_normal_95"],
        "properties": {"w_statistic": {"type": "number"}, "p_value": {"type": "number"}, "looks_normal_95": {"type": "boolean"}},
    },
})
def shapiro_normality(values: list[float]) -> dict[str, Any]:
    """Test sample Gaussian assumption via Shapiro-Wilk test."""
    from scipy.stats import shapiro

    stat, p = shapiro(values)
    return {"w_statistic": round(float(stat), 5), "p_value": round(float(p), 6), "looks_normal_95": bool(p >= 0.05)}


@capability_tool({
    "tool_id": "data_science.transforms.quantile_bin_discretize",
    "name": "Quantile Binning Continuous Feature Discretizer",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "tabular_etl",
    "description": "Partition continuous observations into K quantile buckets using NumPy percentile edges.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Equal-Frequency Quantile Feature Discretization"],
    "dependencies": ["numpy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["values", "n_bins"],
        "properties": {
            "values": {"type": "array", "minItems": 2, "items": {"type": "number"}},
            "n_bins": {"type": "integer", "minimum": 2, "maximum": 20},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["bin_edges", "bin_indices"],
        "properties": {"bin_edges": {"type": "array", "items": {"type": "number"}}, "bin_indices": {"type": "array", "items": {"type": "integer"}}},
    },
})
def quantile_bin_discretize(values: list[float], n_bins: int) -> dict[str, Any]:
    """Discretize numeric array cleanly into quantile bins."""
    import numpy as np

    arr = np.asarray(values, dtype=np.float64)
    qs = np.linspace(0, 100, n_bins + 1)
    edges = np.percentile(arr, qs)
    inner = edges[1:-1]
    bins = np.digitize(arr, inner, right=True).tolist()
    return {"bin_edges": [round(float(e), 4) for e in edges], "bin_indices": [int(b) for b in bins]}
