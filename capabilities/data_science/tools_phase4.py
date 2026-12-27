"""Phase 4 expanded verified capabilities for Data Science & Analytics."""

from __future__ import annotations

import math
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "data_science.stats.psi_population_stability",
    "name": "Population Stability Index (PSI) Feature Drift Calculator",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "statistics",
    "description": "Compute Population Stability Index (PSI) across aligned baseline vs current bin counts to classify drift severity.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Credit Scoring / ML Monitoring PSI Formula"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["baseline_counts", "current_counts"],
        "properties": {
            "baseline_counts": {"type": "array", "minItems": 2, "items": {"type": "number", "minimum": 0}},
            "current_counts": {"type": "array", "minItems": 2, "items": {"type": "number", "minimum": 0}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["psi", "severity"],
        "properties": {"psi": {"type": "number"}, "severity": {"type": "string"}},
    },
})
def psi_population_stability(baseline_counts: list[float], current_counts: list[float]) -> dict[str, Any]:
    """Compute PSI bin divergence cleanly with small-epsilon smoothing."""
    if len(baseline_counts) != len(current_counts) or len(baseline_counts) < 2:
        raise ValueError("baseline_counts and current_counts must share equal length >= 2.")
    tot_b = max(1e-9, sum(baseline_counts))
    tot_c = max(1e-9, sum(current_counts))
    psi = 0.0
    for b, c in zip(baseline_counts, current_counts):
        pb = max(1e-4, b / tot_b)
        pc = max(1e-4, c / tot_c)
        psi += (pc - pb) * math.log(pc / pb)
    sev = "significant_shift" if psi >= 0.25 else ("moderate_shift" if psi >= 0.1 else "stable")
    return {"psi": round(psi, 5), "severity": sev}


@capability_tool({
    "tool_id": "data_science.ml.roc_auc_score",
    "name": "Trapezoidal ROC-AUC & Youden J Cutoff Calculator",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "statistics",
    "description": "Compute ROC-AUC via trapezoidal integration across sorted probability scores plus optimal Youden J threshold.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Fawcett (2006) Introduction to ROC Analysis"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["y_true", "y_score"],
        "properties": {
            "y_true": {"type": "array", "minItems": 2, "items": {"type": "integer"}},
            "y_score": {"type": "array", "minItems": 2, "items": {"type": "number"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["roc_auc", "best_youden_threshold"],
        "properties": {"roc_auc": {"type": "number"}, "best_youden_threshold": {"type": "number"}},
    },
})
def roc_auc_score(y_true: list[int], y_score: list[float]) -> dict[str, Any]:
    """Compute ROC-AUC and Youden's J threshold cleanly."""
    if len(y_true) != len(y_score):
        raise ValueError("y_true and y_score must have identical length.")
    pos = sum(1 for y in y_true if y == 1)
    neg = len(y_true) - pos
    if pos == 0 or neg == 0:
        raise ValueError("ROC-AUC requires both positive and negative ground-truth samples.")
    pairs = sorted(zip(y_score, y_true), key=lambda x: x[0], reverse=True)
    tp = fp = 0
    pts = [(0.0, 0.0)]
    best_j = -2.0
    best_th = pairs[0][0]
    for score, y in pairs:
        if y == 1:
            tp += 1
        else:
            fp += 1
        tpr = tp / pos
        fpr = fp / neg
        pts.append((fpr, tpr))
        if (tpr - fpr) > best_j:
            best_j = tpr - fpr
            best_th = score
    auc = sum((pts[i][0] - pts[i - 1][0]) * ((pts[i][1] + pts[i - 1][1]) / 2.0) for i in range(1, len(pts)))
    return {"roc_auc": round(auc, 5), "best_youden_threshold": round(float(best_th), 5)}


@capability_tool({
    "tool_id": "data_science.transforms.one_hot_encode",
    "name": "Deterministic Categorical Vocabulary One-Hot Encoder",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "tabular_etl",
    "description": "Fit a sorted unique category vocabulary and transform input labels into sparse binary one-hot feature vectors.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["One-Hot Categorical Feature Encoding"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["values"],
        "properties": {"values": {"type": "array", "minItems": 1, "items": {"type": "string"}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["categories", "matrix"],
        "properties": {"categories": {"type": "array", "items": {"type": "string"}}, "matrix": {"type": "array"}},
    },
})
def one_hot_encode(values: list[str]) -> dict[str, Any]:
    """Encode string labels deterministically into one-hot rows."""
    cats = sorted(set(values))
    idx = {c: i for i, c in enumerate(cats)}
    mat = []
    for v in values:
        row = [0] * len(cats)
        row[idx[v]] = 1
        mat.append(row)
    return {"categories": cats, "matrix": mat}
