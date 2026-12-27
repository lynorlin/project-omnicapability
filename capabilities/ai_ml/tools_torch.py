"""PyTorch & SciPy statistical/tensor capabilities for AI and Machine Learning."""

from __future__ import annotations

import math
import time
from typing import Any

import numpy as np
from scipy import stats

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "ai_ml.tensors.torch_matmul_bench",
    "name": "PyTorch Matrix Multiply Compute Benchmark",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "inference_deployment",
    "description": "Run a deterministic PyTorch NxN float32 matrix multiplication micro-benchmark on CPU or CUDA and report GFLOPS.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["PyTorch tensor GEMM benchmark"],
    "dependencies": ["torch"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "properties": {
            "matrix_size": {"type": "integer", "minimum": 32, "maximum": 1024},
            "device": {"type": "string", "enum": ["auto", "cpu"]},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["device_used", "elapsed_ms", "gflops"],
        "properties": {"device_used": {"type": "string"}, "elapsed_ms": {"type": "number"}, "gflops": {"type": "number"}},
    },
})
def torch_matmul_bench(matrix_size: int = 256, device: str = "cpu") -> dict[str, Any]:
    import torch

    dev = "cuda" if (device == "auto" and torch.cuda.is_available()) else "cpu"
    a = torch.randn((matrix_size, matrix_size), dtype=torch.float32, device=dev)
    b = torch.randn((matrix_size, matrix_size), dtype=torch.float32, device=dev)
    if dev == "cuda":
        torch.cuda.synchronize()
    t0 = time.perf_counter()
    _ = torch.matmul(a, b)
    if dev == "cuda":
        torch.cuda.synchronize()
    elapsed_s = max(1e-6, time.perf_counter() - t0)
    flops = 2.0 * (matrix_size ** 3)
    return {
        "device_used": dev,
        "elapsed_ms": round(elapsed_s * 1000.0, 3),
        "gflops": round((flops / elapsed_s) / 1e9, 3),
    }


@capability_tool({
    "tool_id": "ai_ml.eval.cosine_similarity_matrix",
    "name": "Pairwise Embedding Cosine Similarity Matrix",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "evaluation",
    "description": "Compute the NxN pairwise cosine similarity matrix for a batch of embedding vectors using NumPy.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["L2-normalized Gram matrix"],
    "dependencies": ["numpy"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["vectors"],
        "properties": {
            "vectors": {"type": "array", "items": {"type": "array", "items": {"type": "number"}}, "minItems": 2}
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["matrix"],
        "properties": {"matrix": {"type": "array"}},
    },
})
def cosine_similarity_matrix(vectors: list[list[float]]) -> dict[str, Any]:
    mat = np.array(vectors, dtype=float)
    norms = np.linalg.norm(mat, axis=1, keepdims=True)
    norms = np.where(norms == 0, 1.0, norms)
    normed = mat / norms
    sim = normed @ normed.T
    return {"matrix": [[round(float(v), 5) for v in row] for row in sim]}


@capability_tool({
    "tool_id": "ai_ml.stats.scipy_ttest_ind",
    "name": "SciPy Welch Two-Sample t-Test",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "ai_research",
    "description": "Test statistical significance between two model evaluation score samples using Welch's unequal-variance t-test.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Welch 1947 t-test", "SciPy stats.ttest_ind"],
    "dependencies": ["scipy"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["sample_a", "sample_b"],
        "properties": {
            "sample_a": {"type": "array", "items": {"type": "number"}, "minItems": 2},
            "sample_b": {"type": "array", "items": {"type": "number"}, "minItems": 2},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["t_statistic", "p_value", "significant_95"],
        "properties": {"t_statistic": {"type": "number"}, "p_value": {"type": "number"}, "significant_95": {"type": "boolean"}},
    },
})
def scipy_ttest_ind(sample_a: list[float], sample_b: list[float]) -> dict[str, Any]:
    res = stats.ttest_ind(sample_a, sample_b, equal_var=False)
    return {
        "t_statistic": round(float(res.statistic), 5),
        "p_value": round(float(res.pvalue), 6),
        "significant_95": bool(res.pvalue < 0.05),
    }


@capability_tool({
    "tool_id": "ai_ml.stats.scipy_rank_correlation",
    "name": "Spearman & Kendall Rank Correlation",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "evaluation",
    "description": "Compute Spearman rho and Kendall tau rank correlations between predicted rankings and human reference scores.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SciPy spearmanr & kendalltau"],
    "dependencies": ["scipy"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["scores_a", "scores_b"],
        "properties": {
            "scores_a": {"type": "array", "items": {"type": "number"}, "minItems": 3},
            "scores_b": {"type": "array", "items": {"type": "number"}, "minItems": 3},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["spearman_rho", "kendall_tau"],
        "properties": {"spearman_rho": {"type": "number"}, "kendall_tau": {"type": "number"}},
    },
})
def scipy_rank_correlation(scores_a: list[float], scores_b: list[float]) -> dict[str, Any]:
    sp = stats.spearmanr(scores_a, scores_b)
    kt = stats.kendalltau(scores_a, scores_b)
    return {"spearman_rho": round(float(sp.statistic), 5), "kendall_tau": round(float(kt.statistic), 5)}


@capability_tool({
    "tool_id": "ai_ml.model.quantization_error_sim",
    "name": "Uniform Symmetric Quantization SQNR Simulator",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "model_development",
    "description": "Simulate symmetric integer quantization (4-bit or 8-bit) on a float weight vector and measure MSE and SQNR (dB).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Symmetric uniform affine quantization"],
    "dependencies": ["numpy"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["weights", "bits"],
        "properties": {
            "weights": {"type": "array", "items": {"type": "number"}, "minItems": 2},
            "bits": {"type": "integer", "enum": [4, 8]},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["mse", "sqnr_db", "scale"],
        "properties": {"mse": {"type": "number"}, "sqnr_db": {"type": "number"}, "scale": {"type": "number"}},
    },
})
def quantization_error_sim(weights: list[float], bits: int = 8) -> dict[str, Any]:
    w = np.array(weights, dtype=float)
    qmax = (2 ** (bits - 1)) - 1
    max_abs = float(np.max(np.abs(w)))
    scale = max_abs / qmax if max_abs > 0 else 1.0
    q = np.clip(np.round(w / scale), -qmax, qmax)
    w_hat = q * scale
    err = w - w_hat
    mse = float(np.mean(err ** 2))
    sig_pow = float(np.mean(w ** 2))
    sqnr = 10.0 * math.log10(sig_pow / mse) if mse > 0 and sig_pow > 0 else 99.0
    return {"mse": round(mse, 8), "sqnr_db": round(sqnr, 3), "scale": round(scale, 8)}
