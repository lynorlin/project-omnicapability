"""Phase 7 expanded verified capabilities for AI & Machine Learning Development."""

from __future__ import annotations

import math
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "ai_ml.evaluation.reciprocal_rank_mrr",
    "name": "Mean Reciprocal Rank (MRR@K) Retrieval Scorer",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "evaluation",
    "description": "Compute exact Mean Reciprocal Rank (MRR@K) across ranked retrieval prediction lists and gold relevant IDs.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Information Retrieval MRR@K Metric"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["queries"],
        "properties": {
            "queries": {
                "type": "array",
                "minItems": 1,
                "items": {"type": "object", "required": ["ranked_ids", "relevant_ids"]},
            },
            "k": {"type": "integer", "minimum": 1, "maximum": 1000},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["mrr", "hits_at_k_ratio"],
        "properties": {"mrr": {"type": "number"}, "hits_at_k_ratio": {"type": "number"}},
    },
})
def reciprocal_rank_mrr(queries: list[dict[str, Any]], k: int = 10) -> dict[str, Any]:
    """Evaluate Mean Reciprocal Rank cleanly up to cutoff K."""
    rr_sum = 0.0
    hits = 0
    for q in queries:
        rel = set(str(r) for r in q["relevant_ids"])
        ranked = [str(x) for x in q["ranked_ids"][:k]]
        for idx, cid in enumerate(ranked, start=1):
            if cid in rel:
                rr_sum += 1.0 / idx
                hits += 1
                break
    n = len(queries)
    return {"mrr": round(rr_sum / n, 5), "hits_at_k_ratio": round(hits / n, 5)}


@capability_tool({
    "tool_id": "ai_ml.model.transformer_attention_flops",
    "name": "Decoder Transformer Per-Token Attention & MLP FLOPs Estimator",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "model_development",
    "description": "Calculate standard Chinchilla/PaLM decoder forward FLOPs per token including context-dependent attention QK^T cost.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Kaplan / Hoffmann Transformer FLOPs Scaling Analysis"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["num_layers", "d_model", "d_ff", "seq_len"],
        "properties": {
            "num_layers": {"type": "integer", "minimum": 1},
            "d_model": {"type": "integer", "minimum": 64},
            "d_ff": {"type": "integer", "minimum": 64},
            "seq_len": {"type": "integer", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["flops_per_token", "attention_share_pct"],
        "properties": {"flops_per_token": {"type": "integer"}, "attention_share_pct": {"type": "number"}},
    },
})
def transformer_attention_flops(num_layers: int, d_model: int, d_ff: int, seq_len: int) -> dict[str, Any]:
    """Estimate exact decoder-only Transformer forward FLOPs/token."""
    proj = 2 * 4 * (d_model ** 2)
    attn_ctx = 4 * d_model * seq_len
    mlp = 2 * 2 * d_model * d_ff
    per_layer = proj + attn_ctx + mlp
    tot = num_layers * per_layer
    return {"flops_per_token": int(tot), "attention_share_pct": round((attn_ctx / per_layer) * 100.0, 2)}


@capability_tool({
    "tool_id": "ai_ml.data.minhash_jaccard_shingles",
    "name": "Character k-Shingle Jaccard Corpus Near-Duplicate Scorer",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "data_engineering",
    "description": "Compute exact character k-shingle Jaccard similarity between two training text documents for contamination/dedup thresholds.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Broder Character Shingling Document Similarity"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text_a", "text_b"],
        "properties": {
            "text_a": {"type": "string", "minLength": 5},
            "text_b": {"type": "string", "minLength": 5},
            "k": {"type": "integer", "minimum": 2, "maximum": 12},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["jaccard_similarity", "is_near_duplicate"],
        "properties": {"jaccard_similarity": {"type": "number"}, "is_near_duplicate": {"type": "boolean"}},
    },
})
def minhash_jaccard_shingles(text_a: str, text_b: str, k: int = 5) -> dict[str, Any]:
    """Measure exact character k-shingle Jaccard overlap."""
    def _shingles(s: str) -> set[str]:
        norm = " ".join(s.lower().split())
        if len(norm) < k:
            return {norm} if norm else set()
        return {norm[i : i + k] for i in range(len(norm) - k + 1)}

    sa, sb = _shingles(text_a), _shingles(text_b)
    if not sa or not sb:
        raise ValueError("Inputs must contain non-empty shingle sets.")
    sim = len(sa & sb) / len(sa | sb)
    return {"jaccard_similarity": round(sim, 4), "is_near_duplicate": sim >= 0.8}


@capability_tool({
    "tool_id": "ai_ml.inference.continuous_batch_vram_slots",
    "name": "Paged KV-Cache Concurrent Batch Capacity Calculator",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "inference_deployment",
    "description": "Compute maximum concurrent serving sequences fitting in GPU VRAM after subtracting static model weights and runtime overhead.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["vLLM PagedAttention Memory Slot Sizing"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["gpu_vram_gb", "weights_gb", "kv_per_seq_mb"],
        "properties": {
            "gpu_vram_gb": {"type": "number", "minimum": 1.0},
            "weights_gb": {"type": "number", "minimum": 0.1},
            "kv_per_seq_mb": {"type": "number", "minimum": 1.0},
            "reserve_gb": {"type": "number", "minimum": 0.0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["kv_pool_gb", "max_concurrent_seqs"],
        "properties": {"kv_pool_gb": {"type": "number"}, "max_concurrent_seqs": {"type": "integer"}},
    },
})
def continuous_batch_vram_slots(
    gpu_vram_gb: float, weights_gb: float, kv_per_seq_mb: float, reserve_gb: float = 1.5
) -> dict[str, Any]:
    """Compute remaining KV-cache GPU pool and max concurrent request slots."""
    pool_gb = gpu_vram_gb - weights_gb - reserve_gb
    if pool_gb <= 0:
        raise ValueError("Weights + reserve exceed GPU VRAM capacity.")
    slots = math.floor((pool_gb * 1024.0) / kv_per_seq_mb)
    return {"kv_pool_gb": round(pool_gb, 3), "max_concurrent_seqs": int(slots)}
