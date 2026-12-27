"""Phase 8 expanded verified capabilities for Research & Education."""

from __future__ import annotations

import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "research.citations_literature.orcid_checksum_validate",
    "name": "ORCID ISO 7064 Mod 11-2 Researcher Identifier Validator",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "citations_literature",
    "description": "Validate 16-character ORCID academic author IDs using the official ISO/IEC 7064 Mod 11-2 checksum digit algorithm.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["ORCID ISO/IEC 7064 Mod 11-2 Checksum Standard"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["orcid"],
        "properties": {"orcid": {"type": "string", "minLength": 16}},
    },
    "output_schema": {
        "type": "object",
        "required": ["normalized_orcid", "checksum_valid"],
        "properties": {"normalized_orcid": {"type": "string"}, "checksum_valid": {"type": "boolean"}},
    },
})
def orcid_checksum_validate(orcid: str) -> dict[str, Any]:
    """Verify ORCID identifier check digit cleanly."""
    digits = re.sub(r"[^0-9X]", "", orcid.upper())
    if len(digits) != 16 or not digits[:-1].isdigit():
        raise ValueError(f"Expected 16-character ORCID ID, got {orcid!r}")
    tot = 0
    for d in digits[:-1]:
        tot = (tot + int(d)) * 2
    rem = tot % 11
    res = (12 - rem) % 11
    expected = "X" if res == 10 else str(res)
    norm = "-".join(digits[i : i + 4] for i in range(0, 16, 4))
    return {"normalized_orcid": norm, "checksum_valid": digits[-1] == expected}


@capability_tool({
    "tool_id": "research.learning_pedagogy.cloze_flashcard_blank_gen",
    "name": "Highlighted ==Answer== Markdown Cloze Flashcard Generator",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "learning_pedagogy",
    "description": "Convert study notes containing ==term== highlights into active-recall cloze prompt/answer flashcard pairs.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Anki Cloze Deletion Active Recall Generation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["markdown"],
        "properties": {"markdown": {"type": "string", "minLength": 8}},
    },
    "output_schema": {
        "type": "object",
        "required": ["cards", "card_count"],
        "properties": {"cards": {"type": "array"}, "card_count": {"type": "integer"}},
    },
})
def cloze_flashcard_blank_gen(markdown: str) -> dict[str, Any]:
    """Extract ==highlighted== terms into spaced-repetition cloze flashcards."""
    cards = []
    for line in markdown.splitlines():
        s = line.strip()
        if not s:
            continue
        for m in re.finditer(r"==([^=]+)==", s):
            ans = m.group(1).strip()
            prompt = s[: m.start()] + "[___]" + s[m.end() :]
            cards.append({"prompt": prompt, "answer": ans})
    if not cards:
        raise ValueError("No ==term== cloze markers found.")
    return {"cards": cards, "card_count": len(cards)}


@capability_tool({
    "tool_id": "research.knowledge_synthesis.jaccard_keyword_cluster",
    "name": "Single-Linkage Jaccard Keyword Topic Paper Clusterer",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "knowledge_synthesis",
    "description": "Group research records into connected topic clusters whenever keyword Jaccard similarity >= min_similarity.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Single-Linkage Connected Component Bibliometric Clustering"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["papers", "min_similarity"],
        "properties": {
            "papers": {"type": "array", "minItems": 2, "items": {"type": "object", "required": ["id", "keywords"]}},
            "min_similarity": {"type": "number", "minimum": 0.05, "maximum": 1.0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["clusters", "cluster_count"],
        "properties": {"clusters": {"type": "array"}, "cluster_count": {"type": "integer"}},
    },
})
def jaccard_keyword_cluster(papers: list[dict[str, Any]], min_similarity: float) -> dict[str, Any]:
    """Cluster papers cleanly via Union-Find over Jaccard keyword edges."""
    ids = [str(p["id"]) for p in papers]
    kws = [{str(k).lower().strip() for k in p["keywords"] if str(k).strip()} for p in papers]
    parent = list(range(len(papers)))

    def _find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i in range(len(papers)):
        for j in range(i + 1, len(papers)):
            u = kws[i] | kws[j]
            sim = len(kws[i] & kws[j]) / len(u) if u else 0.0
            if sim >= min_similarity:
                ri, rj = _find(i), _find(j)
                if ri != rj:
                    parent[rj] = ri

    groups: dict[int, list[str]] = {}
    for i, pid in enumerate(ids):
        groups.setdefault(_find(i), []).append(pid)
    clusters = sorted(groups.values(), key=lambda c: (-len(c), c[0]))
    return {"clusters": clusters, "cluster_count": len(clusters)}


@capability_tool({
    "tool_id": "research.citations_literature.preprint_version_timeline",
    "name": "Preprint-to-Peer-Reviewed Version Provenance Timeline Sorter",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "citations_literature",
    "description": "Order paper version snapshots chronologically and flag whether peer-reviewed journal publication succeeded preprint.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Academic Preprint Versioning & Publication Provenance"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["versions"],
        "properties": {
            "versions": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["label", "date_iso", "stage"]}}
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["ordered_labels", "latest_stage", "has_peer_reviewed"],
        "properties": {"ordered_labels": {"type": "array"}, "latest_stage": {"type": "string"}, "has_peer_reviewed": {"type": "boolean"}},
    },
})
def preprint_version_timeline(versions: list[dict[str, str]]) -> dict[str, Any]:
    """Sort academic manuscript versions chronologically tracking peer-review."""
    ordered = sorted(versions, key=lambda v: v["date_iso"])
    return {
        "ordered_labels": [v["label"] for v in ordered],
        "latest_stage": ordered[-1]["stage"],
        "has_peer_reviewed": any(v["stage"].lower() == "peer_reviewed" for v in ordered),
    }
