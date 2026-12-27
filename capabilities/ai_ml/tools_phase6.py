"""Phase 6 expanded verified capabilities for AI & Machine Learning Development."""

from __future__ import annotations

import math
from collections import Counter
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "ai_ml.model.pytorch_conv2d_out_shape",
    "name": "CNN 2D Convolution Output Shape & MACs Calculator",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "model_development",
    "description": "Compute exact output spatial dimensions (H_out, W_out) and multiply-accumulate operations (MACs) for stacked Conv2d specs.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["PyTorch nn.Conv2d Output Geometry Formula"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["height", "width", "in_channels", "layers"],
        "properties": {
            "height": {"type": "integer", "minimum": 1},
            "width": {"type": "integer", "minimum": 1},
            "in_channels": {"type": "integer", "minimum": 1},
            "layers": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["out_channels", "kernel"]}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["final_shape", "total_macs"],
        "properties": {"final_shape": {"type": "array", "items": {"type": "integer"}}, "total_macs": {"type": "integer"}},
    },
})
def pytorch_conv2d_out_shape(
    height: int, width: int, in_channels: int, layers: list[dict[str, Any]]
) -> dict[str, Any]:
    """Trace Conv2d output height/width/channels and compute MACs."""
    h, w, cin = height, width, in_channels
    macs = 0
    for l in layers:
        k = int(l["kernel"])
        s = int(l.get("stride", 1))
        p = int(l.get("padding", 0))
        cout = int(l["out_channels"])
        h = math.floor((h + 2 * p - k) / s) + 1
        w = math.floor((w + 2 * p - k) / s) + 1
        if h <= 0 or w <= 0:
            raise ValueError("Feature map collapsed to non-positive spatial dimensions.")
        macs += h * w * cin * cout * k * k
        cin = cout
    return {"final_shape": [cin, h, w], "total_macs": macs}


@capability_tool({
    "tool_id": "ai_ml.eval.top_k_accuracy_score",
    "name": "Multi-Class Top-1 & Top-K Accuracy Evaluator",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "evaluation",
    "description": "Compute exact Top-1 and Top-K classification accuracy across score vectors and integer target class indices.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["ImageNet Top-K Classification Evaluation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["y_true", "score_rows", "k"],
        "properties": {
            "y_true": {"type": "array", "minItems": 1, "items": {"type": "integer"}},
            "score_rows": {"type": "array", "minItems": 1},
            "k": {"type": "integer", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["top_1_acc", "top_k_acc"],
        "properties": {"top_1_acc": {"type": "number"}, "top_k_acc": {"type": "number"}},
    },
})
def top_k_accuracy_score(y_true: list[int], score_rows: list[list[float]], k: int) -> dict[str, Any]:
    """Evaluate Top-1 and Top-K accuracy from logits or probabilities."""
    if len(y_true) != len(score_rows) or not y_true:
        raise ValueError("y_true and score_rows must have equal non-zero length.")
    t1 = tk = 0
    for yt, row in zip(y_true, score_rows):
        ranked = sorted(range(len(row)), key=lambda i: row[i], reverse=True)
        if ranked[0] == yt:
            t1 += 1
        if yt in ranked[:k]:
            tk += 1
    n = len(y_true)
    return {"top_1_acc": round(t1 / n, 4), "top_k_acc": round(tk / n, 4)}


@capability_tool({
    "tool_id": "ai_ml.data.char_vocab_entropy",
    "name": "Corpus Character Shannon Entropy & ASCII Ratio Profiler",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "data_engineering",
    "description": "Measure Shannon bits-per-character entropy, alphabet vocabulary size, and non-ASCII density of text corpora.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Shannon Information Entropy of Discrete Corpora"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text"],
        "properties": {"text": {"type": "string", "minLength": 2}},
    },
    "output_schema": {
        "type": "object",
        "required": ["bits_per_char", "vocab_size", "non_ascii_pct"],
        "properties": {"bits_per_char": {"type": "number"}, "vocab_size": {"type": "integer"}, "non_ascii_pct": {"type": "number"}},
    },
})
def char_vocab_entropy(text: str) -> dict[str, Any]:
    """Compute discrete character entropy and non-ASCII composition."""
    n = len(text)
    counts = Counter(text)
    ent = -sum((c / n) * math.log2(c / n) for c in counts.values())
    non_ascii = sum(1 for ch in text if ord(ch) > 127)
    return {
        "bits_per_char": round(ent, 4),
        "vocab_size": len(counts),
        "non_ascii_pct": round((non_ascii / n) * 100.0, 2),
    }


@capability_tool({
    "tool_id": "ai_ml.inference.tokens_per_sec_roofline",
    "name": "Memory-Bandwidth Decode Tokens/Sec Roofline Estimator",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "inference_deployment",
    "description": "Estimate theoretical batch-1 autoregressive decode tokens/sec upper bound from GPU memory bandwidth and active model size GB.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["LLM Autoregressive Memory-Bandwidth Roofline Model"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["bandwidth_gb_s", "active_weights_gb"],
        "properties": {
            "bandwidth_gb_s": {"type": "number", "minimum": 10},
            "active_weights_gb": {"type": "number", "minimum": 0.1},
            "efficiency": {"type": "number", "minimum": 0.1, "maximum": 1.0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["theoretical_max_tps", "practical_tps"],
        "properties": {"theoretical_max_tps": {"type": "number"}, "practical_tps": {"type": "number"}},
    },
})
def tokens_per_sec_roofline(
    bandwidth_gb_s: float, active_weights_gb: float, efficiency: float = 0.72
) -> dict[str, Any]:
    """Compute memory-bandwidth bounded decode tok/s estimate."""
    max_tps = bandwidth_gb_s / active_weights_gb
    return {"theoretical_max_tps": round(max_tps, 2), "practical_tps": round(max_tps * efficiency, 2)}
