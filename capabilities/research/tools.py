"""Research and Education department capabilities."""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "research.citations.bibtex_parse",
    "name": "BibTeX Entry Parser",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "citations_literature",
    "description": "Parse BibTeX bibliography entries into structured metadata records (type, key, author, title, year).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["BibTeX format specification"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["bibtex"],
        "properties": {"bibtex": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["entries", "count"],
        "properties": {"entries": {"type": "array"}, "count": {"type": "integer"}},
    },
})
def bibtex_parse(bibtex: str) -> dict[str, Any]:
    entries = []
    for m in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,(.*?)\n\s*\}", bibtex, re.DOTALL):
        etype, key, body = m.group(1).lower(), m.group(2), m.group(3)
        fields: dict[str, str] = {"entry_type": etype, "cite_key": key}
        for fm in re.finditer(r"(\w+)\s*=\s*[\{\"]([^\}\"]+)[\}\"]", body):
            fields[fm.group(1).lower()] = " ".join(fm.group(2).split())
        entries.append(fields)
    return {"entries": entries, "count": len(entries)}


@capability_tool({
    "tool_id": "research.citations.doi_validate",
    "name": "DOI Syntax Validator & Parser",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "citations_literature",
    "description": "Validate Digital Object Identifier (DOI) syntax and extract registrant prefix and suffix.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["ISO 26324 DOI Syntax"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["doi"],
        "properties": {"doi": {"type": "string"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["valid", "normalized_doi", "prefix", "suffix"],
        "properties": {
            "valid": {"type": "boolean"},
            "normalized_doi": {"type": "string"},
            "prefix": {"type": "string"},
            "suffix": {"type": "string"},
        },
    },
})
def doi_validate(doi: str) -> dict[str, Any]:
    cleaned = re.sub(r"^https?://(dx\.)?doi\.org/", "", doi.strip(), flags=re.IGNORECASE)
    m = re.match(r"^(10\.\d{4,9})/([-._;()/:A-Za-z0-9]+)$", cleaned)
    if not m:
        return {"valid": False, "normalized_doi": cleaned, "prefix": "", "suffix": ""}
    return {"valid": True, "normalized_doi": cleaned, "prefix": m.group(1), "suffix": m.group(2)}


@capability_tool({
    "tool_id": "research.citations.claim_verify_map",
    "name": "Claim-to-Evidence Provenance Matcher",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "citations_literature",
    "description": "Score candidate evidence passages against a factual claim using token overlap and identify top supporting citations.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Evidence grounding verification"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["claim", "sources"],
        "properties": {
            "claim": {"type": "string", "minLength": 5},
            "sources": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "required": ["source_id", "text"],
                    "properties": {"source_id": {"type": "string"}, "text": {"type": "string"}},
                },
            },
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["matches", "best_source_id"],
        "properties": {"matches": {"type": "array"}, "best_source_id": {"type": ["string", "null"]}},
    },
})
def claim_verify_map(claim: str, sources: list[dict[str, str]]) -> dict[str, Any]:
    stop = {"the", "and", "for", "that", "with", "from", "are", "was"}
    c_toks = {t for t in re.findall(r"[a-z0-9]+", claim.lower()) if len(t) > 2 and t not in stop}
    ranked = []
    for s in sources:
        s_toks = {t for t in re.findall(r"[a-z0-9]+", s["text"].lower()) if len(t) > 2 and t not in stop}
        score = len(c_toks & s_toks) / len(c_toks) if c_toks else 0.0
        ranked.append({"source_id": s["source_id"], "overlap_score": round(score, 4)})
    ranked.sort(key=lambda x: -x["overlap_score"])
    best = ranked[0]["source_id"] if ranked and ranked[0]["overlap_score"] > 0 else None
    return {"matches": ranked, "best_source_id": best}


@capability_tool({
    "tool_id": "research.learning.sm2_schedule",
    "name": "SuperMemo SM-2 Spaced Repetition Scheduler",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "learning_pedagogy",
    "description": "Compute next review interval, repetition count, and updated easiness factor using the SM-2 algorithm.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Wozniak 1990 SuperMemo SM-2"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["quality", "repetitions", "interval_days", "easiness_factor"],
        "properties": {
            "quality": {"type": "integer", "minimum": 0, "maximum": 5},
            "repetitions": {"type": "integer", "minimum": 0},
            "interval_days": {"type": "integer", "minimum": 0},
            "easiness_factor": {"type": "number", "minimum": 1.3},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["next_interval_days", "next_repetitions", "next_easiness_factor"],
        "properties": {
            "next_interval_days": {"type": "integer"},
            "next_repetitions": {"type": "integer"},
            "next_easiness_factor": {"type": "number"},
        },
    },
})
def sm2_schedule(quality: int, repetitions: int, interval_days: int, easiness_factor: float) -> dict[str, Any]:
    if quality < 3:
        next_reps = 0
        next_interval = 1
    else:
        if repetitions == 0:
            next_interval = 1
        elif repetitions == 1:
            next_interval = 6
        else:
            next_interval = round(interval_days * easiness_factor)
        next_reps = repetitions + 1
    ef = easiness_factor + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    ef = max(1.3, round(ef, 4))
    return {"next_interval_days": int(next_interval), "next_repetitions": next_reps, "next_easiness_factor": ef}


@capability_tool({
    "tool_id": "research.learning.quiz_from_facts",
    "name": "Deterministic Concept Flashcard & Quiz Builder",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "learning_pedagogy",
    "description": "Generate multiple-choice review questions with plausible distractors from concept-definition pairs.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Active recall assessment design"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["items"],
        "properties": {
            "items": {
                "type": "array",
                "minItems": 2,
                "items": {
                    "type": "object",
                    "required": ["term", "definition"],
                    "properties": {"term": {"type": "string"}, "definition": {"type": "string"}},
                },
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["questions"],
        "properties": {"questions": {"type": "array"}},
    },
})
def quiz_from_facts(items: list[dict[str, str]]) -> dict[str, Any]:
    terms = [it["term"] for it in items]
    questions = []
    for idx, it in enumerate(items):
        distractors = [t for j, t in enumerate(terms) if j != idx][:3]
        options = sorted([it["term"]] + distractors)
        questions.append({
            "prompt": f"Which concept matches: {it['definition']}",
            "options": options,
            "answer": it["term"],
        })
    return {"questions": questions}


@capability_tool({
    "tool_id": "research.knowledge.entity_cooccurrence",
    "name": "Sentence-Level Concept Co-occurrence Graph",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "knowledge_synthesis",
    "description": "Build an undirected weighted co-occurrence graph across sentences for a target list of concepts.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Co-occurrence knowledge graph extraction"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text", "concepts"],
        "properties": {
            "text": {"type": "string"},
            "concepts": {"type": "array", "items": {"type": "string"}, "minItems": 2},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["edges"],
        "properties": {"edges": {"type": "array"}},
    },
})
def entity_cooccurrence(text: str, concepts: list[str]) -> dict[str, Any]:
    sentences = re.split(r"[.!?]+", text)
    counts: Counter[tuple[str, str]] = Counter()
    for sent in sentences:
        low = sent.lower()
        present = sorted({c for c in concepts if c.lower() in low})
        for i in range(len(present)):
            for j in range(i + 1, len(present)):
                counts[(present[i], present[j])] += 1
    edges = [{"source": a, "target": b, "weight": w} for (a, b), w in counts.most_common()]
    return {"edges": edges}


@capability_tool({
    "tool_id": "research.summary.extractive_tfidf",
    "name": "Extractive TF-IDF Text Summarizer",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "knowledge_synthesis",
    "description": "Select the top-K most informative sentences from a document using TF-IDF sentence scoring.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Extractive TF-IDF summarization"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text"],
        "properties": {
            "text": {"type": "string", "minLength": 10},
            "max_sentences": {"type": "integer", "minimum": 1, "maximum": 20},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["summary", "selected_count"],
        "properties": {"summary": {"type": "string"}, "selected_count": {"type": "integer"}},
    },
})
def extractive_tfidf(text: str, max_sentences: int = 3) -> dict[str, Any]:
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]
    if len(sents) <= max_sentences:
        return {"summary": " ".join(sents), "selected_count": len(sents)}
    sent_tokens = [re.findall(r"[a-z0-9]+", s.lower()) for s in sents]
    df: Counter[str] = Counter()
    for toks in sent_tokens:
        df.update(set(toks))
    n = len(sents)
    scored: list[tuple[int, float]] = []
    for idx, toks in enumerate(sent_tokens):
        if not toks:
            continue
        tf = Counter(toks)
        score = sum((cnt / len(toks)) * math.log((n + 1) / (df[w] + 1)) for w, cnt in tf.items())
        scored.append((idx, score))
    top_indices = sorted(i for i, _ in sorted(scored, key=lambda x: -x[1])[:max_sentences])
    return {"summary": " ".join(sents[i] for i in top_indices), "selected_count": len(top_indices)}
