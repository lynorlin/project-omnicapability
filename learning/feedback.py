"""Controlled evidence-based operational learning store for tool ranking & retry tuning."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator


class OperationalLearningStore:
    """Tracks user ratings and outcome signals to compute bounded ranking adjustments without altering code."""

    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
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
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS tool_feedback (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tool_id TEXT NOT NULL,
                    query TEXT NOT NULL,
                    rating INTEGER NOT NULL CHECK(rating BETWEEN -1 AND 1),
                    note TEXT DEFAULT '',
                    created_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_fb_tool ON tool_feedback(tool_id);
                """
            )

    def record_feedback(self, tool_id: str, query: str, rating: int, note: str = "") -> None:
        """Record bounded feedback (-1 negative, 0 neutral, +1 positive) for discovery ranking."""
        if rating not in (-1, 0, 1):
            raise ValueError("rating must be -1, 0, or 1.")
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO tool_feedback (tool_id, query, rating, note, created_at) VALUES (?, ?, ?, ?, ?)",
                (tool_id, query, rating, note, datetime.now(timezone.utc).isoformat()),
            )

    def get_ranking_prior(self, tool_id: str) -> float:
        """Return a bounded [-0.15, +0.15] ranking prior computed from empirical feedback."""
        with self._conn() as conn:
            row = conn.execute(
                "SELECT COUNT(*) AS n, COALESCE(SUM(rating), 0) AS s FROM tool_feedback WHERE tool_id = ?",
                (tool_id,),
            ).fetchone()
        n = int(row["n"])
        if n == 0:
            return 0.0
        # Laplace-smoothed normalized score capped at +-0.15
        avg = float(row["s"]) / (n + 2.0)
        return round(max(-0.15, min(0.15, avg * 0.15)), 4)

    def get_bulk_ranking_priors(self, tool_ids: list[str] | None = None) -> dict[str, float]:
        """Compute bounded [-0.15, +0.15] priors for many tools in a single SQLite query."""
        if tool_ids is not None and not tool_ids:
            return {}
        with self._conn() as conn:
            if tool_ids is None:
                rows = conn.execute(
                    "SELECT tool_id, COUNT(*) AS n, COALESCE(SUM(rating), 0) AS s FROM tool_feedback GROUP BY tool_id"
                ).fetchall()
            else:
                placeholders = ",".join("?" for _ in tool_ids)
                rows = conn.execute(
                    f"""
                    SELECT tool_id, COUNT(*) AS n, COALESCE(SUM(rating), 0) AS s
                    FROM tool_feedback
                    WHERE tool_id IN ({placeholders})
                    GROUP BY tool_id
                    """,
                    tool_ids,
                ).fetchall()
        priors: dict[str, float] = {}
        for r in rows:
            n = int(r["n"])
            if n > 0:
                avg = float(r["s"]) / (n + 2.0)
                priors[r["tool_id"]] = round(max(-0.15, min(0.15, avg * 0.15)), 4)
        return priors
