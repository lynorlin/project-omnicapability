"""Hybrid Tool Discovery Engine combining FTS5 BM25, token/n-gram similarity, filters, and telemetry ranking."""

from __future__ import annotations

import math
import platform
import re
from collections import Counter
from dataclasses import dataclass
from typing import Any

from core.schema import ToolSpec
from learning.feedback import OperationalLearningStore
from observability.telemetry import TelemetryStore
from registry.discovery.vectors import DenseVectorIndex
from registry.store import CapabilityRegistry

_SECURITY_ORDER = {
    "safe_read_only": 0,
    "local_compute": 1,
    "workspace_write": 2,
    "network_egress": 3,
    "system_privileged": 4,
}


def _current_platform_tag() -> str:
    sys_name = platform.system().lower()
    if "windows" in sys_name:
        return "windows"
    if "darwin" in sys_name:
        return "macos"
    return "linux"


_STOPWORDS = frozenset({
    "a", "an", "and", "or", "the", "for", "of", "to", "in", "on", "with", "by", "from", "is", "are", "using", "into",
})


def _char_ngrams_and_words(text: str) -> Counter[str]:
    cleaned = re.sub(r"[^a-z0-9._\s]+", " ", text.lower())
    words = [w for w in cleaned.split() if len(w) > 1]
    counts: Counter[str] = Counter(words)
    for w in words:
        if len(w) >= 3:
            for i in range(len(w) - 2):
                counts[f"~{w[i:i+3]}"] += 0.5
    return counts


def _cosine_precomputed(a: Counter[str], norm_a: float, b: Counter[str], norm_b: float) -> float:
    if not a or not b or norm_a <= 0 or norm_b <= 0:
        return 0.0
    if len(a) > len(b):
        a, b = b, a
    dot = sum(val * b[k] for k, val in a.items() if k in b)
    if dot <= 0:
        return 0.0
    return dot / (norm_a * norm_b)


def _cosine_counter(a: Counter[str], b: Counter[str]) -> float:
    if not a or not b:
        return 0.0
    na = math.sqrt(sum(v * v for v in a.values()))
    nb = math.sqrt(sum(v * v for v in b.values()))
    return _cosine_precomputed(a, na, b, nb)


@dataclass
class DiscoveryMatch:
    spec: ToolSpec
    score: float
    lexical_score: float
    semantic_score: float
    reliability_score: float
    cost_bonus: float


class DiscoveryEngine:
    """Dynamic capability discovery that loads only top-k relevant tool definitions."""

    def __init__(
        self,
        registry: CapabilityRegistry,
        telemetry: TelemetryStore | None = None,
        learning: OperationalLearningStore | None = None,
        vector_index: DenseVectorIndex | None = None,
    ):
        self.registry = registry
        self.telemetry = telemetry
        self.learning = learning
        self.vector_index = vector_index
        self._doc_vec_cache: dict[tuple[str, str], tuple[Counter[str], float]] = {}

    def _get_doc_vec(self, spec: ToolSpec) -> tuple[Counter[str], float]:
        key = (spec.tool_id, spec.capability_fingerprint or "")
        cached = self._doc_vec_cache.get(key)
        if cached is not None:
            return cached
        vec = _char_ngrams_and_words(
            f"{spec.tool_id} {spec.name} {spec.category} {spec.subcategory} {spec.description}"
        )
        norm = math.sqrt(sum(v * v for v in vec.values()))
        self._doc_vec_cache[key] = (vec, norm)
        return vec, norm

    def search(
        self,
        query: str,
        *,
        limit: int = 10,
        category: str | None = None,
        cost_classification: str | None = None,
        max_security_classification: str | None = None,
        verified_only: bool = False,
        platform_filter: str | None = None,
    ) -> list[DiscoveryMatch]:
        """Hybrid search using SQLite FTS5 pre-selection + full-catalog semantic fallback + batch ranking."""
        q_clean = query.strip()
        candidate_rows: dict[str, tuple[ToolSpec, float]] = {}
        dense_all_scores: dict[str, float] = {}

        with self.registry._conn() as conn:
            if q_clean:
                raw_terms = re.findall(r"[a-zA-Z0-9_]+", q_clean)
                terms = [t for t in raw_terms if t.lower() not in _STOPWORDS] or raw_terms
                fts_query = " OR ".join(f'"{t}"*' for t in terms[:12]) if terms else ""
                if fts_query:
                    sql = """
                        SELECT t.spec_json, bm25(tools_fts, 2.5, 2.0, 1.2, 1.0) AS rank
                        FROM tools_fts f
                        JOIN tools t ON t.tool_id = f.tool_id
                        WHERE tools_fts MATCH ?
                    """
                    params: list[Any] = [fts_query]
                    if category:
                        sql += " AND t.category = ?"
                        params.append(category)
                    sql += " ORDER BY rank LIMIT ?"
                    params.append(max(limit * 8, 80))
                    for row in conn.execute(sql, params).fetchall():
                        spec = ToolSpec.model_validate_json(row["spec_json"])
                        lex = min(1.0, max(0.0, -float(row["rank"]) / 10.0))
                        candidate_rows[spec.tool_id] = (spec, lex)

                # Unbiased dense semantic expansion across the full catalog when FTS matches are sparse
                if self.vector_index and len(candidate_rows) < max(limit * 4, 40):
                    dense_all_scores = self.vector_index.query_scores(q_clean)
                    top_vec_ids = [
                        tid for tid, _ in sorted(dense_all_scores.items(), key=lambda kv: -kv[1])[: max(limit * 8, 80)]
                        if tid not in candidate_rows
                    ]
                    if top_vec_ids:
                        ph = ",".join("?" for _ in top_vec_ids)
                        vec_sql = f"SELECT spec_json FROM tools WHERE tool_id IN ({ph})"
                        vec_params: list[Any] = list(top_vec_ids)
                        if category:
                            vec_sql += " AND category = ?"
                            vec_params.append(category)
                        for row in conn.execute(vec_sql, vec_params).fetchall():
                            spec = ToolSpec.model_validate_json(row["spec_json"])
                            candidate_rows[spec.tool_id] = (spec, 0.0)

            # Empty query or tiny catalog fallback
            if len(candidate_rows) < limit * 2:
                sql = "SELECT spec_json FROM tools WHERE 1=1"
                params = []
                if category:
                    sql += " AND category = ?"
                    params.append(category)
                sql += " LIMIT ?"
                params.append(max(limit * 20, 250))
                for row in conn.execute(sql, params).fetchall():
                    spec = ToolSpec.model_validate_json(row["spec_json"])
                    if spec.tool_id not in candidate_rows:
                        candidate_rows[spec.tool_id] = (spec, 0.0)

        target_plat = platform_filter or _current_platform_tag()
        max_sec_rank = _SECURITY_ORDER.get(max_security_classification, 99) if max_security_classification else 99
        q_vec = _char_ngrams_and_words(q_clean)
        q_norm = math.sqrt(sum(v * v for v in q_vec.values()))

        filtered_candidates: list[tuple[ToolSpec, float]] = []
        for spec, lex_score in candidate_rows.values():
            if verified_only and not spec.is_verified_countable():
                continue
            if cost_classification and spec.cost_classification != cost_classification:
                continue
            if _SECURITY_ORDER.get(spec.security_classification, 99) > max_sec_rank:
                continue
            if "cross_platform" not in spec.supported_platforms and target_plat not in spec.supported_platforms:
                continue
            filtered_candidates.append((spec, lex_score))

        cand_ids = [s.tool_id for s, _ in filtered_candidates]
        dense_scores = dense_all_scores or (
            self.vector_index.query_scores(q_clean, cand_ids)
            if (self.vector_index and q_clean and cand_ids)
            else {}
        )
        bulk_stats = self.telemetry.get_bulk_tool_stats(cand_ids) if (self.telemetry and cand_ids) else {}
        bulk_priors = self.learning.get_bulk_ranking_priors(cand_ids) if (self.learning and cand_ids) else {}

        matches: list[DiscoveryMatch] = []
        for spec, lex_score in filtered_candidates:
            if q_clean:
                doc_vec, doc_norm = self._get_doc_vec(spec)
                sparse_sem = _cosine_precomputed(q_vec, q_norm, doc_vec, doc_norm)
            else:
                sparse_sem = 0.5
            dense_sem = dense_scores.get(spec.tool_id, sparse_sem)
            sem_score = 0.65 * sparse_sem + 0.35 * dense_sem

            reliability = 0.75
            st = bulk_stats.get(spec.tool_id)
            if st and st["total_runs"] > 0:
                reliability = st["success_runs"] / st["total_runs"]

            cost_bonus = 0.15 if spec.cost_classification == "local_free" else 0.0
            verif_bonus = 0.1 if spec.is_verified_countable() else 0.0
            learning_prior = bulk_priors.get(spec.tool_id, 0.0)
            total_score = (0.40 * lex_score) + (0.40 * sem_score) + (0.10 * reliability) + cost_bonus + verif_bonus + learning_prior

            matches.append(
                DiscoveryMatch(
                    spec=spec,
                    score=round(total_score, 4),
                    lexical_score=round(lex_score, 4),
                    semantic_score=round(sem_score, 4),
                    reliability_score=round(reliability, 4),
                    cost_bonus=round(cost_bonus, 4),
                )
            )

        matches.sort(key=lambda m: (-m.score, m.spec.tool_id))
        return matches[:limit]
