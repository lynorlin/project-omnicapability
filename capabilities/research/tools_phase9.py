"""Phase 9 expanded verified capabilities for Research & Education."""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "research.citations_literature.doi_prefix_url_normalize",
    "name": "DOI URI Prefix Normalizer & Registrant Syntax Verifier",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "citations_literature",
    "description": "Validate DOI handle prefixes (10.<registrant>/suffix) and canonicalize bare/dx.doi.org URLs to https://doi.org/.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["ISO 26324 Digital Object Identifier Resolution URI"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["doi_input"],
        "properties": {"doi_input": {"type": "string", "minLength": 7}},
    },
    "output_schema": {
        "type": "object",
        "required": ["canonical_doi", "doi_url", "valid"],
        "properties": {"canonical_doi": {"type": "string"}, "doi_url": {"type": "string"}, "valid": {"type": "boolean"}},
    },
})
def doi_prefix_url_normalize(doi_input: str) -> dict[str, Any]:
    """Normalize and validate ISO 26324 DOI handles cleanly."""
    s = re.sub(r"^(https?://(?:dx\.)?doi\.org/|doi:\s*)", "", doi_input.strip(), flags=re.IGNORECASE)
    ok = bool(re.match(r"^10\.\d{4,9}/[-._;()/:A-Za-z0-9]+$", s))
    return {"canonical_doi": s, "doi_url": f"https://doi.org/{s}" if ok else "", "valid": ok}


@capability_tool({
    "tool_id": "research.learning_pedagogy.sm2_interval_step_batch",
    "name": "SuperMemo SM-2 Batch Spaced-Repetition Scheduler",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "learning_pedagogy",
    "description": "Compute next review intervals (days) and updated ease factors across multiple flashcard quality scores (0-5).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Wozniak (1990) SuperMemo SM-2 Spaced Repetition Algorithm"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["cards"],
        "properties": {"cards": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["id", "reps", "interval_days", "ef", "quality"]}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["updated_cards", "lapsed_ids"],
        "properties": {"updated_cards": {"type": "array"}, "lapsed_ids": {"type": "array"}},
    },
})
def sm2_interval_step_batch(cards: list[dict[str, Any]]) -> dict[str, Any]:
    """Apply SM-2 flashcard spacing updates over review batches cleanly."""
    updated = []
    lapsed: list[str] = []
    for c in cards:
        q = int(c["quality"])
        if q < 0 or q > 5:
            raise ValueError(f"SM-2 quality must be in [0, 5], got {q}")
        ef = max(1.3, float(c["ef"]) + (0.1 - (5 - q) * (0.08 + (5 - q) * 0.02)))
        if q < 3:
            reps = 0
            interval = 1
            lapsed.append(str(c["id"]))
        else:
            reps = int(c["reps"]) + 1
            if reps == 1:
                interval = 1
            elif reps == 2:
                interval = 6
            else:
                interval = round(float(c["interval_days"]) * ef)
        updated.append({"id": str(c["id"]), "next_reps": reps, "next_interval_days": int(interval), "next_ef": round(ef, 3)})
    return {"updated_cards": updated, "lapsed_ids": lapsed}


@capability_tool({
    "tool_id": "research.knowledge_synthesis.bm25_passage_rank",
    "name": "Okapi BM25 Local Corpus Passage Relevance Ranker",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "knowledge_synthesis",
    "description": "Score and rank research passages against query keywords using exact Okapi BM25 (k1=1.5, b=0.75).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Robertson & Zaragoza Okapi BM25 Retrieval Formula"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["query", "passages"],
        "properties": {"query": {"type": "string", "minLength": 2}, "passages": {"type": "array", "minItems": 2, "items": {"type": "string", "minLength": 3}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["top_index", "ranked"],
        "properties": {"top_index": {"type": "integer"}, "ranked": {"type": "array"}},
    },
})
def bm25_passage_rank(query: str, passages: list[str]) -> dict[str, Any]:
    """Rank text passages deterministically via Okapi BM25."""
    q_terms = re.findall(r"[a-z0-9]+", query.lower())
    if not q_terms:
        raise ValueError("Query must contain alphanumeric tokens.")
    docs = [re.findall(r"[a-z0-9]+", p.lower()) for p in passages]
    n = len(docs)
    avg_dl = sum(len(d) for d in docs) / n
    df = Counter()
    for d in docs:
        df.update(set(d))
    k1, b = 1.5, 0.75
    scored = []
    for idx, d in enumerate(docs):
        tf = Counter(d)
        dl = len(d)
        score = 0.0
        for qt in q_terms:
            n_q = df.get(qt, 0)
            if n_q == 0:
                continue
            idf = math.log((n - n_q + 0.5) / (n_q + 0.5) + 1.0)
            f = tf.get(qt, 0)
            score += idf * ((f * (k1 + 1.0)) / max(1e-9, f + k1 * (1.0 - b + b * (dl / max(1e-9, avg_dl)))))
        scored.append({"index": idx, "score": round(score, 5)})
    scored.sort(key=lambda r: (-r["score"], r["index"]))
    return {"top_index": scored[0]["index"], "ranked": scored}


@capability_tool({
    "tool_id": "research.citations_literature.bibtex_required_fields_lint",
    "name": "BibTeX @article/@inproceedings/@book Required-Field Auditor",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "citations_literature",
    "description": "Audit parsed BibTeX entry metadata verifying standard required fields (title/author/year + journal|booktitle|publisher).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["BibTeX Standard Entry Type Required Field Rules"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["entry_type", "fields"],
        "properties": {"entry_type": {"type": "string", "enum": ["article", "inproceedings", "book"]}, "fields": {"type": "object"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["missing_fields", "complete"],
        "properties": {"missing_fields": {"type": "array"}, "complete": {"type": "boolean"}},
    },
})
def bibtex_required_fields_lint(entry_type: str, fields: dict[str, Any]) -> dict[str, Any]:
    """Validate BibTeX bibliography record completeness by entry type."""
    reqs = {
        "article": ["author", "title", "journal", "year"],
        "inproceedings": ["author", "title", "booktitle", "year"],
        "book": ["author", "title", "publisher", "year"],
    }[entry_type]
    low = {k.lower(): v for k, v in fields.items() if str(v).strip()}
    missing = [r for r in reqs if r not in low]
    return {"missing_fields": missing, "complete": len(missing) == 0}


@capability_tool({
    "tool_id": "research.learning_pedagogy.cronbach_alpha_reliability",
    "name": "Psychometric Survey Cronbach's Alpha Internal Consistency",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "learning_pedagogy",
    "description": "Compute Cronbach's alpha reliability across respondents x assessment items matrix cleanly via NumPy.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Cronbach (1951) Coefficient Alpha Internal Consistency"],
    "dependencies": ["numpy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["item_matrix"],
        "properties": {"item_matrix": {"type": "array", "minItems": 3}},
    },
    "output_schema": {
        "type": "object",
        "required": ["cronbach_alpha", "item_count"],
        "properties": {"cronbach_alpha": {"type": "number"}, "item_count": {"type": "integer"}},
    },
})
def cronbach_alpha_reliability(item_matrix: list[list[float]]) -> dict[str, Any]:
    """Compute Cronbach's alpha across item response matrix via NumPy."""
    import numpy as np

    mat = np.asarray(item_matrix, dtype=np.float64)
    if mat.ndim != 2 or mat.shape[1] < 2:
        raise ValueError("Expected 2D matrix with >= 2 assessment items.")
    k = mat.shape[1]
    item_vars = mat.var(axis=0, ddof=1)
    total_var = float(mat.sum(axis=1).var(ddof=1))
    if total_var <= 1e-12:
        raise ValueError("Total test score variance is zero.")
    alpha = (k / (k - 1.0)) * (1.0 - float(item_vars.sum()) / total_var)
    return {"cronbach_alpha": round(alpha, 4), "item_count": int(k)}
