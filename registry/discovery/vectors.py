"""Deterministic dense vector projection index backed by SQLite + NumPy for semantic discovery."""

from __future__ import annotations

import hashlib
import math
import re
import sqlite3
import struct
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

import numpy as np

from core.schema import ToolSpec

_DIM = 64


def embed_text_dense(text: str, dim: int = _DIM) -> np.ndarray:
    """Project words and character 3-grams deterministically into an L2-normalized dense vector."""
    vec = np.zeros(dim, dtype=np.float32)
    tokens = re.findall(r"[a-z0-9_]+", text.lower())
    features: list[tuple[str, float]] = [(t, 1.0) for t in tokens]
    for t in tokens:
        if len(t) >= 3:
            for i in range(len(t) - 2):
                features.append((f"~{t[i:i+3]}", 0.5))

    for feat, weight in features:
        h = hashlib.blake2b(feat.encode("utf-8"), digest_size=8).digest()
        idx_raw, sign_raw = struct.unpack("<II", h)
        idx = idx_raw % dim
        sign = 1.0 if (sign_raw & 1) == 0 else -1.0
        vec[idx] += sign * weight

    norm = float(np.linalg.norm(vec))
    if norm > 0.0:
        vec /= norm
    return vec


class DenseVectorIndex:
    """Persists and queries normalized dense tool embeddings in SQLite."""

    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    @contextmanager
    def _conn(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def _init_schema(self) -> None:
        with self._conn() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS tool_vectors (
                    tool_id TEXT PRIMARY KEY,
                    fingerprint TEXT NOT NULL,
                    vector_blob BLOB NOT NULL
                )
                """
            )

    def sync_specs(self, specs: list[ToolSpec]) -> int:
        """Index missing or updated ToolSpecs into dense float32 vector blobs."""
        with self._conn() as conn:
            existing = {
                r["tool_id"]: r["fingerprint"]
                for r in conn.execute("SELECT tool_id, fingerprint FROM tool_vectors").fetchall()
            }
            upserts = []
            for s in specs:
                if existing.get(s.tool_id) == s.capability_fingerprint:
                    continue
                vec = embed_text_dense(f"{s.tool_id} {s.name} {s.category} {s.subcategory} {s.description}")
                upserts.append((s.tool_id, s.capability_fingerprint, vec.tobytes()))
            if upserts:
                conn.executemany(
                    """
                    INSERT INTO tool_vectors (tool_id, fingerprint, vector_blob)
                    VALUES (?, ?, ?)
                    ON CONFLICT(tool_id) DO UPDATE SET
                        fingerprint=excluded.fingerprint,
                        vector_blob=excluded.vector_blob
                    """,
                    upserts,
                )
            return len(upserts)

    def query_scores(self, query: str, candidate_ids: list[str] | None = None) -> dict[str, float]:
        """Compute cosine similarity between query embedding and stored dense vectors."""
        if not query.strip():
            return {}
        q_vec = embed_text_dense(query)
        with self._conn() as conn:
            if candidate_ids:
                placeholders = ",".join("?" for _ in candidate_ids)
                rows = conn.execute(
                    f"SELECT tool_id, vector_blob FROM tool_vectors WHERE tool_id IN ({placeholders})",
                    candidate_ids,
                ).fetchall()
            else:
                rows = conn.execute("SELECT tool_id, vector_blob FROM tool_vectors").fetchall()

        scores: dict[str, float] = {}
        for r in rows:
            v = np.frombuffer(r["vector_blob"], dtype=np.float32)
            if len(v) == _DIM:
                sim = float(np.dot(q_vec, v))
                scores[r["tool_id"]] = max(0.0, round(sim, 4))
        return scores
