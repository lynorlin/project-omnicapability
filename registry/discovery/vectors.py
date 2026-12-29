"""Deterministic dense vector projection index backed by SQLite + NumPy for semantic discovery."""

from __future__ import annotations

import hashlib
import math
import re
import sqlite3
import struct
import threading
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
        self._mem_cache: tuple[list[str], np.ndarray] | None = None
        self._cache_lock = threading.Lock()
        self._init_schema()

    @contextmanager
    def _conn(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path, timeout=5.0)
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

    def count(self) -> int:
        with self._conn() as conn:
            return int(conn.execute("SELECT COUNT(*) FROM tool_vectors").fetchone()[0])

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
                with self._cache_lock:
                    self._mem_cache = None
            return len(upserts)

    def query_scores(self, query: str, candidate_ids: list[str] | None = None) -> dict[str, float]:
        """Compute cosine similarity between query embedding and stored dense vectors."""
        if not query.strip():
            return {}
        q_vec = embed_text_dense(query)
        cached = None
        if candidate_ids is None:
            with self._cache_lock:
                cached = self._mem_cache
        if cached is not None:
            tool_ids, mat = cached
        else:
            with self._conn() as conn:
                if candidate_ids:
                    placeholders = ",".join("?" for _ in candidate_ids)
                    rows = conn.execute(
                        f"SELECT tool_id, vector_blob FROM tool_vectors WHERE tool_id IN ({placeholders})",
                        candidate_ids,
                    ).fetchall()
                else:
                    rows = conn.execute("SELECT tool_id, vector_blob FROM tool_vectors").fetchall()
            valid = [(r["tool_id"], r["vector_blob"]) for r in rows if len(r["vector_blob"]) == _DIM * 4]
            if not valid:
                return {}
            tool_ids = [t for t, _ in valid]
            mat = np.frombuffer(b"".join(b for _, b in valid), dtype=np.float32).reshape(len(valid), _DIM)
            if candidate_ids is None:
                with self._cache_lock:
                    self._mem_cache = (tool_ids, mat)

        if mat.shape[0] == 0:
            return {}
        sims = np.clip(mat @ q_vec, 0.0, None)
        return {tid: round(float(s), 4) for tid, s in zip(tool_ids, sims.tolist())}
