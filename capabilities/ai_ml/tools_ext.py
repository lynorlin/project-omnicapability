"""AI and Machine Learning Phase 2 capabilities (BPE tokenizer, class balance, vector KNN, ROUGE-L, KV-cache)."""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Any

import numpy as np

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "ai_ml.data.bpe_vocab_estimate",
    "name": "Byte-Pair Encoding (BPE) Merge Trainer",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "data_engineering",
    "description": "Learn Byte-Pair Encoding subword merge rules on a sample text corpus and measure token compression ratio.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Sennrich et al. 2016 BPE Subword Tokenization"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["corpus"],
        "properties": {
            "corpus": {"type": "string", "minLength": 10},
            "num_merges": {"type": "integer", "minimum": 1, "maximum": 100},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["merges", "initial_tokens", "final_tokens", "compression_ratio"],
        "properties": {
            "merges": {"type": "array"},
            "initial_tokens": {"type": "integer"},
            "final_tokens": {"type": "integer"},
            "compression_ratio": {"type": "number"},
        },
    },
})
def bpe_vocab_estimate(corpus: str, num_merges: int = 15) -> dict[str, Any]:
    words = corpus.split()
    vocab: dict[tuple[str, ...], int] = Counter(tuple(list(w) + ["</w>"]) for w in words)
    initial_tokens = sum(len(k) * c for k, c in vocab.items())
    merges: list[list[str]] = []

    for _ in range(num_merges):
        pairs: Counter[tuple[str, str]] = Counter()
        for word_syms, freq in vocab.items():
            for i in range(len(word_syms) - 1):
                pairs[(word_syms[i], word_syms[i + 1])] += freq
        if not pairs:
            break
        best_pair, best_freq = pairs.most_common(1)[0]
        if best_freq < 2:
            break
        merges.append([best_pair[0], best_pair[1]])
        new_vocab: dict[tuple[str, ...], int] = {}
        merged_sym = best_pair[0] + best_pair[1]
        for word_syms, freq in vocab.items():
            out_syms: list[str] = []
            i = 0
            while i < len(word_syms):
                if i < len(word_syms) - 1 and word_syms[i] == best_pair[0] and word_syms[i + 1] == best_pair[1]:
                    out_syms.append(merged_sym)
                    i += 2
                else:
                    out_syms.append(word_syms[i])
                    i += 1
            new_vocab[tuple(out_syms)] = freq
        vocab = new_vocab

    final_tokens = sum(len(k) * c for k, c in vocab.items())
    ratio = round(initial_tokens / max(1, final_tokens), 4)
    return {
        "merges": merges,
        "initial_tokens": initial_tokens,
        "final_tokens": final_tokens,
        "compression_ratio": ratio,
    }


@capability_tool({
    "tool_id": "ai_ml.data.class_balance_audit",
    "name": "Dataset Class Balance & Weight Calculator",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "data_engineering",
    "description": "Compute class counts, imbalance ratio, normalized Shannon entropy, and inverse-frequency class weights.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Balanced cross-entropy class weighting"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["labels"],
        "properties": {"labels": {"type": "array", "minItems": 2}},
    },
    "output_schema": {
        "type": "object",
        "required": ["counts", "imbalance_ratio", "balance_entropy", "class_weights"],
        "properties": {
            "counts": {"type": "object"},
            "imbalance_ratio": {"type": "number"},
            "balance_entropy": {"type": "number"},
            "class_weights": {"type": "object"},
        },
    },
})
def class_balance_audit(labels: list[Any]) -> dict[str, Any]:
    counts = Counter(str(x) for x in labels)
    n = len(labels)
    k = len(counts)
    mx, mn = max(counts.values()), min(counts.values())
    imbalance = round(mx / mn, 4)
    ent = -sum((c / n) * math.log2(c / n) for c in counts.values())
    norm_ent = round(ent / math.log2(k), 4) if k > 1 else 1.0
    weights = {lbl: round(n / (k * c), 4) for lbl, c in counts.items()}
    return {
        "counts": dict(counts),
        "imbalance_ratio": imbalance,
        "balance_entropy": norm_ent,
        "class_weights": weights,
    }


@capability_tool({
    "tool_id": "ai_ml.model.cosine_embedding_knn",
    "name": "NumPy Cosine Nearest-Neighbor Vector Search",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "model_development",
    "description": "Find top-K nearest embedding vectors to a query vector using exact NumPy L2-normalized cosine similarity.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["NumPy exact cosine vector similarity"],
    "dependencies": ["numpy"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["query", "corpus_vectors"],
        "properties": {
            "query": {"type": "array", "items": {"type": "number"}, "minItems": 1},
            "corpus_vectors": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "required": ["id", "vector"],
                    "properties": {"id": {"type": "string"}, "vector": {"type": "array", "items": {"type": "number"}}},
                },
            },
            "top_k": {"type": "integer", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["neighbors"],
        "properties": {"neighbors": {"type": "array"}},
    },
})
def cosine_embedding_knn(query: list[float], corpus_vectors: list[dict[str, Any]], top_k: int = 5) -> dict[str, Any]:
    q = np.array(query, dtype=float)
    qn = np.linalg.norm(q)
    if qn == 0:
        raise ValueError("Query vector must be non-zero.")
    q = q / qn
    scored = []
    for item in corpus_vectors:
        v = np.array(item["vector"], dtype=float)
        vn = np.linalg.norm(v)
        sim = float(np.dot(q, v / vn)) if vn > 0 else 0.0
        scored.append({"id": item["id"], "cosine_similarity": round(sim, 6)})
    scored.sort(key=lambda x: -x["cosine_similarity"])
    return {"neighbors": scored[:top_k]}


@capability_tool({
    "tool_id": "ai_ml.eval.rouge_l_score",
    "name": "ROUGE-L Longest Common Subsequence Evaluator",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "evaluation",
    "description": "Compute token-level ROUGE-L precision, recall, and F1 score via dynamic-programming LCS.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Lin 2004 ROUGE Package"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["candidate", "reference"],
        "properties": {"candidate": {"type": "string", "minLength": 1}, "reference": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["lcs_length", "precision", "recall", "f1"],
        "properties": {
            "lcs_length": {"type": "integer"},
            "precision": {"type": "number"},
            "recall": {"type": "number"},
            "f1": {"type": "number"},
        },
    },
})
def rouge_l_score(candidate: str, reference: str) -> dict[str, Any]:
    c_toks = re.findall(r"[a-z0-9]+", candidate.lower())
    r_toks = re.findall(r"[a-z0-9]+", reference.lower())
    m, n = len(c_toks), len(r_toks)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if c_toks[i - 1] == r_toks[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    lcs = dp[m][n]
    prec = lcs / m if m else 0.0
    rec = lcs / n if n else 0.0
    f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) else 0.0
    return {
        "lcs_length": lcs,
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "f1": round(f1, 4),
    }


@capability_tool({
    "tool_id": "ai_ml.inference.kv_cache_memory",
    "name": "Transformer KV-Cache VRAM Calculator",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "inference_deployment",
    "description": "Compute exact Transformer KV-cache memory footprint in GB from layer count, KV heads, head dimension, context length, batch size, and dtype bytes.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Grouped-Query Attention KV cache formula"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["num_layers", "num_kv_heads", "head_dim", "seq_len"],
        "properties": {
            "num_layers": {"type": "integer", "minimum": 1},
            "num_kv_heads": {"type": "integer", "minimum": 1},
            "head_dim": {"type": "integer", "minimum": 16},
            "seq_len": {"type": "integer", "minimum": 1},
            "batch_size": {"type": "integer", "minimum": 1},
            "bytes_per_elem": {"type": "integer", "enum": [1, 2, 4]},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["kv_cache_gb", "kv_cache_mb"],
        "properties": {"kv_cache_gb": {"type": "number"}, "kv_cache_mb": {"type": "number"}},
    },
})
def kv_cache_memory(
    num_layers: int,
    num_kv_heads: int,
    head_dim: int,
    seq_len: int,
    batch_size: int = 1,
    bytes_per_elem: int = 2,
) -> dict[str, Any]:
    total_bytes = 2 * num_layers * num_kv_heads * head_dim * seq_len * batch_size * bytes_per_elem
    return {
        "kv_cache_mb": round(total_bytes / (1024 ** 2), 3),
        "kv_cache_gb": round(total_bytes / (1024 ** 3), 5),
    }
