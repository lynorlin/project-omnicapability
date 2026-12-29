"""User-controlled persistent memory engine with workspace isolation, provenance, TTL, and deletion."""

from __future__ import annotations

import hashlib
import json
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Iterator, Literal

MemoryType = Literal["working", "episodic", "semantic", "procedural"]


class MemoryStore:
    """Optional, inspectable, user-owned local memory engine backed by SQLite."""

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
                CREATE TABLE IF NOT EXISTS memories (
                    memory_id TEXT PRIMARY KEY,
                    workspace_id TEXT NOT NULL,
                    memory_type TEXT NOT NULL,
                    content TEXT NOT NULL,
                    content_hash TEXT NOT NULL,
                    provenance TEXT NOT NULL,
                    tags_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    expires_at TEXT
                );
                CREATE UNIQUE INDEX IF NOT EXISTS idx_mem_dedup ON memories(workspace_id, memory_type, content_hash);
                """
            )

    def put(
        self,
        workspace_id: str,
        memory_type: MemoryType,
        content: str,
        *,
        provenance: str = "user_local",
        tags: list[str] | None = None,
        ttl_seconds: int | None = None,
    ) -> dict[str, Any]:
        """Store a memory entry with automatic content-hash deduplication and optional TTL."""
        if not str(workspace_id).strip():
            raise ValueError("workspace_id must not be empty.")
        if not str(content).strip():
            raise ValueError("memory content must not be empty.")
        if ttl_seconds is not None and ttl_seconds <= 0:
            raise ValueError("ttl_seconds must be positive when provided.")
        content_hash = hashlib.sha256(content.strip().encode("utf-8")).hexdigest()
        now = datetime.now(timezone.utc)
        now_iso = now.isoformat()
        expires_at = (now + timedelta(seconds=ttl_seconds)).isoformat() if ttl_seconds is not None else None
        memory_id = uuid.uuid4().hex[:16]
        with self._conn() as conn:
            # Evict any expired duplicate before checking deduplication so re-storing works cleanly
            conn.execute(
                """
                DELETE FROM memories
                WHERE workspace_id = ? AND memory_type = ? AND content_hash = ?
                  AND expires_at IS NOT NULL AND expires_at <= ?
                """,
                (workspace_id, memory_type, content_hash, now_iso),
            )
            existing = conn.execute(
                "SELECT memory_id FROM memories WHERE workspace_id = ? AND memory_type = ? AND content_hash = ?",
                (workspace_id, memory_type, content_hash),
            ).fetchone()
            if existing:
                return {"memory_id": existing["memory_id"], "deduplicated": True}
            conn.execute(
                """
                INSERT INTO memories (
                    memory_id, workspace_id, memory_type, content, content_hash,
                    provenance, tags_json, created_at, expires_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    memory_id,
                    workspace_id,
                    memory_type,
                    content,
                    content_hash,
                    provenance,
                    json.dumps(tags or []),
                    now_iso,
                    expires_at,
                ),
            )
        return {"memory_id": memory_id, "deduplicated": False}

    def query(
        self,
        workspace_id: str,
        *,
        keyword: str = "",
        memory_type: MemoryType | None = None,
        limit: int = 20,
    ) -> list[dict[str, Any]]:
        """Retrieve non-expired memories scoped strictly to the specified workspace."""
        now_iso = datetime.now(timezone.utc).isoformat()
        bounded_limit = max(1, min(500, int(limit)))
        sql = """
            SELECT * FROM memories
            WHERE workspace_id = ?
              AND (expires_at IS NULL OR expires_at > ?)
        """
        params: list[Any] = [workspace_id, now_iso]
        if memory_type:
            sql += " AND memory_type = ?"
            params.append(memory_type)
        if keyword.strip():
            escaped = keyword.strip().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
            sql += " AND (content LIKE ? ESCAPE '\\' OR tags_json LIKE ? ESCAPE '\\')"
            pat = f"%{escaped}%"
            params.extend([pat, pat])
        sql += " ORDER BY created_at DESC LIMIT ?"
        params.append(bounded_limit)
        with self._conn() as conn:
            rows = conn.execute(sql, params).fetchall()
            return [dict(r) for r in rows]

    def delete(self, workspace_id: str, memory_id: str) -> bool:
        """Delete a specific memory item owned by the workspace."""
        with self._conn() as conn:
            cur = conn.execute(
                "DELETE FROM memories WHERE workspace_id = ? AND memory_id = ?",
                (workspace_id, memory_id),
            )
            return cur.rowcount > 0

    def purge_expired(self) -> int:
        now_iso = datetime.now(timezone.utc).isoformat()
        with self._conn() as conn:
            cur = conn.execute(
                "DELETE FROM memories WHERE expires_at IS NOT NULL AND expires_at <= ?",
                (now_iso,),
            )
            return cur.rowcount
