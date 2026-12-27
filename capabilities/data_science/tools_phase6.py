"""Phase 6 expanded verified capabilities for Data Science & Analytics."""

from __future__ import annotations

from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "data_science.stats.kendall_tau_rank",
    "name": "Kendall's Tau-b Non-Parametric Rank Correlation",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "statistics",
    "description": "Compute Kendall's tau-b ordinal association coefficient and two-sided p-value via SciPy.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SciPy kendalltau Concordant/Discordant Pair Test"],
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
        "required": ["tau", "p_value", "significant_95"],
        "properties": {"tau": {"type": "number"}, "p_value": {"type": "number"}, "significant_95": {"type": "boolean"}},
    },
})
def kendall_tau_rank(x: list[float], y: list[float]) -> dict[str, Any]:
    """Compute Kendall tau-b correlation cleanly via SciPy."""
    from scipy.stats import kendalltau

    if len(x) != len(y):
        raise ValueError("x and y must share identical length.")
    res = kendalltau(x, y)
    return {
        "tau": round(float(res.statistic), 5),
        "p_value": round(float(res.pvalue), 6),
        "significant_95": bool(res.pvalue < 0.05),
    }


@capability_tool({
    "tool_id": "data_science.stats.bootstrap_mean_ci",
    "name": "Non-Parametric Percentile Bootstrap 95% Mean CI",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "statistics",
    "description": "Run seeded NumPy bootstrap resampling over an empirical sample to compute percentile 95% confidence bounds.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Efron (1979) Percentile Bootstrap Confidence Interval"],
    "dependencies": ["numpy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["values"],
        "properties": {
            "values": {"type": "array", "minItems": 3, "items": {"type": "number"}},
            "resamples": {"type": "integer", "minimum": 50, "maximum": 5000},
            "seed": {"type": "integer"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["sample_mean", "ci_low", "ci_high"],
        "properties": {"sample_mean": {"type": "number"}, "ci_low": {"type": "number"}, "ci_high": {"type": "number"}},
    },
})
def bootstrap_mean_ci(values: list[float], resamples: int = 1000, seed: int = 42) -> dict[str, Any]:
    """Compute deterministic NumPy percentile bootstrap mean interval."""
    import numpy as np

    arr = np.asarray(values, dtype=np.float64)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(arr), size=(resamples, len(arr)))
    means = arr[idx].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return {"sample_mean": round(float(arr.mean()), 5), "ci_low": round(float(lo), 5), "ci_high": round(float(hi), 5)}


@capability_tool({
    "tool_id": "data_science.ml.silhouette_cluster_score",
    "name": "Euclidean Cluster Silhouette Separation Scorer",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "ml_modeling",
    "description": "Compute exact mean Silhouette Coefficient [-1, +1] measuring cluster cohesion vs nearest-cluster separation via NumPy.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Rousseeuw (1987) Cluster Silhouette Coefficient"],
    "dependencies": ["numpy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["points", "labels"],
        "properties": {"points": {"type": "array", "minItems": 4}, "labels": {"type": "array", "minItems": 4}},
    },
    "output_schema": {
        "type": "object",
        "required": ["silhouette_score", "cluster_count"],
        "properties": {"silhouette_score": {"type": "number"}, "cluster_count": {"type": "integer"}},
    },
})
def silhouette_cluster_score(points: list[list[float]], labels: list[Any]) -> dict[str, Any]:
    """Compute exact cluster Silhouette Coefficient cleanly."""
    import numpy as np

    x = np.asarray(points, dtype=np.float64)
    lbls = [str(l) for l in labels]
    uniq = sorted(set(lbls))
    if len(x) != len(lbls) or len(uniq) < 2:
        raise ValueError("Require matched points/labels with at least 2 distinct clusters.")
    dists = np.sqrt(((x[:, None, :] - x[None, :, :]) ** 2).sum(axis=2))
    sil_vals = []
    for i in range(len(x)):
        my_lbl = lbls[i]
        same_idx = [j for j, l in enumerate(lbls) if l == my_lbl and j != i]
        a_i = float(dists[i, same_idx].mean()) if same_idx else 0.0
        b_candidates = []
        for other in uniq:
            if other == my_lbl:
                continue
            oth_idx = [j for j, l in enumerate(lbls) if l == other]
            b_candidates.append(float(dists[i, oth_idx].mean()))
        b_i = min(b_candidates)
        denom = max(a_i, b_i)
        sil_vals.append(((b_i - a_i) / denom) if denom > 1e-12 else 0.0)
    return {"silhouette_score": round(sum(sil_vals) / len(sil_vals), 5), "cluster_count": len(uniq)}


@capability_tool({
    "tool_id": "data_science.tabular.missingness_matrix_audit",
    "name": "Tabular Dataset Null & Empty-String Missingness Profiler",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "tabular_etl",
    "description": "Measure per-column missing count and completeness % across JSON record arrays cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Data Quality Column Completeness Profiling"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["rows"],
        "properties": {"rows": {"type": "array", "minItems": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["row_count", "completeness_pct_by_col", "fully_complete"],
        "properties": {"row_count": {"type": "integer"}, "completeness_pct_by_col": {"type": "object"}, "fully_complete": {"type": "boolean"}},
    },
})
def missingness_matrix_audit(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Audit column-level null/missing percentages across tabular records."""
    cols = sorted({k for r in rows for k in r.keys()})
    n = len(rows)
    comp: dict[str, float] = {}
    for col in cols:
        present = sum(1 for r in rows if r.get(col) is not None and r.get(col) != "")
        comp[col] = round((present / n) * 100.0, 2)
    return {"row_count": n, "completeness_pct_by_col": comp, "fully_complete": all(v == 100.0 for v in comp.values())}
