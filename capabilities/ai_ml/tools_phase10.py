"""Phase 10 expanded verified capabilities for AI & Machine Learning Development."""

from __future__ import annotations

from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "ai_ml.data_engineering.chat_turn_alternation_lint",
    "name": "SFT Multi-Turn User/Assistant Role Alternation Auditor",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "data_engineering",
    "description": "Verify conversational training turns strictly alternate user/assistant after optional system turn and end cleanly on assistant.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Chat Fine-Tuning Alternation Protocol"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["roles"],
        "properties": {"roles": {"type": "array", "minItems": 2, "items": {"type": "string"}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["valid_alternation", "ends_with_assistant", "issues"],
        "properties": {"valid_alternation": {"type": "boolean"}, "ends_with_assistant": {"type": "boolean"}, "issues": {"type": "array"}},
    },
})
def chat_turn_alternation_lint(roles: list[str]) -> dict[str, Any]:
    """Validate chat training turn role transitions strictly."""
    issues: list[str] = []
    start = 1 if roles[0] == "system" else 0
    seq = roles[start:]
    if not seq:
        issues.append("Conversation contains only a system turn.")
    else:
        for idx, r in enumerate(seq):
            exp = "user" if idx % 2 == 0 else "assistant"
            if r != exp:
                issues.append(f"Turn {idx+start}: expected '{exp}', got '{r}'")
                break
    ends_ok = len(roles) > 0 and roles[-1] == "assistant"
    if not ends_ok:
        issues.append("Conversation must end on an 'assistant' target turn.")
    return {"valid_alternation": len(issues) == 0, "ends_with_assistant": ends_ok, "issues": issues}


@capability_tool({
    "tool_id": "ai_ml.model_development.lora_trainable_param_ratio",
    "name": "LoRA Adapter Parameter Count & Base-Model Footprint Calculator",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "model_development",
    "description": "Compute exact trainable LoRA rank-r matrices across layers and target projections returning % of base params.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Hu et al. (2021) LoRA Low-Rank Adaptation Parameter Sizing"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["base_params_millions", "num_layers", "d_model", "rank", "adapted_matrices_per_layer"],
        "properties": {
            "base_params_millions": {"type": "number", "minimum": 1},
            "num_layers": {"type": "integer", "minimum": 1},
            "d_model": {"type": "integer", "minimum": 64},
            "rank": {"type": "integer", "minimum": 1, "maximum": 512},
            "adapted_matrices_per_layer": {"type": "integer", "minimum": 1, "maximum": 12},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["lora_trainable_params", "trainable_pct"],
        "properties": {"lora_trainable_params": {"type": "integer"}, "trainable_pct": {"type": "number"}},
    },
})
def lora_trainable_param_ratio(
    base_params_millions: float, num_layers: int, d_model: int, rank: int, adapted_matrices_per_layer: int
) -> dict[str, Any]:
    """Calculate LoRA trainable parameters and ratio relative to base weights."""
    per_mat = 2 * rank * d_model
    tot_lora = num_layers * adapted_matrices_per_layer * per_mat
    pct = (tot_lora / (base_params_millions * 1_000_000.0)) * 100.0
    return {"lora_trainable_params": int(tot_lora), "trainable_pct": round(pct, 4)}


@capability_tool({
    "tool_id": "ai_ml.evaluation.precision_at_k_recall_at_k",
    "name": "Batch Retrieval Precision@K, Recall@K & Hit@K Scorer",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "evaluation",
    "description": "Compute mean Precision@K, Recall@K, and Hit@K across ranked document predictions vs ground-truth sets.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["IR Precision@K & Recall@K Evaluation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["queries", "k"],
        "properties": {
            "queries": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["ranked_ids", "relevant_ids"]}},
            "k": {"type": "integer", "minimum": 1, "maximum": 100},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["precision_at_k", "recall_at_k", "hit_rate_at_k"],
        "properties": {"precision_at_k": {"type": "number"}, "recall_at_k": {"type": "number"}, "hit_rate_at_k": {"type": "number"}},
    },
})
def precision_at_k_recall_at_k(queries: list[dict[str, Any]], k: int) -> dict[str, Any]:
    """Evaluate ranking Precision@K, Recall@K, and Hit@K across queries."""
    p_sum = r_sum = hits = 0.0
    for q in queries:
        rel = set(str(x) for x in q["relevant_ids"])
        if not rel:
            raise ValueError("relevant_ids cannot be empty.")
        top = [str(x) for x in q["ranked_ids"][:k]]
        tp = sum(1 for cid in top if cid in rel)
        p_sum += tp / k
        r_sum += tp / len(rel)
        if tp > 0:
            hits += 1.0
    n = len(queries)
    return {
        "precision_at_k": round(p_sum / n, 4),
        "recall_at_k": round(r_sum / n, 4),
        "hit_rate_at_k": round(hits / n, 4),
    }


@capability_tool({
    "tool_id": "ai_ml.inference_deployment.speculative_tree_verify_flops",
    "name": "Speculative Decoding Target Verification Overhead Analyzer",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "inference_deployment",
    "description": "Compare target-model tokens generated vs target forward calls for speculative chunk size gamma and average accepted.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Speculative Decoding Target Call Efficiency"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["gamma", "avg_accepted_tokens", "draft_overhead_ratio"],
        "properties": {
            "gamma": {"type": "integer", "minimum": 1, "maximum": 16},
            "avg_accepted_tokens": {"type": "number", "minimum": 0.0},
            "draft_overhead_ratio": {"type": "number", "minimum": 0.0, "maximum": 0.8},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["yielded_tokens_per_step", "net_wall_speedup"],
        "properties": {"yielded_tokens_per_step": {"type": "number"}, "net_wall_speedup": {"type": "number"}},
    },
})
def speculative_tree_verify_flops(
    gamma: int, avg_accepted_tokens: float, draft_overhead_ratio: float
) -> dict[str, Any]:
    """Compute realized token yield per target call & net wall speedup."""
    if avg_accepted_tokens > gamma:
        raise ValueError("avg_accepted_tokens cannot exceed draft length gamma.")
    yielded = avg_accepted_tokens + 1.0
    cost = 1.0 + gamma * draft_overhead_ratio
    return {"yielded_tokens_per_step": round(yielded, 3), "net_wall_speedup": round(yielded / cost, 3)}


@capability_tool({
    "tool_id": "ai_ml.ai_research.scaling_law_chinchilla_tokens",
    "name": "Chinchilla Compute-Optimal Token & Training FLOPs Calculator",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "ai_research",
    "description": "Compute Chinchilla compute-optimal pretraining token count (20x params) and 6ND training FLOPs for model scale.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Hoffmann et al. (2022) Chinchilla 20-Tokens-per-Param Rule"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["model_params_billions"],
        "properties": {"model_params_billions": {"type": "number", "minimum": 0.01}},
    },
    "output_schema": {
        "type": "object",
        "required": ["optimal_tokens_billions", "estimated_training_flops_1e21"],
        "properties": {"optimal_tokens_billions": {"type": "number"}, "estimated_training_flops_1e21": {"type": "number"}},
    },
})
def scaling_law_chinchilla_tokens(model_params_billions: float) -> dict[str, Any]:
    """Calculate compute-optimal pretraining tokens and 6ND FLOP budget."""
    tok_b = model_params_billions * 20.0
    flops_1e21 = (6.0 * (model_params_billions * 1e9) * (tok_b * 1e9)) / 1e21
    return {"optimal_tokens_billions": round(tok_b, 2), "estimated_training_flops_1e21": round(flops_1e21, 3)}
