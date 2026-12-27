"""Phase 10 expanded verified capabilities for Research & Education."""

from __future__ import annotations

import math
import re
from collections import defaultdict, deque
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "research.citations_literature.isbn_ten_thirteen_validate",
    "name": "ISBN-10 & ISBN-13 Checksum Validator & Converter",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "citations_literature",
    "description": "Validate ISBN-10 (mod 11) and ISBN-13 (mod 10) bibliographic identifiers and convert valid ISBN-10 to ISBN-13.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["ISO 2108 International Standard Book Number"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["isbn"],
        "properties": {"isbn": {"type": "string", "minLength": 10}},
    },
    "output_schema": {
        "type": "object",
        "required": ["valid", "format", "isbn13"],
        "properties": {"valid": {"type": "boolean"}, "format": {"type": "string"}, "isbn13": {"type": "string"}},
    },
})
def isbn_ten_thirteen_validate(isbn: str) -> dict[str, Any]:
    """Validate ISBN-10 or ISBN-13 check digit and compute canonical ISBN-13."""
    clean = re.sub(r"[-\s]", "", isbn.upper())
    if len(clean) == 10 and re.fullmatch(r"\d{9}[\dX]", clean):
        total = sum((10 - i) * (10 if ch == "X" else int(ch)) for i, ch in enumerate(clean))
        valid = total % 11 == 0
        if not valid:
            return {"valid": False, "format": "ISBN-10", "isbn13": ""}
        core12 = "978" + clean[:9]
        chk = (10 - (sum((1 if i % 2 == 0 else 3) * int(d) for i, d in enumerate(core12)) % 10)) % 10
        return {"valid": True, "format": "ISBN-10", "isbn13": core12 + str(chk)}
    if len(clean) == 13 and clean.isdigit():
        chk = sum((1 if i % 2 == 0 else 3) * int(d) for i, d in enumerate(clean)) % 10
        valid = chk == 0
        return {"valid": valid, "format": "ISBN-13", "isbn13": clean if valid else ""}
    raise ValueError("Input must contain 10 or 13 ISBN digits.")


@capability_tool({
    "tool_id": "research.learning_pedagogy.bloom_verb_taxonomy_tag",
    "name": "Bloom's Revised Cognitive Taxonomy Objective Classifier",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "learning_pedagogy",
    "description": "Classify learning objective statements across Bloom's six cognitive tiers (Remember -> Create) via action-verb matching.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Anderson & Krathwohl Revised Bloom Taxonomy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["objective"],
        "properties": {"objective": {"type": "string", "minLength": 4}},
    },
    "output_schema": {
        "type": "object",
        "required": ["highest_tier", "matched_tiers"],
        "properties": {"highest_tier": {"type": "string"}, "matched_tiers": {"type": "array"}},
    },
})
def bloom_verb_taxonomy_tag(objective: str) -> dict[str, Any]:
    """Tag educational objectives by cognitive taxonomy complexity tier."""
    words = set(re.findall(r"[a-z]+", objective.lower()))
    if not words:
        raise ValueError("objective must contain words.")
    tiers = [
        ("Create", {"design", "construct", "formulate", "invent", "synthesize", "compose", "build"}),
        ("Evaluate", {"critique", "justify", "assess", "defend", "appraise", "validate", "judge"}),
        ("Analyze", {"compare", "contrast", "differentiate", "deconstruct", "examine", "categorize"}),
        ("Apply", {"implement", "solve", "execute", "use", "demonstrate", "compute", "operate"}),
        ("Understand", {"explain", "summarize", "classify", "interpret", "paraphrase", "describe"}),
        ("Remember", {"define", "list", "recall", "identify", "state", "name", "memorize"}),
    ]
    matched = [name for name, verbs in tiers if words & verbs]
    return {"highest_tier": matched[0] if matched else "Unclassified", "matched_tiers": matched}


@capability_tool({
    "tool_id": "research.knowledge_synthesis.cohens_d_two_sample",
    "name": "Two-Sample Pooled Cohen's d & Hedges' g Effect Size Calculator",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "knowledge_synthesis",
    "description": "Compute pooled standard deviation, Cohen's d, Hedges' g small-sample bias correction, and qualitative magnitude.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Cohen (1988) Statistical Power Analysis"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["group_a", "group_b"],
        "properties": {"group_a": {"type": "array", "minItems": 2}, "group_b": {"type": "array", "minItems": 2}},
    },
    "output_schema": {
        "type": "object",
        "required": ["cohens_d", "hedges_g", "magnitude"],
        "properties": {"cohens_d": {"type": "number"}, "hedges_g": {"type": "number"}, "magnitude": {"type": "string"}},
    },
})
def cohens_d_two_sample(group_a: list[float], group_b: list[float]) -> dict[str, Any]:
    """Compute standardized mean difference effect sizes across two samples."""
    a, b = [float(x) for x in group_a], [float(x) for x in group_b]
    if len(a) < 2 or len(b) < 2:
        raise ValueError("Both samples need >= 2 observations.")
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    va = sum((x - ma) ** 2 for x in a) / (len(a) - 1)
    vb = sum((x - mb) ** 2 for x in b) / (len(b) - 1)
    pooled = math.sqrt(((len(a) - 1) * va + (len(b) - 1) * vb) / (len(a) + len(b) - 2))
    if pooled == 0.0:
        raise ValueError("Pooled standard deviation is zero.")
    d = (mb - ma) / pooled
    j = 1.0 - (3.0 / (4.0 * (len(a) + len(b)) - 9.0))
    g = d * j
    ad = abs(d)
    mag = "large" if ad >= 0.8 else ("medium" if ad >= 0.5 else ("small" if ad >= 0.2 else "negligible"))
    return {"cohens_d": round(d, 5), "hedges_g": round(g, 5), "magnitude": mag}


@capability_tool({
    "tool_id": "research.citations_literature.apa_in_text_cite_format",
    "name": "APA 7th Edition Author-Year In-Text Citation Formatter",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "citations_literature",
    "description": "Format 1, 2, or 3+ authors into compliant APA 7th parenthetical and narrative citations.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["APA Publication Manual 7th Edition"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["authors", "year"],
        "properties": {"authors": {"type": "array", "minItems": 1}, "year": {"type": "integer", "minimum": 1400}, "page": {"type": "string"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["parenthetical", "narrative"],
        "properties": {"parenthetical": {"type": "string"}, "narrative": {"type": "string"}},
    },
})
def apa_in_text_cite_format(authors: list[str], year: int, page: str = "") -> dict[str, Any]:
    """Generate APA 7th parenthetical and narrative citations."""
    clean = [str(a).strip() for a in authors if str(a).strip()]
    if not clean:
        raise ValueError("authors must contain at least one non-empty surname.")
    pg = f", p. {page.strip()}" if page.strip() else ""
    if len(clean) == 1:
        p_auth = n_auth = clean[0]
    elif len(clean) == 2:
        p_auth = f"{clean[0]} & {clean[1]}"
        n_auth = f"{clean[0]} and {clean[1]}"
    else:
        p_auth = n_auth = f"{clean[0]} et al."
    return {"parenthetical": f"({p_auth}, {year}{pg})", "narrative": f"{n_auth} ({year}{pg})"}


@capability_tool({
    "tool_id": "research.learning_pedagogy.concept_prereq_readiness",
    "name": "Curriculum Concept Prerequisite Graph & Readiness Selector",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "learning_pedagogy",
    "description": "Identify next learnable concepts whose prerequisites are all mastered from a prerequisite map.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Knowledge Space Theory & Curriculum Sequencing"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["prereqs", "mastered"],
        "properties": {"prereqs": {"type": "object"}, "mastered": {"type": "array"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["ready_next", "locked"],
        "properties": {"ready_next": {"type": "array"}, "locked": {"type": "array"}},
    },
})
def concept_prereq_readiness(prereqs: dict[str, list[str]], mastered: list[str]) -> dict[str, Any]:
    """Determine ready vs locked curriculum concepts given mastered nodes."""
    if not prereqs:
        raise ValueError("prereqs must not be empty.")
    done = set(str(m) for m in mastered)
    ready, locked = [], []
    for concept, reqs in sorted(prereqs.items()):
        if concept in done:
            continue
        if all(r in done for r in reqs):
            ready.append(concept)
        else:
            locked.append(concept)
    return {"ready_next": ready, "locked": locked}
