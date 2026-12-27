"""Phase 3 extended verified capabilities for the Research & Education department."""

from __future__ import annotations

import math
import re
from collections import Counter
from datetime import datetime, timedelta, timezone
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "research.citation.bibtex_parse",
    "name": "BibTeX Citation Parser & Completeness Auditor",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "citations",
    "description": "Parse BibTeX entries into structured citation dictionaries and report missing standard bibliographic fields.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["BibTeX Format Specification"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["bibtex"],
        "properties": {"bibtex": {"type": "string", "minLength": 10}},
    },
    "output_schema": {
        "type": "object",
        "required": ["entry_count", "entries", "incomplete_keys"],
        "properties": {
            "entry_count": {"type": "integer"},
            "entries": {"type": "array"},
            "incomplete_keys": {"type": "array", "items": {"type": "string"}},
        },
    },
})
def bibtex_parse(bibtex: str) -> dict[str, Any]:
    """Extract BibTeX records and check required citation fields."""
    pattern = re.compile(r"@(\w+)\s*\{\s*([^,]+)\s*,(.*?)\n\}", re.DOTALL)
    field_pat = re.compile(r"(\w+)\s*=\s*(?:\{([^{}]*)\}|\"([^\"]*)\"|(\d+))")
    entries: list[dict[str, Any]] = []
    incomplete: list[str] = []
    for entry_type, key, body in pattern.findall(bibtex):
        fields: dict[str, str] = {}
        for fk, v1, v2, v3 in field_pat.findall(body):
            fields[fk.lower()] = (v1 or v2 or v3).strip()
        if not all(req in fields for req in ("title", "author", "year")):
            incomplete.append(key.strip())
        entries.append({"type": entry_type.lower(), "key": key.strip(), "fields": fields})
    if not entries:
        raise ValueError("No valid BibTeX entries found.")
    return {"entry_count": len(entries), "entries": entries, "incomplete_keys": incomplete}


@capability_tool({
    "tool_id": "research.citation.id_extract",
    "name": "DOI, arXiv & PMID Identifier Extractor",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "citations",
    "description": "Extract and normalize canonical DOIs, arXiv IDs, and PubMed IDs from academic text.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Crossref DOI & arXiv Identifier Patterns"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text"],
        "properties": {"text": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["dois", "arxiv_ids", "pmids"],
        "properties": {
            "dois": {"type": "array", "items": {"type": "string"}},
            "arxiv_ids": {"type": "array", "items": {"type": "string"}},
            "pmids": {"type": "array", "items": {"type": "string"}},
        },
    },
})
def id_extract(text: str) -> dict[str, Any]:
    """Identify DOI, arXiv, and PubMed identifiers cleanly."""
    dois = sorted(set(m.rstrip(".,;)") for m in re.findall(r"\b10\.\d{4,9}/[-._;()/:A-Za-z0-9]+", text)))
    arxiv_ids = sorted(set(re.findall(r"\barXiv:\s*(\d{4}\.\d{4,5}(?:v\d+)?)\b", text, re.IGNORECASE)))
    pmids = sorted(set(re.findall(r"\bPMID:\s*(\d{5,9})\b", text, re.IGNORECASE)))
    return {"dois": dois, "arxiv_ids": arxiv_ids, "pmids": pmids}


@capability_tool({
    "tool_id": "research.evidence.claim_overlap",
    "name": "Cross-Source Claim Polarity & Contradiction Scorer",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "fact_checking",
    "description": "Measure lexical concept overlap vs negation polarity divergence between two research claim statements.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Evidence Polarity & NLI Heuristic Analysis"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["claim_a", "claim_b"],
        "properties": {
            "claim_a": {"type": "string", "minLength": 3},
            "claim_b": {"type": "string", "minLength": 3},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["jaccard_overlap", "polarity_conflict", "classification"],
        "properties": {
            "jaccard_overlap": {"type": "number"},
            "polarity_conflict": {"type": "boolean"},
            "classification": {"type": "string"},
        },
    },
})
def claim_overlap(claim_a: str, claim_b: str) -> dict[str, Any]:
    """Compare two evidence statements for topic alignment and negation conflict."""
    neg_words = {"no", "not", "never", "none", "neither", "cannot", "fails", "ineffective", "contradicts"}
    stop = {"the", "a", "an", "is", "are", "was", "were", "in", "of", "to", "for", "and", "or", "that"} | neg_words
    toks_a = set(re.findall(r"[a-z0-9]+", claim_a.lower()))
    toks_b = set(re.findall(r"[a-z0-9]+", claim_b.lower()))
    content_a = toks_a - stop
    content_b = toks_b - stop
    jacc = len(content_a & content_b) / max(1, len(content_a | content_b))
    neg_a = bool(toks_a & neg_words)
    neg_b = bool(toks_b & neg_words)
    conflict = (neg_a != neg_b) and jacc >= 0.25
    cls = "potential_contradiction" if conflict else ("aligned_evidence" if jacc >= 0.35 else "distinct_topics")
    return {"jaccard_overlap": round(jacc, 4), "polarity_conflict": conflict, "classification": cls}


@capability_tool({
    "tool_id": "research.review.prisma_count",
    "name": "PRISMA Systematic Review Flow Counter",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "literature_review",
    "description": "Compute PRISMA screening attrition percentages from database identification through final synthesis inclusion.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["PRISMA 2020 Systematic Review Reporting"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["identified", "duplicates_removed", "fulltext_excluded", "included"],
        "properties": {
            "identified": {"type": "integer", "minimum": 1},
            "duplicates_removed": {"type": "integer", "minimum": 0},
            "title_abstract_excluded": {"type": "integer", "minimum": 0},
            "fulltext_excluded": {"type": "integer", "minimum": 0},
            "included": {"type": "integer", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["screened", "fulltext_assessed", "inclusion_rate_pct", "balanced"],
        "properties": {
            "screened": {"type": "integer"},
            "fulltext_assessed": {"type": "integer"},
            "inclusion_rate_pct": {"type": "number"},
            "balanced": {"type": "boolean"},
        },
    },
})
def prisma_count(
    identified: int,
    duplicates_removed: int,
    fulltext_excluded: int,
    included: int,
    title_abstract_excluded: int = 0,
) -> dict[str, Any]:
    """Audit systematic review screening funnel consistency."""
    screened = identified - duplicates_removed
    fulltext = screened - title_abstract_excluded
    expected_inc = fulltext - fulltext_excluded
    return {
        "screened": screened,
        "fulltext_assessed": fulltext,
        "inclusion_rate_pct": round((included / identified) * 100.0, 2),
        "balanced": expected_inc == included and screened >= 0 and fulltext >= 0,
    }


@capability_tool({
    "tool_id": "research.stats.cohens_kappa",
    "name": "Cohen's Kappa Inter-Rater Agreement Calculator",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "research_eval",
    "description": "Compute observed agreement and Cohen's kappa statistic between two independent annotators.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Cohen (1960) Educational & Psychological Measurement"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["rater_a", "rater_b"],
        "properties": {
            "rater_a": {"type": "array", "minItems": 2},
            "rater_b": {"type": "array", "minItems": 2},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["kappa", "observed_agreement", "expected_agreement", "interpretation"],
        "properties": {
            "kappa": {"type": "number"},
            "observed_agreement": {"type": "number"},
            "expected_agreement": {"type": "number"},
            "interpretation": {"type": "string"},
        },
    },
})
def cohens_kappa(rater_a: list[Any], rater_b: list[Any]) -> dict[str, Any]:
    """Calculate Cohen's kappa inter-rater reliability."""
    if len(rater_a) != len(rater_b) or not rater_a:
        raise ValueError("Rater annotation lists must share the same non-zero length.")
    n = len(rater_a)
    po = sum(1 for a, b in zip(rater_a, rater_b) if a == b) / n
    ca = Counter(rater_a)
    cb = Counter(rater_b)
    labels = set(ca.keys()) | set(cb.keys())
    pe = sum((ca[k] / n) * (cb[k] / n) for k in labels)
    kappa = 1.0 if pe >= 1.0 else (po - pe) / (1.0 - pe)
    interp = "almost_perfect" if kappa >= 0.81 else ("substantial" if kappa >= 0.61 else ("moderate" if kappa >= 0.41 else "fair_or_low"))
    return {
        "kappa": round(kappa, 4),
        "observed_agreement": round(po, 4),
        "expected_agreement": round(pe, 4),
        "interpretation": interp,
    }


@capability_tool({
    "tool_id": "research.learning.leitner_box_advance",
    "name": "Leitner Spaced-Repetition Box Promotion Simulator",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "learning_pedagogy",
    "description": "Compute updated Leitner card box level (1-5) and day interval from a recall outcome sequence.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Leitner 5-Box Flashcard Scheduling Method"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["current_box", "outcomes"],
        "properties": {
            "current_box": {"type": "integer", "minimum": 1, "maximum": 5},
            "outcomes": {"type": "array", "minItems": 1, "items": {"type": "boolean"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["final_box", "next_review_days", "mastery_pct"],
        "properties": {"final_box": {"type": "integer"}, "next_review_days": {"type": "integer"}, "mastery_pct": {"type": "number"}},
    },
})
def leitner_box_advance(current_box: int, outcomes: list[bool]) -> dict[str, Any]:
    """Advance/demote a flashcard through Leitner boxes 1..5 across outcomes."""
    intervals = {1: 1, 2: 2, 3: 5, 4: 10, 5: 21}
    box = current_box
    for ok in outcomes:
        box = min(5, box + 1) if ok else 1
    return {
        "final_box": box,
        "next_review_days": intervals[box],
        "mastery_pct": round((sum(1 for o in outcomes if o) / len(outcomes)) * 100.0, 2),
    }


@capability_tool({
    "tool_id": "research.education.bloom_classify",
    "name": "Bloom's Taxonomy Learning Objective Classifier",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "learning_pedagogy",
    "description": "Classify educational prompts or rubric objectives across the 6 cognitive levels of Bloom's Taxonomy.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Revised Bloom's Taxonomy Action Verb Mapping"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["objective_text"],
        "properties": {"objective_text": {"type": "string", "minLength": 3}},
    },
    "output_schema": {
        "type": "object",
        "required": ["cognitive_level", "level_rank", "matched_verbs"],
        "properties": {
            "cognitive_level": {"type": "string"},
            "level_rank": {"type": "integer"},
            "matched_verbs": {"type": "array", "items": {"type": "string"}},
        },
    },
})
def bloom_classify(objective_text: str) -> dict[str, Any]:
    """Identify Bloom cognitive tier from action verbs."""
    levels = [
        (6, "create", {"design", "construct", "build", "formulate", "invent", "compose", "develop"}),
        (5, "evaluate", {"evaluate", "critique", "justify", "judge", "verify", "assess", "defend"}),
        (4, "analyze", {"analyze", "compare", "contrast", "differentiate", "deconstruct", "inspect"}),
        (3, "apply", {"apply", "solve", "implement", "execute", "demonstrate", "compute", "use"}),
        (2, "understand", {"explain", "summarize", "interpret", "classify", "describe", "paraphrase"}),
        (1, "remember", {"define", "list", "recall", "identify", "state", "name", "memorize"}),
    ]
    words = set(re.findall(r"[a-z]+", objective_text.lower()))
    for rank, name, verbs in levels:
        hits = sorted(words & verbs)
        if hits:
            return {"cognitive_level": name, "level_rank": rank, "matched_verbs": hits}
    return {"cognitive_level": "understand", "level_rank": 2, "matched_verbs": []}


@capability_tool({
    "tool_id": "research.stats.bonferroni_adjust",
    "name": "Bonferroni & Holm Multiple-Testing P-Value Adjuster",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "research_eval",
    "description": "Control family-wise error rate across multiple hypothesis tests using Bonferroni and Holm-Bonferroni corrections.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Holm (1979) Sequentially Rejective Multiple Test Procedure"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["p_values"],
        "properties": {
            "p_values": {"type": "array", "minItems": 1, "items": {"type": "number", "minimum": 0.0, "maximum": 1.0}},
            "alpha": {"type": "number", "minimum": 0.001, "maximum": 0.5},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["bonferroni_adjusted", "holm_adjusted", "holm_rejected"],
        "properties": {
            "bonferroni_adjusted": {"type": "array", "items": {"type": "number"}},
            "holm_adjusted": {"type": "array", "items": {"type": "number"}},
            "holm_rejected": {"type": "array", "items": {"type": "boolean"}},
        },
    },
})
def bonferroni_adjust(p_values: list[float], alpha: float = 0.05) -> dict[str, Any]:
    """Compute Bonferroni and step-down Holm-Bonferroni corrected p-values."""
    m = len(p_values)
    bonf = [round(min(1.0, p * m), 6) for p in p_values]
    order = sorted(range(m), key=lambda i: p_values[i])
    holm = [0.0] * m
    running_max = 0.0
    for rank, orig_idx in enumerate(order):
        adj = min(1.0, p_values[orig_idx] * (m - rank))
        running_max = max(running_max, adj)
        holm[orig_idx] = round(running_max, 6)
    return {
        "bonferroni_adjusted": bonf,
        "holm_adjusted": holm,
        "holm_rejected": [h <= alpha for h in holm],
    }


@capability_tool({
    "tool_id": "research.review.synthesis_matrix",
    "name": "Literature Comparison Matrix Builder",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "literature_review",
    "description": "Pivot structured paper summaries across study attributes and compute method prevalence statistics.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Systematic Literature Synthesis Matrix"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["papers"],
        "properties": {
            "papers": {
                "type": "array",
                "minItems": 1,
                "items": {"type": "object", "required": ["id", "method", "year"]},
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["paper_count", "method_counts", "year_span"],
        "properties": {"paper_count": {"type": "integer"}, "method_counts": {"type": "object"}, "year_span": {"type": "array"}},
    },
})
def synthesis_matrix(papers: list[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate research literature attributes into summary distributions."""
    methods = Counter(str(p["method"]) for p in papers)
    years = [int(p["year"]) for p in papers]
    return {
        "paper_count": len(papers),
        "method_counts": dict(methods),
        "year_span": [min(years), max(years)],
    }


@capability_tool({
    "tool_id": "research.knowledge.concept_cooccurrence_graph",
    "name": "Abstract Sentence Concept Co-Occurrence Graph Builder",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "knowledge_graphs",
    "description": "Construct weighted concept co-occurrence edges across sentences from academic abstracts.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Textual Co-Occurrence Knowledge Graph Extraction"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text", "concepts"],
        "properties": {
            "text": {"type": "string", "minLength": 5},
            "concepts": {"type": "array", "minItems": 2, "items": {"type": "string"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["edges", "top_concept"],
        "properties": {"edges": {"type": "array"}, "top_concept": {"type": "string"}},
    },
})
def concept_cooccurrence_graph(text: str, concepts: list[str]) -> dict[str, Any]:
    """Count pairwise sentence co-occurrence of target domain concepts."""
    sents = [s.lower() for s in re.split(r"[.!?]+", text) if s.strip()]
    pair_counts: Counter[tuple[str, str]] = Counter()
    deg: Counter[str] = Counter()
    ordered = [c.strip() for c in concepts if c.strip()]
    for s in sents:
        present = sorted({c for c in ordered if c.lower() in s})
        for c in present:
            deg[c] += 1
        for i in range(len(present)):
            for j in range(i + 1, len(present)):
                pair_counts[(present[i], present[j])] += 1
    edges = [{"source": a, "target": b, "weight": w} for (a, b), w in pair_counts.most_common()]
    top = deg.most_common(1)[0][0] if deg else ordered[0]
    return {"edges": edges, "top_concept": top}
