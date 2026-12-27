"""Phase 8 expanded verified capabilities for AI & Machine Learning Development."""

from __future__ import annotations

import math
import random
from collections import Counter
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "ai_ml.data_engineering.synthetic_minority_oversample",
    "name": "Bounded SMOTE-Style Minority Class Vector Oversampler",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "data_engineering",
    "description": "Upsample underrepresented classes up to majority class size via deterministic seeded linear convex interpolation.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Chawla et al. (2002) SMOTE Synthetic Oversampling"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["vectors", "labels"],
        "properties": {
            "vectors": {"type": "array", "minItems": 4},
            "labels": {"type": "array", "minItems": 4},
            "seed": {"type": "integer"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["balanced_vectors", "balanced_labels", "synthetic_added"],
        "properties": {"balanced_vectors": {"type": "array"}, "balanced_labels": {"type": "array"}, "synthetic_added": {"type": "integer"}},
    },
})
def synthetic_minority_oversample(
    vectors: list[list[float]], labels: list[Any], seed: int = 42
) -> dict[str, Any]:
    """Oversample minority label vectors cleanly via linear interpolation."""
    if len(vectors) != len(labels):
        raise ValueError("vectors and labels must match length.")
    rng = random.Random(seed)
    by_lbl: dict[str, list[list[float]]] = {}
    for v, l in zip(vectors, labels):
        by_lbl.setdefault(str(l), []).append([float(x) for x in v])
    max_n = max(len(vs) for vs in by_lbl.values())
    out_v = [list(v) for v in vectors]
    out_l = [str(l) for l in labels]
    added = 0
    for lbl, grp in sorted(by_lbl.items()):
        while len(grp) + sum(1 for x in out_l[len(vectors) :] if x == lbl) < max_n:
            a = rng.choice(grp)
            b = rng.choice(grp)
            alpha = rng.random()
            syn = [round(ai + alpha * (bi - ai), 6) for ai, bi in zip(a, b)]
            out_v.append(syn)
            out_l.append(lbl)
            added += 1
    return {"balanced_vectors": out_v, "balanced_labels": out_l, "synthetic_added": added}


@capability_tool({
    "tool_id": "ai_ml.model_development.cosine_lr_warmup_schedule",
    "name": "Linear Warmup + Cosine Annealing Learning-Rate Scheduler",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "model_development",
    "description": "Compute exact learning rate trajectory across training steps with linear warmup and cosine decay to min_lr.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Loshchilov & Hutter SGDR Cosine Learning Rate Decay"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["max_lr", "min_lr", "warmup_steps", "total_steps"],
        "properties": {
            "max_lr": {"type": "number", "minimum": 1e-8},
            "min_lr": {"type": "number", "minimum": 0},
            "warmup_steps": {"type": "integer", "minimum": 0},
            "total_steps": {"type": "integer", "minimum": 2, "maximum": 5000},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["lr_schedule", "final_lr"],
        "properties": {"lr_schedule": {"type": "array"}, "final_lr": {"type": "number"}},
    },
})
def cosine_lr_warmup_schedule(
    max_lr: float, min_lr: float, warmup_steps: int, total_steps: int
) -> dict[str, Any]:
    """Generate linear warmup and cosine-annealed learning rates."""
    if warmup_steps >= total_steps or min_lr > max_lr:
        raise ValueError("Require warmup_steps < total_steps and min_lr <= max_lr.")
    lrs: list[float] = []
    for step in range(total_steps):
        if warmup_steps > 0 and step < warmup_steps:
            lr = max_lr * ((step + 1) / warmup_steps)
        else:
            prog = (step - warmup_steps) / max(1, total_steps - warmup_steps - 1)
            lr = min_lr + 0.5 * (max_lr - min_lr) * (1.0 + math.cos(math.pi * prog))
        lrs.append(round(lr, 8))
    return {"lr_schedule": lrs, "final_lr": lrs[-1]}


@capability_tool({
    "tool_id": "ai_ml.evaluation.bootstrap_model_winrate",
    "name": "Paired Bootstrap A/B Model Significance & Win-Rate Evaluator",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "evaluation",
    "description": "Compare two models' paired per-item scores via seeded bootstrap resampling returning win fraction and p-value.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Koehn (2004) Paired Bootstrap Resampling Significance Test"],
    "dependencies": ["numpy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["scores_a", "scores_b"],
        "properties": {
            "scores_a": {"type": "array", "minItems": 4, "items": {"type": "number"}},
            "scores_b": {"type": "array", "minItems": 4, "items": {"type": "number"}},
            "resamples": {"type": "integer", "minimum": 100, "maximum": 5000},
            "seed": {"type": "integer"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["mean_diff_b_minus_a", "b_win_rate", "p_value"],
        "properties": {"mean_diff_b_minus_a": {"type": "number"}, "b_win_rate": {"type": "number"}, "p_value": {"type": "number"}},
    },
})
def bootstrap_model_winrate(
    scores_a: list[float], scores_b: list[float], resamples: int = 1000, seed: int = 42
) -> dict[str, Any]:
    """Perform paired bootstrap comparison between two model score arrays."""
    import numpy as np

    a = np.asarray(scores_a, dtype=np.float64)
    b = np.asarray(scores_b, dtype=np.float64)
    if a.shape != b.shape:
        raise ValueError("scores_a and scores_b must match length.")
    diff = b - a
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(diff), size=(resamples, len(diff)))
    boot_means = diff[idx].mean(axis=1)
    win_rate = float(np.mean(boot_means > 0.0))
    p_val = 2.0 * min(float(np.mean(boot_means <= 0.0)), win_rate)
    return {
        "mean_diff_b_minus_a": round(float(diff.mean()), 5),
        "b_win_rate": round(win_rate, 4),
        "p_value": round(min(1.0, p_val), 5),
    }


@capability_tool({
    "tool_id": "ai_ml.ai_research.ablation_delta_matrix",
    "name": "Controlled Ablation Study Marginal Impact & Bottleneck Ranker",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "ai_research",
    "description": "Measure per-component ablation metric drop relative to full baseline score and rank most impactful modules.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Controlled Ablation Experimental Attribution"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["full_score", "ablations"],
        "properties": {
            "full_score": {"type": "number"},
            "ablations": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["component_removed", "score"]}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["most_critical_component", "ranked_impacts"],
        "properties": {"most_critical_component": {"type": "string"}, "ranked_impacts": {"type": "array"}},
    },
})
def ablation_delta_matrix(full_score: float, ablations: list[dict[str, Any]]) -> dict[str, Any]:
    """Quantify each removed component's contribution against baseline."""
    rows = []
    for ab in ablations:
        drop = full_score - float(ab["score"])
        rows.append({"component": str(ab["component_removed"]), "score_drop": round(drop, 5)})
    rows.sort(key=lambda r: r["score_drop"], reverse=True)
    return {"most_critical_component": rows[0]["component"], "ranked_impacts": rows}
