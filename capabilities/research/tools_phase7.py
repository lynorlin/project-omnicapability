"""Phase 7 expanded verified capabilities for Research & Education."""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "research.citations.ris_to_bibtex_convert",
    "name": "RIS Reference File to BibTeX Entry Transcoder",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "citations_literature",
    "description": "Parse RIS bibliography text (TY/TI/AU/PY/DO tags) cleanly into standard BibTeX @article entries.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RIS & BibTeX Academic Reference Interoperability"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["ris_text"],
        "properties": {"ris_text": {"type": "string", "minLength": 15}},
    },
    "output_schema": {
        "type": "object",
        "required": ["bibtex", "entry_count"],
        "properties": {"bibtex": {"type": "string"}, "entry_count": {"type": "integer"}},
    },
})
def ris_to_bibtex_convert(ris_text: str) -> dict[str, Any]:
    """Transcode RIS reference blocks cleanly into BibTeX entries."""
    records: list[dict[str, Any]] = []
    cur: dict[str, Any] = {"authors": []}
    for raw in ris_text.splitlines():
        m = re.match(r"^([A-Z0-9]{2})\s{2}-\s*(.*)$", raw.strip())
        if not m:
            continue
        tag, val = m.group(1), m.group(2).strip()
        if tag == "ER":
            if cur.get("title"):
                records.append(cur)
            cur = {"authors": []}
        elif tag == "TI":
            cur["title"] = val
        elif tag == "AU":
            cur["authors"].append(val)
        elif tag == "PY":
            cur["year"] = val[:4]
        elif tag == "DO":
            cur["doi"] = val
    if not records:
        raise ValueError("No complete RIS records ending with 'ER  -' found.")
    bibs = []
    for idx, r in enumerate(records, start=1):
        surname = re.sub(r"[^a-z0-9]", "", (r["authors"][0].split(",")[0] if r["authors"] else "ref").lower()) or "ref"
        yr = r.get("year", "nd")
        key = f"{surname}{yr}_{idx}"
        au_str = " and ".join(r["authors"]) if r["authors"] else "Unknown"
        lines = [f"@article{{{key},", f"  title = {{{r['title']}}},", f"  author = {{{au_str}}},", f"  year = {{{yr}}}"]
        if r.get("doi"):
            lines.append(f"  doi = {{{r['doi']}}}")
        bibs.append("\n".join(lines) + "\n}")
    return {"bibtex": "\n\n".join(bibs), "entry_count": len(records)}


@capability_tool({
    "tool_id": "research.learning.f1_rubric_precision_recall",
    "name": "Exact Label-Set Micro/Macro Precision, Recall & F1 Grader",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "learning_pedagogy",
    "description": "Compute exact set-based micro Precision, Recall, F1, and Jaccard overlap between predicted tags and gold answers.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Multi-Label Set Evaluation Precision/Recall/F1"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["predicted_items", "gold_items"],
        "properties": {
            "predicted_items": {"type": "array", "items": {"type": "string"}},
            "gold_items": {"type": "array", "minItems": 1, "items": {"type": "string"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["precision", "recall", "f1", "jaccard"],
        "properties": {"precision": {"type": "number"}, "recall": {"type": "number"}, "f1": {"type": "number"}, "jaccard": {"type": "number"}},
    },
})
def f1_rubric_precision_recall(predicted_items: list[str], gold_items: list[str]) -> dict[str, Any]:
    """Compute exact label-set precision, recall, F1, and Jaccard."""
    p = {x.strip().lower() for x in predicted_items if x.strip()}
    g = {x.strip().lower() for x in gold_items if x.strip()}
    if not g:
        raise ValueError("gold_items cannot be empty.")
    tp = len(p & g)
    prec = tp / len(p) if p else 0.0
    rec = tp / len(g)
    f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
    jac = tp / len(p | g)
    return {"precision": round(prec, 4), "recall": round(rec, 4), "f1": round(f1, 4), "jaccard": round(jac, 4)}


@capability_tool({
    "tool_id": "research.knowledge.tf_idf_cosine_pairs",
    "name": "Pairwise Abstract TF-IDF Document Similarity Matrix",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "knowledge_synthesis",
    "description": "Vectorize research abstracts with smooth IDF weights and return pairwise cosine similarity matrix & top matching pair.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Salton Vector Space TF-IDF Document Cosine Similarity"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["documents"],
        "properties": {"documents": {"type": "array", "minItems": 2, "items": {"type": "string", "minLength": 5}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["similarity_matrix", "most_similar_pair", "max_similarity"],
        "properties": {"similarity_matrix": {"type": "array"}, "most_similar_pair": {"type": "array"}, "max_similarity": {"type": "number"}},
    },
})
def tf_idf_cosine_pairs(documents: list[str]) -> dict[str, Any]:
    """Compute pairwise smooth TF-IDF cosine similarity across abstracts."""
    tok_docs = [re.findall(r"[a-z0-9]+", d.lower()) for d in documents]
    if any(not td for td in tok_docs):
        raise ValueError("Every document must contain alphanumeric tokens.")
    n = len(tok_docs)
    df: Counter[str] = Counter()
    for td in tok_docs:
        df.update(set(td))
    idf = {t: math.log((1 + n) / (1 + c)) + 1.0 for t, c in df.items()}
    vecs: list[dict[str, float]] = []
    norms: list[float] = []
    for td in tok_docs:
        tf = Counter(td)
        v = {t: (cnt / len(td)) * idf[t] for t, cnt in tf.items()}
        vecs.append(v)
        norms.append(math.sqrt(sum(w * w for w in v.values())))
    mat = [[0.0] * n for _ in range(n)]
    best_pair = [0, 1]
    best_val = -1.0
    for i in range(n):
        for j in range(n):
            if i == j:
                mat[i][j] = 1.0
                continue
            dot = sum(w * vecs[j].get(t, 0.0) for t, w in vecs[i].items())
            sim = dot / max(1e-12, norms[i] * norms[j])
            mat[i][j] = round(sim, 4)
            if i < j and sim > best_val:
                best_val = sim
                best_pair = [i, j]
    return {"similarity_matrix": mat, "most_similar_pair": best_pair, "max_similarity": round(best_val, 4)}


@capability_tool({
    "tool_id": "research.stats.odds_ratio_2x2_ci",
    "name": "2x2 Epidemiological Odds Ratio, Relative Risk & Woolf 95% CI",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "citations_literature",
    "description": "Compute exact 2x2 table Odds Ratio, Relative Risk, and Woolf log-scale 95% confidence interval cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Woolf (1955) 2x2 Contingency Odds Ratio Confidence Interval"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["exposed_case", "exposed_ctrl", "unexposed_case", "unexposed_ctrl"],
        "properties": {
            "exposed_case": {"type": "integer", "minimum": 1},
            "exposed_ctrl": {"type": "integer", "minimum": 1},
            "unexposed_case": {"type": "integer", "minimum": 1},
            "unexposed_ctrl": {"type": "integer", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["odds_ratio", "ci95_low", "ci95_high", "relative_risk"],
        "properties": {"odds_ratio": {"type": "number"}, "ci95_low": {"type": "number"}, "ci95_high": {"type": "number"}, "relative_risk": {"type": "number"}},
    },
})
def odds_ratio_2x2_ci(
    exposed_case: int, exposed_ctrl: int, unexposed_case: int, unexposed_ctrl: int
) -> dict[str, Any]:
    """Calculate Odds Ratio, Relative Risk, and Woolf 95% confidence bounds."""
    a, b, c, d = exposed_case, exposed_ctrl, unexposed_case, unexposed_ctrl
    or_val = (a * d) / (b * c)
    se = math.sqrt((1 / a) + (1 / b) + (1 / c) + (1 / d))
    lo = math.exp(math.log(or_val) - 1.96 * se)
    hi = math.exp(math.log(or_val) + 1.96 * se)
    rr = (a / (a + b)) / (c / (c + d))
    return {"odds_ratio": round(or_val, 4), "ci95_low": round(lo, 4), "ci95_high": round(hi, 4), "relative_risk": round(rr, 4)}
