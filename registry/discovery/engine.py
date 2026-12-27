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


def _char_ngrams_and_words(text: str) -> Counter[str]:
    cleaned = re.sub(r"[^a-z0-9._\s]+", " ", text.lower())
    words = [w for w in cleaned.split() if len(w) > 1]
    counts: Counter[str] = Counter(words)
    for w in words:
        if len(w) >= 3:
            for i in range(len(w) - 2):
                counts[f"~{w[i:i+3]}"] += 0.5
    return counts


def _cosine_counter(a: Counter[str], b: Counter[str]) -> float:
    if not a or not b:
        return 0.0
    dot = sum(a[k] * b[k] for k in a if k in b)
    if dot <= 0:
        return 0.0
    na = math.sqrt(sum(v * v for v in a.values()))
    nb = math.sqrt(sum(v * v for v in b.values()))
    return dot / (na * nb) if na and nb else 0.0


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
        """Hybrid search using SQLite FTS5 pre-selection + semantic similarity + telemetry ranking."""
        q_clean = query.strip()
        candidate_rows: dict[str, tuple[ToolSpec, float]] = {}

        with self.registry._conn() as conn:
            if q_clean:
                terms = re.findall(r"[a-zA-Z0-9_]+", q_clean)
                fts_query = " OR ".join(f'"{t}"*' for t in terms[:12]) if terms else ""
                if fts_query:
                    sql = """
                        SELECT t.spec_json, bm25(tools_fts, 2.0, 1.5, 1.2, 1.0) AS rank
                        FROM tools_fts f
                        JOIN tools t ON t.tool_id = f.tool_id
                        WHERE tools_fts MATCH ?
                    """
                    params: list[Any] = [fts_query]
                    if category:
                        sql += " AND t.category = ?"
                        params.append(category)
                    sql += " ORDER BY rank LIMIT ?"
                    params.append(max(limit * 8, 100))
                    for row in conn.execute(sql, params).fetchall():
                        spec = ToolSpec.model_validate_json(row["spec_json"])
                        # SQLite bm25 returns negative values (more negative = better match)
                        lex = min(1.0, max(0.0, -float(row["rank"]) / 10.0))
                        candidate_rows[spec.tool_id] = (spec, lex)

            # Supplement with filtered scan if FTS returned few results or query is empty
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
        dense_scores = (
            self.vector_index.query_scores(q_clean, list(candidate_rows.keys()))
            if (self.vector_index and q_clean and candidate_rows)
            else {}
        )

        matches: list[DiscoveryMatch] = []
        for spec, lex_score in candidate_rows.values():
            if verified_only and not spec.is_verified_countable():
                continue
            if cost_classification and spec.cost_classification != cost_classification:
                continue
            if _SECURITY_ORDER.get(spec.security_classification, 99) > max_sec_rank:
                continue
            if "cross_platform" not in spec.supported_platforms and target_plat not in spec.supported_platforms:
                continue

            doc_vec = _char_ngrams_and_words(
                f"{spec.tool_id} {spec.name} {spec.category} {spec.subcategory} {spec.description}"
            )
            sparse_sem = _cosine_counter(q_vec, doc_vec) if q_clean else 0.5
            dense_sem = dense_scores.get(spec.tool_id, sparse_sem)
            sem_score = 0.65 * sparse_sem + 0.35 * dense_sem

            reliability = 0.75
            if self.telemetry:
                st = self.telemetry.get_tool_stats(spec.tool_id)
                if st and st["total_runs"] > 0:
                    reliability = st["success_runs"] / st["total_runs"]

            cost_bonus = 0.15 if spec.cost_classification == "local_free" else 0.0
            verif_bonus = 0.1 if spec.is_verified_countable() else 0.0
            learning_prior = self.learning.get_ranking_prior(spec.tool_id) if self.learning else 0.0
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
