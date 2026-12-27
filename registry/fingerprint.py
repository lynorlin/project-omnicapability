"""Capability fingerprinting and semantic/structural duplicate prevention."""

from __future__ import annotations

import hashlib
import json
import re
from typing import Iterable

from core.schema import ToolSpec

_STOPWORDS = frozenset({
    "a", "an", "and", "the", "to", "of", "for", "in", "on", "with", "from", "by", "tool", "utility", "helper"
})


def _tokenize(text: str) -> set[str]:
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    return {t for t in tokens if len(t) > 1 and t not in _STOPWORDS}


def _schema_signature(schema: dict) -> list[str]:
    props = schema.get("properties", {}) if isinstance(schema, dict) else {}
    sig = []
    for k in sorted(props.keys()):
        p = props[k] if isinstance(props[k], dict) else {}
        t = p.get("type", "any")
        sig.append(f"{k}:{t}")
    return sig


def compute_capability_fingerprint(spec: ToolSpec) -> str:
    """Compute a deterministic structural + semantic fingerprint for deduplication."""
    payload = {
        "category": spec.category.lower().strip(),
        "subcategory": spec.subcategory.lower().strip(),
        "input_sig": _schema_signature(spec.input_schema),
        "output_sig": _schema_signature(spec.output_schema),
        "tokens": sorted(_tokenize(f"{spec.name} {spec.description}")),
    }
    raw = json.dumps(payload, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def jaccard_similarity(a: set[str], b: set[str]) -> float:
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def check_potential_duplicate(
    candidate: ToolSpec,
    existing: Iterable[ToolSpec],
    similarity_threshold: float = 0.85,
) -> tuple[bool, str | None, float]:
    """Check whether candidate is an exact or near-semantic duplicate of an existing tool."""
    cand_fp = candidate.capability_fingerprint or compute_capability_fingerprint(candidate)
    cand_tokens = _tokenize(f"{candidate.name} {candidate.description}")
    cand_in = set(_schema_signature(candidate.input_schema))
    cand_out = set(_schema_signature(candidate.output_schema))

    for other in existing:
        if other.tool_id == candidate.tool_id:
            continue
        other_fp = other.capability_fingerprint or compute_capability_fingerprint(other)
        if cand_fp == other_fp:
            return True, other.tool_id, 1.0
        if other.category == candidate.category:
            other_tokens = _tokenize(f"{other.name} {other.description}")
            text_sim = jaccard_similarity(cand_tokens, other_tokens)
            in_sim = jaccard_similarity(cand_in, set(_schema_signature(other.input_schema)))
            out_sim = jaccard_similarity(cand_out, set(_schema_signature(other.output_schema)))
            combined = 0.5 * text_sim + 0.25 * in_sim + 0.25 * out_sim
            eff_thresh = similarity_threshold if other.subcategory == candidate.subcategory else max(similarity_threshold, 0.88)
            if combined >= eff_thresh:
                return True, other.tool_id, round(combined, 4)
    return False, None, 0.0
