"""Phase 4 expanded verified capabilities for Research & Education."""

from __future__ import annotations

import math
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "research.stats.effect_size_hedges_g",
    "name": "Cohen's d & Small-Sample Hedges' g Effect Size Calculator",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "research_eval",
    "description": "Compute pooled standard deviation, Cohen's d, and bias-corrected Hedges' g effect sizes between control and treatment groups.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Hedges (1981) Unbiased Effect Size Estimator"],
    "dependencies": ["numpy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["control", "treatment"],
        "properties": {
            "control": {"type": "array", "minItems": 2, "items": {"type": "number"}},
            "treatment": {"type": "array", "minItems": 2, "items": {"type": "number"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["cohens_d", "hedges_g", "magnitude"],
        "properties": {"cohens_d": {"type": "number"}, "hedges_g": {"type": "number"}, "magnitude": {"type": "string"}},
    },
})
def effect_size_hedges_g(control: list[float], treatment: list[float]) -> dict[str, Any]:
    """Compute standardized effect sizes Cohen's d and Hedges' g."""
    import numpy as np

    a = np.asarray(control, dtype=np.float64)
    b = np.asarray(treatment, dtype=np.float64)
    na, nb = len(a), len(b)
    va, vb = float(np.var(a, ddof=1)), float(np.var(b, ddof=1))
    pooled = math.sqrt(((na - 1) * va + (nb - 1) * vb) / max(1, na + nb - 2))
    if pooled <= 1e-12:
        raise ValueError("Pooled variance is zero.")
    d = float((np.mean(b) - np.mean(a)) / pooled)
    j = 1.0 - (3.0 / max(1.0, 4.0 * (na + nb) - 9.0))
    g = d * j
    abs_g = abs(g)
    mag = "large" if abs_g >= 0.8 else ("medium" if abs_g >= 0.5 else ("small" if abs_g >= 0.2 else "negligible"))
    return {"cohens_d": round(d, 4), "hedges_g": round(g, 4), "magnitude": mag}


@capability_tool({
    "tool_id": "research.stats.power_sample_size",
    "name": "Statistical Power Two-Sample Sample Size Estimator",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "research_eval",
    "description": "Estimate required participants per arm for balanced two-group study given effect size d, alpha, and target power.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Cohen Statistical Power Analysis Normal Approximation"],
    "dependencies": ["scipy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["effect_size_d", "alpha", "power"],
        "properties": {
            "effect_size_d": {"type": "number", "minimum": 0.05},
            "alpha": {"type": "number", "minimum": 0.001, "maximum": 0.2},
            "power": {"type": "number", "minimum": 0.5, "maximum": 0.999},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["n_per_group", "total_sample_size"],
        "properties": {"n_per_group": {"type": "integer"}, "total_sample_size": {"type": "integer"}},
    },
})
def power_sample_size(effect_size_d: float, alpha: float = 0.05, power: float = 0.80) -> dict[str, Any]:
    """Compute required sample size per arm cleanly via SciPy inverse normal CDF."""
    from scipy.stats import norm

    za = float(norm.ppf(1.0 - alpha / 2.0))
    zb = float(norm.ppf(power))
    n = math.ceil(2.0 * (((za + zb) / effect_size_d) ** 2))
    return {"n_per_group": n, "total_sample_size": 2 * n}


@capability_tool({
    "tool_id": "research.citation.apa_reference_format",
    "name": "APA 7th Edition Bibliographic Citation Formatter",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "citations",
    "description": "Format structured paper metadata (authors, year, title, venue, doi) into canonical APA 7th citation strings.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Publication Manual of the American Psychological Association (7th ed.)"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["authors", "year", "title", "venue"],
        "properties": {
            "authors": {"type": "string", "minLength": 2},
            "year": {"type": "integer", "minimum": 1800, "maximum": 2100},
            "title": {"type": "string", "minLength": 2},
            "venue": {"type": "string", "minLength": 2},
            "doi": {"type": "string"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["apa_citation"],
        "properties": {"apa_citation": {"type": "string"}},
    },
})
def apa_reference_format(authors: str, year: int, title: str, venue: str, doi: str = "") -> dict[str, Any]:
    """Build deterministic APA 7th formatted reference string."""
    doi_part = f" https://doi.org/{doi.removeprefix('https://doi.org/').strip()}" if doi.strip() else ""
    citation = f"{authors.strip()} ({year}). {title.strip().rstrip('.')}. *{venue.strip().rstrip('.')}*.{doi_part}"
    return {"apa_citation": citation}
