"""Research and Education Phase 2 capabilities (citations, numeric contradictions, curriculum, Cohen's d, glossary)."""

from __future__ import annotations

import math
import re
import statistics
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "research.citations.apa_mla_format",
    "name": "APA 7th / MLA 9th Academic Citation Formatter",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "citations_literature",
    "description": "Format structured bibliographic metadata (authors, year, title, venue, doi) into APA 7th or MLA 9th citations.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["APA 7th Edition", "MLA 9th Edition"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["authors", "year", "title", "venue", "style"],
        "properties": {
            "authors": {"type": "array", "items": {"type": "string"}, "minItems": 1},
            "year": {"type": "integer"},
            "title": {"type": "string"},
            "venue": {"type": "string"},
            "doi": {"type": "string"},
            "style": {"type": "string", "enum": ["apa", "mla"]},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["citation"],
        "properties": {"citation": {"type": "string"}},
    },
})
def apa_mla_format(
    authors: list[str], year: int, title: str, venue: str, style: str, doi: str = ""
) -> dict[str, Any]:
    auth_str = ", ".join(authors)
    if style == "apa":
        cit = f"{auth_str} ({year}). {title}. {venue}."
        if doi:
            cit += f" https://doi.org/{doi}"
    else:
        cit = f'{auth_str}. "{title}." {venue}, {year}.'
        if doi:
            cit += f" doi:{doi}."
    return {"citation": cit}


@capability_tool({
    "tool_id": "research.literature.contradiction_numeric",
    "name": "Numeric Fact Contradiction Detector",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "citations_literature",
    "description": "Detect conflicting numeric claims for the same subject/metric across sourced findings beyond a relative tolerance.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Evidence conflict detection"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["claims"],
        "properties": {
            "claims": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "required": ["source_id", "metric", "value"],
                    "properties": {"source_id": {"type": "string"}, "metric": {"type": "string"}, "value": {"type": "number"}},
                },
            },
            "tolerance_pct": {"type": "number", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["contradictions", "has_contradictions"],
        "properties": {"contradictions": {"type": "array"}, "has_contradictions": {"type": "boolean"}},
    },
})
def contradiction_numeric(claims: list[dict[str, Any]], tolerance_pct: float = 5.0) -> dict[str, Any]:
    by_metric: dict[str, list[dict[str, Any]]] = {}
    for c in claims:
        by_metric.setdefault(c["metric"].lower(), []).append(c)
    contradictions = []
    for metric, items in by_metric.items():
        if len(items) < 2:
            continue
        vals = [float(i["value"]) for i in items]
        lo, hi = min(vals), max(vals)
        denom = abs(lo) if abs(lo) > 1e-9 else 1.0
        diff_pct = ((hi - lo) / denom) * 100.0
        if diff_pct > tolerance_pct:
            contradictions.append({"metric": metric, "min": lo, "max": hi, "spread_pct": round(diff_pct, 2), "sources": items})
    return {"contradictions": contradictions, "has_contradictions": len(contradictions) > 0}


@capability_tool({
    "tool_id": "research.learning.curriculum_topo_order",
    "name": "Curriculum Prerequisite Topological Sequencer",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "learning_pedagogy",
    "description": "Sequence learning modules into valid study levels respecting prerequisite dependencies and flagging cycles.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Topological curriculum mapping"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["prerequisites"],
        "properties": {
            "prerequisites": {"type": "object", "minProperties": 1, "additionalProperties": {"type": "array", "items": {"type": "string"}}}
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["valid", "study_stages"],
        "properties": {"valid": {"type": "boolean"}, "study_stages": {"type": "array"}},
    },
})
def curriculum_topo_order(prerequisites: dict[str, list[str]]) -> dict[str, Any]:
    in_deg = {k: 0 for k in prerequisites}
    rev: dict[str, list[str]] = {k: [] for k in prerequisites}
    for topic, reqs in prerequisites.items():
        for r in reqs:
            if r not in prerequisites:
                raise ValueError(f"Unknown prerequisite '{r}' for '{topic}'.")
            in_deg[topic] += 1
            rev[r].append(topic)
    stages = []
    ready = sorted(k for k, d in in_deg.items() if d == 0)
    seen = 0
    while ready:
        stages.append(ready)
        nxt = []
        for u in ready:
            seen += 1
            for v in rev[u]:
                in_deg[v] -= 1
                if in_deg[v] == 0:
                    nxt.append(v)
        ready = sorted(nxt)
    return {"valid": seen == len(prerequisites), "study_stages": stages}


@capability_tool({
    "tool_id": "research.stats.cohens_d_effect",
    "name": "Cohen's d Effect Size Calculator",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "learning_pedagogy",
    "description": "Compute Cohen's d standardized mean difference, pooled standard deviation, and magnitude tier for two experimental groups.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Cohen 1988 Statistical Power Analysis"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["group_a", "group_b"],
        "properties": {
            "group_a": {"type": "array", "items": {"type": "number"}, "minItems": 2},
            "group_b": {"type": "array", "items": {"type": "number"}, "minItems": 2},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["cohens_d", "pooled_sd", "magnitude"],
        "properties": {"cohens_d": {"type": "number"}, "pooled_sd": {"type": "number"}, "magnitude": {"type": "string"}},
    },
})
def cohens_d_effect(group_a: list[float], group_b: list[float]) -> dict[str, Any]:
    na, nb = len(group_a), len(group_b)
    va, vb = statistics.variance(group_a), statistics.variance(group_b)
    pooled_sd = math.sqrt(((na - 1) * va + (nb - 1) * vb) / (na + nb - 2))
    d = (statistics.mean(group_b) - statistics.mean(group_a)) / pooled_sd if pooled_sd > 0 else 0.0
    ad = abs(d)
    mag = "large" if ad >= 0.8 else ("medium" if ad >= 0.5 else ("small" if ad >= 0.2 else "negligible"))
    return {"cohens_d": round(d, 5), "pooled_sd": round(pooled_sd, 5), "magnitude": mag}


@capability_tool({
    "tool_id": "research.knowledge.glossary_extract",
    "name": "Acronym & Definition Glossary Extractor",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "knowledge_synthesis",
    "description": "Extract parenthetical acronyms 'Full Phrase (ACR)' from technical documents into a sorted glossary.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Schwartz & Hearst Acronym Extraction"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text"],
        "properties": {"text": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["glossary", "count"],
        "properties": {"glossary": {"type": "object"}, "count": {"type": "integer"}},
    },
})
def glossary_extract(text: str) -> dict[str, Any]:
    glossary: dict[str, str] = {}
    for m in re.finditer(r"([A-Za-z][A-Za-z0-9\s-]{3,60})\s*\(([A-Z][A-Z0-9-]{1,12})\)", text):
        phrase = " ".join(m.group(1).split()).strip()
        acr = m.group(2).strip()
        words = phrase.split()
        if len(words) >= len(acr):
            glossary[acr] = " ".join(words[-len(acr) :])
        else:
            glossary[acr] = phrase
    return {"glossary": dict(sorted(glossary.items())), "count": len(glossary)}
