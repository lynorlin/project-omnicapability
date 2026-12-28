"""Phase 9 expanded verified capabilities for AI & Machine Learning Development."""

from __future__ import annotations

import itertools
import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "ai_ml.data_engineering.prompt_template_var_extract",
    "name": "Prompt Template {Variable} Schema Extractor & Binding Verifier",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "data_engineering",
    "description": "Extract brace placeholders cleanly from prompt templates and verify caller-provided binding dictionaries.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["LLM Prompt Template Placeholder Safety Validation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["template", "variables"],
        "properties": {"template": {"type": "string", "minLength": 4}, "variables": {"type": "object"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["placeholders", "missing_vars", "ready_to_render"],
        "properties": {"placeholders": {"type": "array"}, "missing_vars": {"type": "array"}, "ready_to_render": {"type": "boolean"}},
    },
})
def prompt_template_var_extract(template: str, variables: dict[str, Any]) -> dict[str, Any]:
    """Extract {var} keys and validate variable completeness safely."""
    clean = template.replace("{{", "").replace("}}", "")
    phs = sorted(set(re.findall(r"\{([a-zA-Z_][a-zA-Z0-9_]*)\}", clean)))
    if not phs:
        raise ValueError("No {placeholder} template keys found.")
    missing = [p for p in phs if p not in variables]
    return {"placeholders": phs, "missing_vars": missing, "ready_to_render": len(missing) == 0}


@capability_tool({
    "tool_id": "ai_ml.model_development.adamw_weight_decay_groups",
    "name": "AdamW Weight-Decay Parameter Exclusion Group Partitioner",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "model_development",
    "description": "Partition model parameter names into decayed weights vs no_decay groups (biases, LayerNorm, RMSNorm).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["nanoGPT / PyTorch AdamW Bias & Norm No-Decay Convention"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["param_names"],
        "properties": {"param_names": {"type": "array", "minItems": 1, "items": {"type": "string"}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["decay_params", "no_decay_params"],
        "properties": {"decay_params": {"type": "array"}, "no_decay_params": {"type": "array"}},
    },
})
def adamw_weight_decay_groups(param_names: list[str]) -> dict[str, Any]:
    """Split layer parameter names cleanly into AdamW decay / no-decay groups."""
    no_decay_tokens = ("bias", "layernorm", "ln_", "rmsnorm", "norm.weight", "embedding")
    decay: list[str] = []
    no_decay: list[str] = []
    for p in param_names:
        low = p.lower()
        if any(tok in low for tok in no_decay_tokens):
            no_decay.append(p)
        else:
            decay.append(p)
    return {"decay_params": decay, "no_decay_params": no_decay}


@capability_tool({
    "tool_id": "ai_ml.evaluation.cohen_kappa_rater_agree",
    "name": "Inter-Annotator Nominal Cohen's Kappa Agreement Scorer",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "evaluation",
    "description": "Compute observed accuracy, expected chance agreement, and Cohen's Kappa across two rater annotation sequences.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Cohen (1960) Chance-Corrected Inter-Rater Kappa"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["rater_a", "rater_b"],
        "properties": {"rater_a": {"type": "array", "minItems": 2}, "rater_b": {"type": "array", "minItems": 2}},
    },
    "output_schema": {
        "type": "object",
        "required": ["kappa", "observed_agreement", "chance_agreement"],
        "properties": {"kappa": {"type": "number"}, "observed_agreement": {"type": "number"}, "chance_agreement": {"type": "number"}},
    },
})
def cohen_kappa_rater_agree(rater_a: list[Any], rater_b: list[Any]) -> dict[str, Any]:
    """Compute exact nominal Cohen's Kappa inter-rater reliability."""
    if len(rater_a) != len(rater_b) or not rater_a:
        raise ValueError("rater_a and rater_b must have equal non-zero length.")
    n = len(rater_a)
    labels = sorted({str(x) for x in rater_a} | {str(x) for x in rater_b})
    p0 = sum(1 for a, b in zip(rater_a, rater_b) if str(a) == str(b)) / n
    pe = sum(
        (sum(1 for a in rater_a if str(a) == l) / n) * (sum(1 for b in rater_b if str(b) == l) / n)
        for l in labels
    )
    kappa = (p0 - pe) / (1.0 - pe) if pe < 1.0 else 1.0
    return {"kappa": round(kappa, 4), "observed_agreement": round(p0, 4), "chance_agreement": round(pe, 4)}


@capability_tool({
    "tool_id": "ai_ml.inference_deployment.prefix_cache_hit_savings",
    "name": "KV Prompt Prefix-Cache Token Hit & Latency Reduction Model",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "inference_deployment",
    "description": "Compute uncached vs prefix-cached prefill token fraction across requests sharing a common system/tool prompt prefix.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SGLang / vLLM Automatic Prefix Caching Savings Analysis"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["shared_prefix_tokens", "request_total_tokens"],
        "properties": {
            "shared_prefix_tokens": {"type": "integer", "minimum": 1},
            "request_total_tokens": {"type": "array", "minItems": 2, "items": {"type": "integer", "minimum": 1}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["total_tokens", "saved_prefill_tokens", "prefill_savings_pct"],
        "properties": {"total_tokens": {"type": "integer"}, "saved_prefill_tokens": {"type": "integer"}, "prefill_savings_pct": {"type": "number"}},
    },
})
def prefix_cache_hit_savings(shared_prefix_tokens: int, request_total_tokens: list[int]) -> dict[str, Any]:
    """Calculate prefill token compute saved via shared prompt KV prefix reuse."""
    tot = sum(request_total_tokens)
    saved = sum(min(shared_prefix_tokens, t) for t in request_total_tokens[1:])
    return {
        "total_tokens": tot,
        "saved_prefill_tokens": saved,
        "prefill_savings_pct": round((saved / max(1, tot)) * 100.0, 2),
    }


@capability_tool({
    "tool_id": "ai_ml.ai_research.hyperparam_grid_cartesian",
    "name": "Bounded Reproducible Hyperparameter Sweep Grid Expander",
    "version": "1.0.0",
    "category": "ai_ml",
    "subcategory": "ai_research",
    "description": "Generate indexed Cartesian product experiment configurations from parameter sweep lists safely bounded at max_trials.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Deterministic Hyperparameter Grid Search Expansion"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["param_grid"],
        "properties": {"param_grid": {"type": "object", "minProperties": 1}, "max_trials": {"type": "integer", "minimum": 1, "maximum": 500}},
    },
    "output_schema": {
        "type": "object",
        "required": ["trial_count", "trials", "truncated"],
        "properties": {"trial_count": {"type": "integer"}, "trials": {"type": "array"}, "truncated": {"type": "boolean"}},
    },
})
def hyperparam_grid_cartesian(param_grid: dict[str, list[Any]], max_trials: int = 128) -> dict[str, Any]:
    """Expand hyperparameter grids cleanly with strict combinatorial cap."""
    if not param_grid or any(not v for v in param_grid.values()):
        raise ValueError("param_grid must map every parameter to a non-empty value list.")
    keys = sorted(param_grid.keys())
    all_combos = itertools.product(*(param_grid[k] for k in keys))
    trials = []
    truncated = False
    for idx, vals in enumerate(all_combos):
        if idx >= max_trials:
            truncated = True
            break
        trials.append({"trial_id": idx, "params": dict(zip(keys, vals))})
    return {"trial_count": len(trials), "trials": trials, "truncated": truncated}
