"""AI and Machine Learning department capabilities."""

from __future__ import annotations

import math
import random
import re
from collections import Counter, defaultdict
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "ai_ml.data.dataset_split",
    "name": "Stratified Dataset Splitter",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "data_engineering",
    "description": "Split labeled or unlabeled records deterministically into train, validation, and test partitions with optional stratification.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Stratified holdout sampling"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["records"],
        "properties": {
            "records": {"type": "array", "minItems": 3},
            "label_key": {"type": "string"},
            "train_ratio": {"type": "number", "minimum": 0.1, "maximum": 0.9},
            "val_ratio": {"type": "number", "minimum": 0.0, "maximum": 0.5},
            "seed": {"type": "integer"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["train", "val", "test", "counts"],
        "properties": {
            "train": {"type": "array"},
            "val": {"type": "array"},
            "test": {"type": "array"},
            "counts": {"type": "object"},
        },
    },
})
def dataset_split(
    records: list[Any],
    label_key: str = "",
    train_ratio: float = 0.7,
    val_ratio: float = 0.15,
    seed: int = 42,
) -> dict[str, Any]:
    if train_ratio + val_ratio >= 1.0:
        raise ValueError("train_ratio + val_ratio must be < 1.0")
    rng = random.Random(seed)
    train, val, test = [], [], []

    if label_key:
        groups: dict[Any, list[Any]] = defaultdict(list)
        for rec in records:
            lbl = rec.get(label_key) if isinstance(rec, dict) else None
            groups[lbl].append(rec)
        for grp in groups.values():
            shuffled = list(grp)
            rng.shuffle(shuffled)
            n = len(shuffled)
            n_train = max(1, int(round(n * train_ratio))) if n >= 2 else n
            n_val = int(round(n * val_ratio))
            if n_train + n_val > n:
                n_val = max(0, n - n_train)
            train.extend(shuffled[:n_train])
            val.extend(shuffled[n_train : n_train + n_val])
            test.extend(shuffled[n_train + n_val :])
    else:
        shuffled = list(records)
        rng.shuffle(shuffled)
        n = len(shuffled)
        n_train = int(round(n * train_ratio))
        n_val = int(round(n * val_ratio))
        train = shuffled[:n_train]
        val = shuffled[n_train : n_train + n_val]
        test = shuffled[n_train + n_val :]

    return {
        "train": train,
        "val": val,
        "test": test,
        "counts": {"train": len(train), "val": len(val), "test": len(test)},
    }


@capability_tool({
    "tool_id": "ai_ml.data.dedup_records",
    "name": "Near-Duplicate Corpus Deduplicator",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "data_engineering",
    "description": "Deduplicate text records using normalized token-shingle Jaccard similarity above a configurable threshold.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Shingle Jaccard deduplication"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["texts"],
        "properties": {
            "texts": {"type": "array", "minItems": 1, "items": {"type": "string"}},
            "threshold": {"type": "number", "minimum": 0.1, "maximum": 1.0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["unique_texts", "removed_count"],
        "properties": {"unique_texts": {"type": "array"}, "removed_count": {"type": "integer"}},
    },
})
def dedup_records(texts: list[str], threshold: float = 0.85) -> dict[str, Any]:
    kept: list[str] = []
    kept_shingles: list[set[str]] = []
    removed = 0
    for txt in texts:
        words = re.findall(r"[a-z0-9]+", txt.lower())
        shingles = {" ".join(words[i : i + 3]) for i in range(max(1, len(words) - 2))}
        is_dup = False
        for prev in kept_shingles:
            union = len(shingles | prev)
            sim = (len(shingles & prev) / union) if union else 1.0
            if sim >= threshold:
                is_dup = True
                break
        if is_dup:
            removed += 1
        else:
            kept.append(txt)
            kept_shingles.append(shingles)
    return {"unique_texts": kept, "removed_count": removed}


@capability_tool({
    "tool_id": "ai_ml.data.pii_anonymize",
    "name": "Corpus PII Redactor",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "data_engineering",
    "description": "Detect and mask emails, phone numbers, SSNs, and IPv4 addresses in text before training or logging.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Regex PII sanitization"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text"],
        "properties": {"text": {"type": "string"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["redacted_text", "findings"],
        "properties": {"redacted_text": {"type": "string"}, "findings": {"type": "object"}},
    },
})
def pii_anonymize(text: str) -> dict[str, Any]:
    patterns = {
        "email": re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
        "ssn": re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
        "ipv4": re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"),
        "phone": re.compile(r"\b(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b"),
    }
    redacted = text
    findings: dict[str, int] = {}
    for label, pat in patterns.items():
        redacted, cnt = pat.subn(f"[{label.upper()}_REDACTED]", redacted)
        findings[label] = cnt
    return {"redacted_text": redacted, "findings": findings}


@capability_tool({
    "tool_id": "ai_ml.data.contamination_check",
    "name": "Train-Eval Benchmark Contamination Detector",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "data_engineering",
    "description": "Detect n-gram overlap contamination between training examples and held-out evaluation prompts.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Brown et al. GPT-3 13-gram contamination check"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["train_texts", "eval_texts"],
        "properties": {
            "train_texts": {"type": "array", "minItems": 1, "items": {"type": "string"}},
            "eval_texts": {"type": "array", "minItems": 1, "items": {"type": "string"}},
            "ngram_n": {"type": "integer", "minimum": 3, "maximum": 15},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["contaminated_eval_indices", "contamination_rate"],
        "properties": {"contaminated_eval_indices": {"type": "array"}, "contamination_rate": {"type": "number"}},
    },
})
def contamination_check(train_texts: list[str], eval_texts: list[str], ngram_n: int = 5) -> dict[str, Any]:
    def ngrams(s: str) -> set[tuple[str, ...]]:
        toks = re.findall(r"[a-z0-9]+", s.lower())
        if len(toks) < ngram_n:
            return {tuple(toks)} if toks else set()
        return {tuple(toks[i : i + ngram_n]) for i in range(len(toks) - ngram_n + 1)}

    train_grams: set[tuple[str, ...]] = set()
    for t in train_texts:
        train_grams.update(ngrams(t))

    contaminated = []
    for idx, ev in enumerate(eval_texts):
        if ngrams(ev) & train_grams:
            contaminated.append(idx)
    rate = round(len(contaminated) / len(eval_texts), 4) if eval_texts else 0.0
    return {"contaminated_eval_indices": contaminated, "contamination_rate": rate}


@capability_tool({
    "tool_id": "ai_ml.model.lora_vram_estimate",
    "name": "LLM & LoRA/QLoRA VRAM Estimator",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "model_development",
    "description": "Estimate total GPU VRAM needed for inference or LoRA/QLoRA fine-tuning based on parameters, precision, context length, and batch size.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Transformer memory accounting"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["params_billions"],
        "properties": {
            "params_billions": {"type": "number", "exclusiveMinimum": 0},
            "quant_bits": {"type": "integer", "enum": [4, 8, 16, 32]},
            "lora_rank": {"type": "integer", "minimum": 0, "maximum": 256},
            "batch_size": {"type": "integer", "minimum": 1},
            "seq_len": {"type": "integer", "minimum": 128},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["weights_gb", "overhead_gb", "total_estimated_gb"],
        "properties": {
            "weights_gb": {"type": "number"},
            "overhead_gb": {"type": "number"},
            "total_estimated_gb": {"type": "number"},
        },
    },
})
def lora_vram_estimate(
    params_billions: float,
    quant_bits: int = 4,
    lora_rank: int = 16,
    batch_size: int = 1,
    seq_len: int = 2048,
) -> dict[str, Any]:
    bytes_per_param = quant_bits / 8.0
    weights_gb = (params_billions * 1e9 * bytes_per_param) / (1024 ** 3)
    adapter_factor = 0.02 * (lora_rank / 16.0) if lora_rank > 0 else 0.0
    activation_gb = (batch_size * seq_len * max(1.0, params_billions) * 0.00025)
    overhead_gb = weights_gb * (0.18 + adapter_factor) + activation_gb
    return {
        "weights_gb": round(weights_gb, 3),
        "overhead_gb": round(overhead_gb, 3),
        "total_estimated_gb": round(weights_gb + overhead_gb, 3),
    }


@capability_tool({
    "tool_id": "ai_ml.eval.classification_metrics",
    "name": "Multi-Class Classification Metrics",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "evaluation",
    "description": "Compute accuracy, macro precision, macro recall, macro F1, and per-class support from ground-truth and predicted labels.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Standard multiclass evaluation"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["y_true", "y_pred"],
        "properties": {
            "y_true": {"type": "array", "minItems": 1},
            "y_pred": {"type": "array", "minItems": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["accuracy", "macro_f1", "per_class"],
        "properties": {"accuracy": {"type": "number"}, "macro_f1": {"type": "number"}, "per_class": {"type": "object"}},
    },
})
def classification_metrics(y_true: list[Any], y_pred: list[Any]) -> dict[str, Any]:
    if len(y_true) != len(y_pred):
        raise ValueError("y_true and y_pred must have equal length.")
    labels = sorted(set(y_true) | set(y_pred), key=str)
    correct = sum(1 for a, b in zip(y_true, y_pred) if a == b)
    per_class: dict[str, dict[str, float]] = {}
    f1s: list[float] = []
    for lbl in labels:
        tp = sum(1 for t, p in zip(y_true, y_pred) if t == lbl and p == lbl)
        fp = sum(1 for t, p in zip(y_true, y_pred) if t != lbl and p == lbl)
        fn = sum(1 for t, p in zip(y_true, y_pred) if t == lbl and p != lbl)
        prec = tp / (tp + fp) if (tp + fp) else 0.0
        rec = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) else 0.0
        per_class[str(lbl)] = {"precision": round(prec, 4), "recall": round(rec, 4), "f1": round(f1, 4)}
        f1s.append(f1)
    return {
        "accuracy": round(correct / len(y_true), 4),
        "macro_f1": round(sum(f1s) / len(f1s), 4),
        "per_class": per_class,
    }


@capability_tool({
    "tool_id": "ai_ml.eval.retrieval_metrics",
    "name": "IR & RAG Retrieval Metrics (MRR, Recall@K, NDCG@K)",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "evaluation",
    "description": "Evaluate ranked retrieval results against relevant item sets using MRR, Recall@K, and NDCG@K.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Jarvelin & Kekalainen NDCG"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["ranked_ids", "relevant_ids"],
        "properties": {
            "ranked_ids": {"type": "array", "minItems": 1, "items": {"type": "string"}},
            "relevant_ids": {"type": "array", "minItems": 1, "items": {"type": "string"}},
            "k": {"type": "integer", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["mrr", "recall_at_k", "ndcg_at_k"],
        "properties": {"mrr": {"type": "number"}, "recall_at_k": {"type": "number"}, "ndcg_at_k": {"type": "number"}},
    },
})
def retrieval_metrics(ranked_ids: list[str], relevant_ids: list[str], k: int = 10) -> dict[str, Any]:
    rel = set(relevant_ids)
    top_k = ranked_ids[:k]
    mrr = 0.0
    for idx, doc_id in enumerate(ranked_ids, start=1):
        if doc_id in rel:
            mrr = 1.0 / idx
            break
    hits = sum(1 for d in top_k if d in rel)
    recall = hits / len(rel) if rel else 0.0
    dcg = sum((1.0 / math.log2(idx + 1)) for idx, d in enumerate(top_k, start=1) if d in rel)
    ideal_hits = min(len(rel), k)
    idcg = sum((1.0 / math.log2(idx + 1)) for idx in range(1, ideal_hits + 1))
    ndcg = (dcg / idcg) if idcg > 0 else 0.0
    return {"mrr": round(mrr, 4), "recall_at_k": round(recall, 4), "ndcg_at_k": round(ndcg, 4)}


@capability_tool({
    "tool_id": "ai_ml.eval.calibration_ece",
    "name": "Confidence Calibration & ECE Calculator",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "evaluation",
    "description": "Compute Expected Calibration Error (ECE) and Brier Score for probabilistic binary predictions.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Guo et al. 2017 On Calibration of Modern Neural Networks"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["confidences", "outcomes"],
        "properties": {
            "confidences": {"type": "array", "items": {"type": "number", "minimum": 0, "maximum": 1}, "minItems": 1},
            "outcomes": {"type": "array", "items": {"type": "integer", "enum": [0, 1]}, "minItems": 1},
            "num_bins": {"type": "integer", "minimum": 2, "maximum": 50},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["ece", "brier_score"],
        "properties": {"ece": {"type": "number"}, "brier_score": {"type": "number"}},
    },
})
def calibration_ece(confidences: list[float], outcomes: list[int], num_bins: int = 10) -> dict[str, Any]:
    if len(confidences) != len(outcomes):
        raise ValueError("confidences and outcomes must match in length.")
    n = len(confidences)
    brier = sum((p - y) ** 2 for p, y in zip(confidences, outcomes)) / n
    ece = 0.0
    for b in range(num_bins):
        lo = b / num_bins
        hi = (b + 1) / num_bins
        pts = [(p, y) for p, y in zip(confidences, outcomes) if (lo <= p < hi) or (b == num_bins - 1 and p == 1.0)]
        if not pts:
            continue
        avg_conf = sum(p for p, _ in pts) / len(pts)
        avg_acc = sum(y for _, y in pts) / len(pts)
        ece += (len(pts) / n) * abs(avg_acc - avg_conf)
    return {"ece": round(ece, 5), "brier_score": round(brier, 5)}
