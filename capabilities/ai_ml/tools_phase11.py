"""Phase 11 expanded verified capabilities for AI & Machine Learning."""

from __future__ import annotations

from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "ai_ml.data_engineering.alpaca_instruct_schema_lint",
    "name": "Instruction-Tuning Alpaca Record Quality & Empty Field Linter",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "data_engineering",
    "description": "Audit instruction-tuning JSON records for missing/blank instruction/output keys and instruction-output echo leaks.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Instruction Fine-Tuning Dataset Hygiene"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["records"],
        "properties": {"records": {"type": "array", "minItems": 1, "items": {"type": "object"}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["valid_count", "invalid_indices", "clean"],
        "properties": {"valid_count": {"type": "integer"}, "invalid_indices": {"type": "array"}, "clean": {"type": "boolean"}},
    },
})
def alpaca_instruct_schema_lint(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Validate instruction-output pairs for instruction SFT datasets."""
    if not records:
        raise ValueError("records must not be empty.")
    bad: list[int] = []
    for idx, rec in enumerate(records):
        inst = str(rec.get("instruction", "")).strip()
        out = str(rec.get("output", "")).strip()
        if not inst or not out or inst == out:
            bad.append(idx)
    return {"valid_count": len(records) - len(bad), "invalid_indices": bad, "clean": len(bad) == 0}


@capability_tool({
    "tool_id": "ai_ml.model_development.flash_attention_memory_savings",
    "name": "Standard O(N^2) vs FlashAttention O(N) Activation Memory Model",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "model_development",
    "description": "Compare quadratic N x N attention matrix VRAM against linear FlashAttention activation footprint.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Dao et al. FlashAttention: Fast and Memory-Efficient Exact Attention"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["batch_size", "num_heads", "seq_len"],
        "properties": {
            "batch_size": {"type": "integer", "minimum": 1},
            "num_heads": {"type": "integer", "minimum": 1},
            "seq_len": {"type": "integer", "minimum": 64},
            "bytes_per_elem": {"type": "integer", "enum": [2, 4]},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["standard_mb", "flash_mb", "reduction_factor"],
        "properties": {"standard_mb": {"type": "number"}, "flash_mb": {"type": "number"}, "reduction_factor": {"type": "number"}},
    },
})
def flash_attention_memory_savings(batch_size: int, num_heads: int, seq_len: int, bytes_per_elem: int = 2) -> dict[str, Any]:
    """Compare standard O(N^2) score materialization vs FlashAttention O(N) log-sum-exp stats memory."""
    std_bytes = batch_size * num_heads * seq_len * seq_len * bytes_per_elem * 2
    flash_bytes = batch_size * num_heads * seq_len * 4 * 2
    std_mb = std_bytes / (1024.0 * 1024.0)
    flash_mb = flash_bytes / (1024.0 * 1024.0)
    return {"standard_mb": round(std_mb, 3), "flash_mb": round(flash_mb, 4), "reduction_factor": round(std_bytes / max(1, flash_bytes), 2)}


@capability_tool({
    "tool_id": "ai_ml.evaluation.brier_score_calibration",
    "name": "Binary Probability Brier Score & Skill Improvement Scorer",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "evaluation",
    "description": "Compute proper scoring rule Brier score and Brier Skill Score relative to climatological base-rate forecasting.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Brier (1950) Verification of Forecasts Expressed in Terms of Probability"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["probs", "labels"],
        "properties": {"probs": {"type": "array", "minItems": 2}, "labels": {"type": "array", "minItems": 2}},
    },
    "output_schema": {
        "type": "object",
        "required": ["brier_score", "brier_skill_score", "base_rate"],
        "properties": {"brier_score": {"type": "number"}, "brier_skill_score": {"type": "number"}, "base_rate": {"type": "number"}},
    },
})
def brier_score_calibration(probs: list[float], labels: list[int]) -> dict[str, Any]:
    """Compute Brier score and Brier Skill Score over binary probability predictions."""
    if len(probs) != len(labels) or len(probs) < 2:
        raise ValueError("probs and labels must match and have length >= 2.")
    ps = [float(p) for p in probs]
    ys = [int(y) for y in labels]
    if any(not (0.0 <= p <= 1.0) for p in ps) or any(y not in (0, 1) for y in ys):
        raise ValueError("probs must be in [0, 1] and labels in {0, 1}.")
    brier = sum((p - y) ** 2 for p, y in zip(ps, ys)) / len(ps)
    base = sum(ys) / len(ys)
    ref = base * (1.0 - base)
    bss = 1.0 - (brier / ref) if ref > 0 else 0.0
    return {"brier_score": round(brier, 6), "brier_skill_score": round(bss, 5), "base_rate": round(base, 4)}


@capability_tool({
    "tool_id": "ai_ml.inference_deployment.tensor_parallel_allreduce_comm",
    "name": "Distributed Tensor-Parallel AllReduce Activation Link Bandwidth Model",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "inference_deployment",
    "description": "Estimate per-token multi-GPU ring AllReduce byte traffic and link time across tensor-parallel transformer layers.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Megatron-LM Tensor Parallelism Communication Complexity"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["tp_degree", "hidden_size", "num_layers", "link_gbps"],
        "properties": {
            "tp_degree": {"type": "integer", "minimum": 2},
            "hidden_size": {"type": "integer", "minimum": 128},
            "num_layers": {"type": "integer", "minimum": 1},
            "link_gbps": {"type": "number", "exclusiveMinimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["bytes_per_token", "comm_ms_per_token"],
        "properties": {"bytes_per_token": {"type": "number"}, "comm_ms_per_token": {"type": "number"}},
    },
})
def tensor_parallel_allreduce_comm(tp_degree: int, hidden_size: int, num_layers: int, link_gbps: float) -> dict[str, Any]:
    """Compute ring AllReduce volume across 2 all-reduces per decoder layer."""
    ring_factor = 2.0 * (tp_degree - 1) / tp_degree
    per_layer_bytes = 2.0 * ring_factor * hidden_size * 2.0
    tot_bytes = per_layer_bytes * num_layers
    comm_s = (tot_bytes * 8.0) / (link_gbps * 1e9)
    return {"bytes_per_token": round(tot_bytes, 2), "comm_ms_per_token": round(comm_s * 1000.0, 4)}


@capability_tool({
    "tool_id": "ai_ml.ai_research.early_stopping_patience_eval",
    "name": "Validation Loss Trajectory Early-Stopping & Best Checkpoint Finder",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "ai_research",
    "description": "Simulate early stopping over validation loss checkpoints with min_delta and patience criteria.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Prechelt Early Stopping Regularization Criteria"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["val_losses", "patience"],
        "properties": {"val_losses": {"type": "array", "minItems": 2}, "patience": {"type": "integer", "minimum": 1}, "min_delta": {"type": "number", "minimum": 0}},
    },
    "output_schema": {
        "type": "object",
        "required": ["stopped", "stop_epoch", "best_epoch", "best_loss"],
        "properties": {"stopped": {"type": "boolean"}, "stop_epoch": {"type": "integer"}, "best_epoch": {"type": "integer"}, "best_loss": {"type": "number"}},
    },
})
def early_stopping_patience_eval(val_losses: list[float], patience: int, min_delta: float = 0.001) -> dict[str, Any]:
    """Evaluate when early stopping triggers on a validation loss sequence."""
    losses = [float(x) for x in val_losses]
    if len(losses) < 2:
        raise ValueError("val_losses must contain >= 2 values.")
    best = losses[0]
    best_ep = 0
    wait = 0
    for ep, val in enumerate(losses[1:], start=1):
        if best - val >= min_delta:
            best = val
            best_ep = ep
            wait = 0
        else:
            wait += 1
            if wait >= patience:
                return {"stopped": True, "stop_epoch": ep, "best_epoch": best_ep, "best_loss": best}
    return {"stopped": False, "stop_epoch": len(losses) - 1, "best_epoch": best_ep, "best_loss": best}
