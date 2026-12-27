"""Phase 11 expanded verified capabilities for Research & Education."""

from __future__ import annotations

import math
import re
from typing import Any

from core.runtime.engine import capability_tool

_STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "are", "was", "were", "will", "into",
    "have", "has", "can", "may", "not", "but", "all", "any", "use", "using", "used", "such",
    "than", "then", "also", "more", "most", "each", "over", "under", "between", "about",
}


@capability_tool({
    "tool_id": "research.citations_literature.arxiv_id_parse_normalize",
    "name": "arXiv Identifier Validator, Date Decoder & Canonical Abs URL",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "citations_literature",
    "description": "Validate modern (YYMM.NNNNN[vN]) and legacy (archive/YYMMNNN) arXiv IDs and return canonical HTTPS URL.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["arXiv Identifier Syntax Specification"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["arxiv_id"],
        "properties": {"arxiv_id": {"type": "string", "minLength": 7}},
    },
    "output_schema": {
        "type": "object",
        "required": ["valid", "canonical_id", "year", "canonical_url"],
        "properties": {"valid": {"type": "boolean"}, "canonical_id": {"type": "string"}, "year": {"type": "integer"}, "canonical_url": {"type": "string"}},
    },
})
def arxiv_id_parse_normalize(arxiv_id: str) -> dict[str, Any]:
    """Validate and normalize arXiv preprint identifiers."""
    clean = re.sub(r"^arXiv:\s*", "", arxiv_id.strip(), flags=re.IGNORECASE)
    m_new = re.fullmatch(r"(\d{2})(\d{2})\.(\d{4,5})(v\d+)?", clean)
    if m_new:
        yy, mm = int(m_new.group(1)), int(m_new.group(2))
        if not (1 <= mm <= 12):
            return {"valid": False, "canonical_id": "", "year": 0, "canonical_url": ""}
        yr = 2000 + yy
        return {"valid": True, "canonical_id": clean, "year": yr, "canonical_url": f"https://arxiv.org/abs/{clean}"}
    m_old = re.fullmatch(r"([a-z-]+(?:\.[A-Z]{2})?)/(\d{2})(\d{2})(\d{3})(v\d+)?", clean)
    if m_old:
        yy, mm = int(m_old.group(2)), int(m_old.group(3))
        if not (1 <= mm <= 12):
            return {"valid": False, "canonical_id": "", "year": 0, "canonical_url": ""}
        yr = (1900 + yy) if yy >= 91 else (2000 + yy)
        return {"valid": True, "canonical_id": clean, "year": yr, "canonical_url": f"https://arxiv.org/abs/{clean}"}
    raise ValueError("Input is not a syntactically valid arXiv identifier.")


@capability_tool({
    "tool_id": "research.knowledge_synthesis.fixed_effect_meta_analysis",
    "name": "Inverse-Variance Fixed-Effect Meta-Analysis & I^2 Heterogeneity",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "knowledge_synthesis",
    "description": "Compute inverse-variance pooled effect size, 95% CI, Cochran's Q, and I-squared heterogeneity percentage.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Borenstein et al. Fixed-Effect Inverse-Variance Meta-Analysis"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["studies"],
        "properties": {"studies": {"type": "array", "minItems": 2, "items": {"type": "object", "required": ["effect", "se"]}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["pooled_effect", "ci95_low", "ci95_high", "i_squared_pct"],
        "properties": {"pooled_effect": {"type": "number"}, "ci95_low": {"type": "number"}, "ci95_high": {"type": "number"}, "i_squared_pct": {"type": "number"}},
    },
})
def fixed_effect_meta_analysis(studies: list[dict[str, float]]) -> dict[str, Any]:
    """Pool study effect estimates via exact inverse-variance weighting."""
    if len(studies) < 2:
        raise ValueError("Need at least 2 studies for meta-analysis.")
    ys = [float(s["effect"]) for s in studies]
    ses = [float(s["se"]) for s in studies]
    if any(se <= 0 for se in ses):
        raise ValueError("All study standard errors must be positive.")
    ws = [1.0 / (se * se) for se in ses]
    sum_w = sum(ws)
    pooled = sum(w * y for w, y in zip(ws, ys)) / sum_w
    se_pooled = math.sqrt(1.0 / sum_w)
    q = sum(w * ((y - pooled) ** 2) for w, y in zip(ws, ys))
    df = len(studies) - 1
    i2 = max(0.0, ((q - df) / q) * 100.0) if q > 0 else 0.0
    return {
        "pooled_effect": round(pooled, 5),
        "se_pooled": round(se_pooled, 5),
        "ci95_low": round(pooled - 1.96 * se_pooled, 5),
        "ci95_high": round(pooled + 1.96 * se_pooled, 5),
        "cochrans_q": round(q, 4),
        "i_squared_pct": round(i2, 2),
    }


@capability_tool({
    "tool_id": "research.learning_pedagogy.flesch_grade_vocabulary_gap",
    "name": "Academic Passage Long-Word Glossary Candidate Extractor",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "learning_pedagogy",
    "description": "Identify technical/polysyllabic terms >= 9 chars outside common stopwords needing learner glossary definitions.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Academic Vocabulary Load Assessment"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text"],
        "properties": {"text": {"type": "string", "minLength": 15}, "min_chars": {"type": "integer", "minimum": 6}},
    },
    "output_schema": {
        "type": "object",
        "required": ["candidate_terms", "term_density_pct"],
        "properties": {"candidate_terms": {"type": "array"}, "term_density_pct": {"type": "number"}},
    },
})
def flesch_grade_vocabulary_gap(text: str, min_chars: int = 9) -> dict[str, Any]:
    """Extract complex multi-character academic candidate terms for glossaries."""
    tokens = re.findall(r"[A-Za-z]+", text.lower())
    if not tokens:
        raise ValueError("text must contain alphabetic words.")
    complex_words = [w for w in tokens if len(w) >= min_chars and w not in _STOPWORDS]
    uniq = sorted(set(complex_words))
    return {"candidate_terms": uniq, "term_density_pct": round((len(complex_words) / len(tokens)) * 100.0, 2)}


@capability_tool({
    "tool_id": "research.citations_literature.bibtex_author_initials_norm",
    "name": "BibTeX Multi-Author String to 'Surname, Initials.' Normalizer",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "citations_literature",
    "description": "Split BibTeX 'and'-delimited author strings handling both 'First Last' and 'Last, First' formats into canonical initials.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["BibTeX Name Formatting Rules"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["author_field"],
        "properties": {"author_field": {"type": "string", "minLength": 3}},
    },
    "output_schema": {
        "type": "object",
        "required": ["normalized_authors", "author_count"],
        "properties": {"normalized_authors": {"type": "array"}, "author_count": {"type": "integer"}},
    },
})
def bibtex_author_initials_norm(author_field: str) -> dict[str, Any]:
    """Normalize BibTeX author list into 'Surname, F. M.' strings."""
    if not author_field.strip():
        raise ValueError("author_field must not be blank.")
    parts = [p.strip() for p in re.split(r"\s+and\s+", author_field.strip(), flags=re.IGNORECASE) if p.strip()]
    norm: list[str] = []
    for p in parts:
        if "," in p:
            last, rest = (x.strip() for x in p.split(",", 1))
            given_tokens = rest.split()
        else:
            toks = p.split()
            last = toks[-1]
            given_tokens = toks[:-1]
        inits = " ".join(f"{t[0].upper()}." for t in given_tokens if t)
        norm.append(f"{last}, {inits}".strip(", "))
    return {"normalized_authors": norm, "author_count": len(norm)}


@capability_tool({
    "tool_id": "research.knowledge_synthesis.publication_bias_egger_slope",
    "name": "Meta-Analysis Egger Funnel-Plot Asymmetry Regression Intercept",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "knowledge_synthesis",
    "description": "Fit Egger weighted linear regression of standardized effect (y/SE) against precision (1/SE) testing small-study bias.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Egger et al. (1997) BMJ Funnel Plot Asymmetry Test"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["studies"],
        "properties": {"studies": {"type": "array", "minItems": 3, "items": {"type": "object", "required": ["effect", "se"]}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["egger_intercept", "slope", "asymmetry_flag"],
        "properties": {"egger_intercept": {"type": "number"}, "slope": {"type": "number"}, "asymmetry_flag": {"type": "boolean"}},
    },
})
def publication_bias_egger_slope(studies: list[dict[str, float]]) -> dict[str, Any]:
    """Compute Egger funnel asymmetry intercept and slope across >= 3 studies."""
    if len(studies) < 3:
        raise ValueError("Egger regression requires >= 3 studies.")
    xs = [1.0 / float(s["se"]) for s in studies]
    ys = [float(s["effect"]) / float(s["se"]) for s in studies]
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx <= 1e-12:
        raise ValueError("Study precisions cannot all be identical.")
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    intercept = my - slope * mx
    return {"egger_intercept": round(intercept, 5), "slope": round(slope, 5), "asymmetry_flag": abs(intercept) > 1.5}
