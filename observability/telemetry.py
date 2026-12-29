"""Execution telemetry, tracing spans, and local SQLite performance store."""

from __future__ import annotations

import json
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

try:
    from opentelemetry import trace as _otel_trace  # type: ignore

    _OTEL_TRACER = _otel_trace.get_tracer("omnicapability.runtime")
except Exception:
    _OTEL_TRACER = None


class TelemetryStore:
    """Stores execution traces and per-tool reliability/latency statistics."""

    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    @contextmanager
    def _conn(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA synchronous=OFF;")
        conn.execute("PRAGMA busy_timeout=5000;")
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def _init_schema(self) -> None:
        with self._conn() as conn:
            conn.executescript(
                """
                PRAGMA journal_mode=PERSIST;
                PRAGMA synchronous=OFF;
                PRAGMA temp_store=MEMORY;
                CREATE TABLE IF NOT EXISTS execution_traces (
                    trace_id TEXT PRIMARY KEY,
                    tool_id TEXT NOT NULL,
                    started_at TEXT NOT NULL,
                    duration_ms REAL NOT NULL,
                    status TEXT NOT NULL,
                    cache_hit INTEGER NOT NULL DEFAULT 0,
                    error_message TEXT DEFAULT '',
                    metadata_json TEXT DEFAULT '{}'
                );
                CREATE INDEX IF NOT EXISTS idx_traces_tool ON execution_traces(tool_id);
                CREATE TABLE IF NOT EXISTS tool_stats (
                    tool_id TEXT PRIMARY KEY,
                    total_runs INTEGER NOT NULL DEFAULT 0,
                    success_runs INTEGER NOT NULL DEFAULT 0,
                    failed_runs INTEGER NOT NULL DEFAULT 0,
                    avg_latency_ms REAL NOT NULL DEFAULT 0.0,
                    last_executed_at TEXT NOT NULL
                );
                """
            )

    def record_execution(
        self,
        tool_id: str,
        duration_ms: float,
        status: str,
        cache_hit: bool = False,
        error_message: str = "",
        metadata: dict[str, Any] | None = None,
    ) -> str:
        trace_id = uuid.uuid4().hex
        now = datetime.now(timezone.utc).isoformat()
        is_ok = 1 if status == "success" else 0
        is_fail = 0 if status == "success" else 1
        if _OTEL_TRACER is not None:
            try:
                with _OTEL_TRACER.start_as_current_span(f"tool.{tool_id}") as span:
                    span.set_attribute("omni.tool_id", tool_id)
                    span.set_attribute("omni.status", status)
                    span.set_attribute("omni.duration_ms", float(duration_ms))
                    span.set_attribute("omni.cache_hit", bool(cache_hit))
            except Exception:
                pass
        with self._conn() as conn:
            conn.execute(
                """
                INSERT INTO execution_traces (
                    trace_id, tool_id, started_at, duration_ms, status, cache_hit, error_message, metadata_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    trace_id,
                    tool_id,
                    now,
                    duration_ms,
                    status,
                    1 if cache_hit else 0,
                    error_message,
                    json.dumps(metadata or {}, ensure_ascii=False),
                ),
            )
            conn.execute(
                """
                INSERT INTO tool_stats (tool_id, total_runs, success_runs, failed_runs, avg_latency_ms, last_executed_at)
                VALUES (?, 1, ?, ?, ?, ?)
                ON CONFLICT(tool_id) DO UPDATE SET
                    avg_latency_ms = ROUND(((tool_stats.avg_latency_ms * tool_stats.total_runs) + excluded.avg_latency_ms) / (tool_stats.total_runs + 1), 3),
                    total_runs = tool_stats.total_runs + 1,
                    success_runs = tool_stats.success_runs + excluded.success_runs,
                    failed_runs = tool_stats.failed_runs + excluded.failed_runs,
                    last_executed_at = excluded.last_executed_at
                """,
                (tool_id, is_ok, is_fail, round(duration_ms, 3), now),
            )
        return trace_id

    def get_tool_stats(self, tool_id: str) -> dict[str, Any] | None:
        with self._conn() as conn:
            row = conn.execute("SELECT * FROM tool_stats WHERE tool_id = ?", (tool_id,)).fetchone()
            return dict(row) if row else None

    def get_bulk_tool_stats(self, tool_ids: list[str] | None = None) -> dict[str, dict[str, Any]]:
        """Fetch stats for many tools in a single SQLite query instead of N+1 connections."""
        if tool_ids is not None and not tool_ids:
            return {}
        with self._conn() as conn:
            if tool_ids is None:
                rows = conn.execute("SELECT * FROM tool_stats").fetchall()
            else:
                placeholders = ",".join("?" for _ in tool_ids)
                rows = conn.execute(
                    f"SELECT * FROM tool_stats WHERE tool_id IN ({placeholders})",
                    tool_ids,
                ).fetchall()
            return {r["tool_id"]: dict(r) for r in rows}

    def get_recent_traces(self, limit: int = 50) -> list[dict[str, Any]]:
        bounded = max(1, min(500, int(limit)))
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT * FROM execution_traces ORDER BY started_at DESC LIMIT ?", (bounded,)
            ).fetchall()
            return [dict(r) for r in rows]

    def prune_traces(self, keep_latest: int = 10000) -> int:
        """Trim old execution_traces rows while preserving lifetime tool_stats aggregates."""
        keep = max(0, int(keep_latest))
        with self._conn() as conn:
            total = int(conn.execute("SELECT COUNT(*) FROM execution_traces").fetchone()[0])
            if total <= keep:
                return 0
            cur = conn.execute(
                """
                DELETE FROM execution_traces
                WHERE trace_id NOT IN (
                    SELECT trace_id FROM execution_traces
                    ORDER BY started_at DESC, rowid DESC
                    LIMIT ?
                )
                """,
                (keep,),
            )
            return int(cur.rowcount)

    def get_summary(self) -> dict[str, Any]:
        with self._conn() as conn:
            row = conn.execute(
                """
                SELECT COUNT(*) AS total_executions,
                       SUM(CASE WHEN status = 'success' THEN 1 ELSE 0 END) AS successes,
                       AVG(duration_ms) AS avg_latency_ms
                FROM execution_traces
                """
            ).fetchone()
            return {
                "total_executions": row["total_executions"] or 0,
                "successes": row["successes"] or 0,
                "avg_latency_ms": round(row["avg_latency_ms"] or 0.0, 3),
            }
