"""Execution telemetry, tracing spans, and local SQLite performance store."""

from __future__ import annotations

import json
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator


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
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def _init_schema(self) -> None:
        with self._conn() as conn:
            conn.executescript(
                """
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
        try:
            from opentelemetry import trace as otel_trace  # type: ignore

            tracer = otel_trace.get_tracer("omnicapability.runtime")
            with tracer.start_as_current_span(f"tool.{tool_id}") as span:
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
            row = conn.execute("SELECT * FROM tool_stats WHERE tool_id = ?", (tool_id,)).fetchone()
            if row is None:
                conn.execute(
                    """
                    INSERT INTO tool_stats (tool_id, total_runs, success_runs, failed_runs, avg_latency_ms, last_executed_at)
                    VALUES (?, 1, ?, ?, ?, ?)
                    """,
                    (tool_id, is_ok, is_fail, duration_ms, now),
                )
            else:
                new_total = row["total_runs"] + 1
                new_avg = ((row["avg_latency_ms"] * row["total_runs"]) + duration_ms) / new_total
                conn.execute(
                    """
                    UPDATE tool_stats
                    SET total_runs = ?, success_runs = success_runs + ?, failed_runs = failed_runs + ?,
                        avg_latency_ms = ?, last_executed_at = ?
                    WHERE tool_id = ?
                    """,
                    (new_total, is_ok, is_fail, round(new_avg, 3), now, tool_id),
                )
        return trace_id

    def get_tool_stats(self, tool_id: str) -> dict[str, Any] | None:
        with self._conn() as conn:
            row = conn.execute("SELECT * FROM tool_stats WHERE tool_id = ?", (tool_id,)).fetchone()
            return dict(row) if row else None

    def get_recent_traces(self, limit: int = 50) -> list[dict[str, Any]]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT * FROM execution_traces ORDER BY started_at DESC LIMIT ?", (limit,)
            ).fetchall()
            return [dict(r) for r in rows]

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
