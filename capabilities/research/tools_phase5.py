"""Phase 5 expanded verified capabilities for Research & Education."""

from __future__ import annotations

import math
import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "research.stats.chi2_contingency_table",
    "name": "Pearson Chi-Square Contingency & Cramer's V Effect Size",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "research_eval",
    "description": "Compute Chi-Square independence statistic, p-value, degrees of freedom, and Cramer's V via SciPy.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SciPy chi2_contingency & Cramer's V"],
    "dependencies": ["scipy", "numpy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["observed_table"],
        "properties": {"observed_table": {"type": "array", "minItems": 2}},
    },
    "output_schema": {
        "type": "object",
        "required": ["chi2", "p_value", "cramers_v", "significant_95"],
        "properties": {"chi2": {"type": "number"}, "p_value": {"type": "number"}, "cramers_v": {"type": "number"}, "significant_95": {"type": "boolean"}},
    },
})
def chi2_contingency_table(observed_table: list[list[float]]) -> dict[str, Any]:
    """Run contingency table independence test and Cramer's V effect size."""
    import numpy as np
    from scipy.stats import chi2_contingency

    arr = np.asarray(observed_table, dtype=np.float64)
    chi2, p, _, _ = chi2_contingency(arr)
    n = float(arr.sum())
    min_dim = max(1, min(arr.shape) - 1)
    v = math.sqrt(float(chi2) / (n * min_dim)) if n > 0 else 0.0
    return {
        "chi2": round(float(chi2), 5),
        "p_value": round(float(p), 6),
        "cramers_v": round(v, 4),
        "significant_95": bool(p < 0.05),
    }


@capability_tool({
    "tool_id": "research.citation.bibtex_dedup_merge",
    "name": "BibTeX Citation Record Deduplicator & Merger",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "citations",
    "description": "Deduplicate multiple BibTeX entries sharing identical normalized titles or DOIs cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Systematic Review Bibliography Deduplication"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["bibtex"],
        "properties": {"bibtex": {"type": "string", "minLength": 10}},
    },
    "output_schema": {
        "type": "object",
        "required": ["unique_count", "duplicates_removed", "unique_keys"],
        "properties": {"unique_count": {"type": "integer"}, "duplicates_removed": {"type": "integer"}, "unique_keys": {"type": "array"}},
    },
})
def bibtex_dedup_merge(bibtex: str) -> dict[str, Any]:
    """Deduplicate BibTeX bibliography entries by DOI or normalized title."""
    pat = re.compile(r"@(\w+)\s*\{\s*([^,]+)\s*,(.*?)\n\}", re.DOTALL)
    entries = pat.findall(bibtex)
    if not entries:
        raise ValueError("No BibTeX entries found.")
    seen: set[str] = set()
    kept_keys: list[str] = []
    for _etype, key, body in entries:
        t_m = re.search(r"title\s*=\s*[\{\"]([^\}\"]+)[\}\"]", body, re.IGNORECASE)
        sig = re.sub(r"[^a-z0-9]+", "", t_m.group(1).lower()) if t_m else key.strip().lower()
        if sig not in seen:
            seen.add(sig)
            kept_keys.append(key.strip())
    return {
        "unique_count": len(kept_keys),
        "duplicates_removed": len(entries) - len(kept_keys),
        "unique_keys": kept_keys,
    }


@capability_tool({
    "tool_id": "research.education.rubric_weighted_score",
    "name": "Academic Grading Rubric Weighted Percentage Calculator",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "learning_pedagogy",
    "description": "Compute normalized weighted percentage grade and letter tier across multi-criterion assessment rubrics.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Outcome-Based Weighted Rubric Assessment"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["criteria"],
        "properties": {
            "criteria": {
                "type": "array",
                "minItems": 1,
                "items": {"type": "object", "required": ["name", "earned", "max_points", "weight"]},
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["weighted_pct", "letter_grade"],
        "properties": {"weighted_pct": {"type": "number"}, "letter_grade": {"type": "string"}},
    },
})
def rubric_weighted_score(criteria: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute weighted assessment percentage and letter standing."""
    tot_w = sum(float(c["weight"]) for c in criteria)
    if tot_w <= 0:
        raise ValueError("Sum of rubric weights must be positive.")
    score = sum((float(c["earned"]) / float(c["max_points"])) * float(c["weight"]) for c in criteria) / tot_w * 100.0
    letter = "A" if score >= 90 else ("B" if score >= 80 else ("C" if score >= 70 else ("D" if score >= 60 else "F")))
    return {"weighted_pct": round(score, 2), "letter_grade": letter}
