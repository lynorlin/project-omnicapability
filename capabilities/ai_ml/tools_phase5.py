"""Phase 5 expanded verified capabilities for AI & Machine Learning Development."""

from __future__ import annotations

import math
from collections import Counter
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "ai_ml.eval.bleu_ngram_score",
    "name": "Smoothed BLEU-4 Text Generation Metric",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "evaluation",
    "description": "Compute brevity-penalized, add-one smoothed BLEU-4 precision score between reference and hypothesis strings.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Papineni et al. (2002) & Lin/Och Smoothed BLEU"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["reference", "hypothesis"],
        "properties": {"reference": {"type": "string", "minLength": 1}, "hypothesis": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["bleu_4", "brevity_penalty", "precisions"],
        "properties": {"bleu_4": {"type": "number"}, "brevity_penalty": {"type": "number"}, "precisions": {"type": "array"}},
    },
})
def bleu_ngram_score(reference: str, hypothesis: str) -> dict[str, Any]:
    """Compute smoothed BLEU-4 translation/generation similarity cleanly."""
    ref = reference.lower().split()
    hyp = hypothesis.lower().split()
    if not ref or not hyp:
        raise ValueError("Reference and hypothesis must be non-empty.")
    bp = 1.0 if len(hyp) > len(ref) else math.exp(1.0 - len(ref) / len(hyp))
    precs: list[float] = []
    for n in range(1, 5):
        hyp_ng = Counter(tuple(hyp[i : i + n]) for i in range(max(0, len(hyp) - n + 1)))
        ref_ng = Counter(tuple(ref[i : i + n]) for i in range(max(0, len(ref) - n + 1)))
        overlap = sum(min(cnt, ref_ng[g]) for g, cnt in hyp_ng.items())
        denom = max(1, sum(hyp_ng.values()))
        p_n = (overlap + (0.0 if n == 1 else 1.0)) / (denom + (0.0 if n == 1 else 1.0))
        precs.append(max(1e-9, p_n))
    geo_mean = math.exp(sum(math.log(p) for p in precs) / 4.0)
    return {"bleu_4": round(bp * geo_mean, 5), "brevity_penalty": round(bp, 5), "precisions": [round(p, 4) for p in precs]}


@capability_tool({
    "tool_id": "ai_ml.data.stratified_kfold_indices",
    "name": "Stratified K-Fold Cross-Validation Splitter",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "data_engineering",
    "description": "Assign class-balanced fold IDs (0..k-1) across sample labels for leakage-free cross-validation.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Stratified K-Fold Partitioning"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["labels", "n_splits"],
        "properties": {"labels": {"type": "array", "minItems": 4}, "n_splits": {"type": "integer", "minimum": 2, "maximum": 20}},
    },
    "output_schema": {
        "type": "object",
        "required": ["fold_assignments", "fold_counts"],
        "properties": {"fold_assignments": {"type": "array", "items": {"type": "integer"}}, "fold_counts": {"type": "object"}},
    },
})
def stratified_kfold_indices(labels: list[Any], n_splits: int) -> dict[str, Any]:
    """Distribute samples across K folds preserving class stratification and balanced fold sizes."""
    if n_splits > len(labels):
        raise ValueError("n_splits cannot exceed sample count.")
    by_label: dict[str, list[int]] = {}
    for idx, lbl in enumerate(labels):
        by_label.setdefault(str(lbl), []).append(idx)
    folds = [0] * len(labels)
    global_pos = 0
    for idxs in by_label.values():
        for sample_i in idxs:
            folds[sample_i] = global_pos % n_splits
            global_pos += 1
    counts = dict(sorted((str(k), v) for k, v in Counter(folds).items()))
    return {"fold_assignments": folds, "fold_counts": counts}


@capability_tool({
    "tool_id": "ai_ml.inference.kv_vram_concurrency",
    "name": "GPU Serving Max Concurrent Batch & KV-Cache Sizer",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "inference_deployment",
    "description": "Compute maximum concurrent LLM serving requests fitting inside GPU VRAM after model weights reservation.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["vLLM PagedAttention KV-Cache Concurrency Sizing"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["gpu_vram_gb", "model_weights_gb", "kv_mb_per_request"],
        "properties": {
            "gpu_vram_gb": {"type": "number", "minimum": 1},
            "model_weights_gb": {"type": "number", "minimum": 0.2},
            "kv_mb_per_request": {"type": "number", "minimum": 1},
            "reserve_gb": {"type": "number", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["available_kv_gb", "max_concurrent_requests", "fits_model"],
        "properties": {"available_kv_gb": {"type": "number"}, "max_concurrent_requests": {"type": "integer"}, "fits_model": {"type": "boolean"}},
    },
})
def kv_vram_concurrency(
    gpu_vram_gb: float, model_weights_gb: float, kv_mb_per_request: float, reserve_gb: float = 1.0
) -> dict[str, Any]:
    """Estimate maximum concurrent KV-cache requests on target GPU."""
    avail_gb = gpu_vram_gb - model_weights_gb - reserve_gb
    if avail_gb <= 0:
        return {"available_kv_gb": round(avail_gb, 3), "max_concurrent_requests": 0, "fits_model": False}
    max_reqs = int((avail_gb * 1024.0) // kv_mb_per_request)
    return {"available_kv_gb": round(avail_gb, 3), "max_concurrent_requests": max_reqs, "fits_model": True}
