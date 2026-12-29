"""SQLite + FTS5 Master Capability Registry capable of scaling past 50,000+ tools."""

from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

import yaml

from core.schema import ToolSpec
from registry.fingerprint import check_potential_duplicate, compute_capability_fingerprint


class DuplicateToolError(ValueError):
    """Raised when registering a capability that duplicates an existing distinct tool."""


class CapabilityRegistry:
    """Centralized, versioned capability registry backed by SQLite + FTS5 and YAML specs."""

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
                PRAGMA journal_mode=WAL;
                CREATE TABLE IF NOT EXISTS tools (
                    tool_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    version TEXT NOT NULL,
                    category TEXT NOT NULL,
                    subcategory TEXT NOT NULL,
                    description TEXT NOT NULL,
                    capability_type TEXT NOT NULL,
                    implementation_status TEXT NOT NULL,
                    verification_status TEXT NOT NULL,
                    cost_classification TEXT NOT NULL,
                    security_classification TEXT NOT NULL,
                    capability_fingerprint TEXT NOT NULL,
                    spec_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_tools_cat ON tools(category, subcategory);
                CREATE INDEX IF NOT EXISTS idx_tools_status ON tools(implementation_status, verification_status);
                CREATE INDEX IF NOT EXISTS idx_tools_fp ON tools(capability_fingerprint);

                CREATE VIRTUAL TABLE IF NOT EXISTS tools_fts USING fts5(
                    tool_id UNINDEXED,
                    name,
                    category,
                    subcategory,
                    description,
                    tokenize='porter unicode61'
                );

                CREATE TABLE IF NOT EXISTS duplicate_rejections (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    candidate_tool_id TEXT NOT NULL,
                    matched_tool_id TEXT NOT NULL,
                    similarity REAL NOT NULL,
                    rejected_at TEXT NOT NULL
                );
                """
            )

    def register(
        self,
        spec: ToolSpec,
        *,
        check_duplicates: bool = True,
        allow_update: bool = True,
    ) -> ToolSpec:
        """Register or update a ToolSpec after fingerprinting and deduplication checks."""
        fp = spec.capability_fingerprint or compute_capability_fingerprint(spec)
        spec = spec.model_copy(update={"capability_fingerprint": fp})

        with self._conn() as conn:
            existing_row = conn.execute(
                "SELECT tool_id FROM tools WHERE tool_id = ?", (spec.tool_id,)
            ).fetchone()
            if existing_row and not allow_update:
                raise DuplicateToolError(f"Tool '{spec.tool_id}' already exists.")

            if check_duplicates:
                same_cat_rows = conn.execute(
                    "SELECT spec_json FROM tools WHERE (category = ? OR capability_fingerprint = ?) AND tool_id != ?",
                    (spec.category, fp, spec.tool_id),
                ).fetchall()
                existing_specs = [ToolSpec.model_validate_json(r["spec_json"]) for r in same_cat_rows]
                is_dup, matched_id, sim = check_potential_duplicate(spec, existing_specs)
                if is_dup and matched_id:
                    conn.execute(
                        """
                        INSERT INTO duplicate_rejections (candidate_tool_id, matched_tool_id, similarity, rejected_at)
                        VALUES (?, ?, ?, ?)
                        """,
                        (spec.tool_id, matched_id, sim, datetime.now(timezone.utc).isoformat()),
                    )
                    conn.commit()
                    raise DuplicateToolError(
                        f"Tool '{spec.tool_id}' duplicates '{matched_id}' (similarity={sim})."
                    )

            now = datetime.now(timezone.utc).isoformat()
            spec_json = spec.model_dump_json()
            conn.execute(
                """
                INSERT INTO tools (
                    tool_id, name, version, category, subcategory, description,
                    capability_type, implementation_status, verification_status,
                    cost_classification, security_classification, capability_fingerprint,
                    spec_json, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(tool_id) DO UPDATE SET
                    name=excluded.name,
                    version=excluded.version,
                    category=excluded.category,
                    subcategory=excluded.subcategory,
                    description=excluded.description,
                    capability_type=excluded.capability_type,
                    implementation_status=excluded.implementation_status,
                    verification_status=excluded.verification_status,
                    cost_classification=excluded.cost_classification,
                    security_classification=excluded.security_classification,
                    capability_fingerprint=excluded.capability_fingerprint,
                    spec_json=excluded.spec_json,
                    updated_at=excluded.updated_at
                """,
                (
                    spec.tool_id,
                    spec.name,
                    spec.version,
                    spec.category,
                    spec.subcategory,
                    spec.description,
                    spec.capability_type,
                    spec.implementation_status,
                    spec.verification_status,
                    spec.cost_classification,
                    spec.security_classification,
                    fp,
                    spec_json,
                    now,
                ),
            )
            conn.execute("DELETE FROM tools_fts WHERE tool_id = ?", (spec.tool_id,))
            conn.execute(
                "INSERT INTO tools_fts (tool_id, name, category, subcategory, description) VALUES (?, ?, ?, ?, ?)",
                (spec.tool_id, spec.name, spec.category, spec.subcategory, spec.description),
            )
        return spec

    def bulk_register(self, specs: list[ToolSpec], *, check_duplicates: bool = True) -> dict[str, Any]:
        """Register many tools inside a single transaction using batched executemany for high throughput."""
        inserted = 0
        rejected = 0
        now = datetime.now(timezone.utc).isoformat()
        with self._conn() as conn:
            known_fps: dict[str, str] = {}
            existing_ids: set[str] = set()
            for r in conn.execute("SELECT tool_id, capability_fingerprint FROM tools").fetchall():
                existing_ids.add(r["tool_id"])
                known_fps[r["capability_fingerprint"]] = r["tool_id"]

            tool_rows: list[tuple[Any, ...]] = []
            fts_delete_ids: list[tuple[str]] = []
            fts_insert_rows: list[tuple[str, str, str, str, str]] = []
            dup_rows: list[tuple[str, str, float, str]] = []

            for spec in specs:
                fp = spec.capability_fingerprint or compute_capability_fingerprint(spec)
                if check_duplicates and fp in known_fps and known_fps[fp] != spec.tool_id:
                    rejected += 1
                    dup_rows.append((spec.tool_id, known_fps[fp], 1.0, now))
                    continue
                if spec.capability_fingerprint != fp:
                    spec = spec.model_copy(update={"capability_fingerprint": fp})
                known_fps[fp] = spec.tool_id
                tool_rows.append(
                    (
                        spec.tool_id,
                        spec.name,
                        spec.version,
                        spec.category,
                        spec.subcategory,
                        spec.description,
                        spec.capability_type,
                        spec.implementation_status,
                        spec.verification_status,
                        spec.cost_classification,
                        spec.security_classification,
                        fp,
                        spec.model_dump_json(),
                        now,
                    )
                )
                if spec.tool_id in existing_ids:
                    fts_delete_ids.append((spec.tool_id,))
                fts_insert_rows.append((spec.tool_id, spec.name, spec.category, spec.subcategory, spec.description))
                inserted += 1

            if dup_rows:
                conn.executemany(
                    "INSERT INTO duplicate_rejections (candidate_tool_id, matched_tool_id, similarity, rejected_at) VALUES (?, ?, ?, ?)",
                    dup_rows,
                )
            if tool_rows:
                conn.executemany(
                    """
                    INSERT INTO tools (
                        tool_id, name, version, category, subcategory, description,
                        capability_type, implementation_status, verification_status,
                        cost_classification, security_classification, capability_fingerprint,
                        spec_json, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(tool_id) DO UPDATE SET
                        name=excluded.name, version=excluded.version, category=excluded.category,
                        subcategory=excluded.subcategory, description=excluded.description,
                        capability_type=excluded.capability_type,
                        implementation_status=excluded.implementation_status,
                        verification_status=excluded.verification_status,
                        cost_classification=excluded.cost_classification,
                        security_classification=excluded.security_classification,
                        capability_fingerprint=excluded.capability_fingerprint,
                        spec_json=excluded.spec_json, updated_at=excluded.updated_at
                    """,
                    tool_rows,
                )
            if fts_delete_ids:
                conn.executemany("DELETE FROM tools_fts WHERE tool_id = ?", fts_delete_ids)
            if fts_insert_rows:
                conn.executemany(
                    "INSERT INTO tools_fts (tool_id, name, category, subcategory, description) VALUES (?, ?, ?, ?, ?)",
                    fts_insert_rows,
                )
        return {"inserted": inserted, "rejected_duplicates": rejected}

    def get(self, tool_id: str) -> ToolSpec | None:
        with self._conn() as conn:
            row = conn.execute("SELECT spec_json FROM tools WHERE tool_id = ?", (tool_id,)).fetchone()
            return ToolSpec.model_validate_json(row["spec_json"]) if row else None

    def list_tools(
        self,
        *,
        category: str | None = None,
        verification_status: str | None = None,
        capability_type: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[ToolSpec]:
        clauses: list[str] = []
        params: list[Any] = []
        if category:
            clauses.append("category = ?")
            params.append(category)
        if verification_status:
            clauses.append("verification_status = ?")
            params.append(verification_status)
        if capability_type:
            clauses.append("capability_type = ?")
            params.append(capability_type)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        sql = f"SELECT spec_json FROM tools {where} ORDER BY tool_id LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        with self._conn() as conn:
            rows = conn.execute(sql, params).fetchall()
            return [ToolSpec.model_validate_json(r["spec_json"]) for r in rows]

    def update_verification(
        self,
        tool_id: str,
        *,
        implementation_status: str,
        verification_status: str,
        benchmark_results: dict[str, Any] | None = None,
    ) -> ToolSpec:
        spec = self.get(tool_id)
        if spec is None:
            raise KeyError(f"Unknown tool_id: {tool_id}")
        updates: dict[str, Any] = {
            "implementation_status": implementation_status,
            "verification_status": verification_status,
        }
        if benchmark_results is not None:
            updates["benchmark_results"] = benchmark_results
        updated = spec.model_copy(update=updates)
        return self.register(updated, check_duplicates=False, allow_update=True)

    def count(self) -> int:
        with self._conn() as conn:
            return int(conn.execute("SELECT COUNT(*) FROM tools").fetchone()[0])

    def stats(self) -> dict[str, Any]:
        with self._conn() as conn:
            total = conn.execute("SELECT COUNT(*) FROM tools").fetchone()[0]
            verified_countable = conn.execute(
                """
                SELECT COUNT(*) FROM tools
                WHERE verification_status = 'verified'
                  AND implementation_status IN ('verified', 'published')
                """
            ).fetchone()[0]
            by_impl = {
                r["implementation_status"]: r[1]
                for r in conn.execute(
                    "SELECT implementation_status, COUNT(*) FROM tools GROUP BY implementation_status"
                ).fetchall()
            }
            by_verif = {
                r["verification_status"]: r[1]
                for r in conn.execute(
                    "SELECT verification_status, COUNT(*) FROM tools GROUP BY verification_status"
                ).fetchall()
            }
            by_dept = {
                r["category"]: r[1]
                for r in conn.execute(
                    "SELECT category, COUNT(*) FROM tools GROUP BY category ORDER BY category"
                ).fetchall()
            }
            by_dept_verified = {
                r["category"]: r[1]
                for r in conn.execute(
                    """
                    SELECT category, COUNT(*) FROM tools
                    WHERE verification_status = 'verified'
                      AND implementation_status IN ('verified', 'published')
                    GROUP BY category ORDER BY category
                    """
                ).fetchall()
            }
            by_cost = {
                r["cost_classification"]: r[1]
                for r in conn.execute(
                    "SELECT cost_classification, COUNT(*) FROM tools GROUP BY cost_classification"
                ).fetchall()
            }
            by_type = {
                r["capability_type"]: r[1]
                for r in conn.execute(
                    "SELECT capability_type, COUNT(*) FROM tools GROUP BY capability_type"
                ).fetchall()
            }
            dups = conn.execute("SELECT COUNT(*) FROM duplicate_rejections").fetchone()[0]
        return {
            "total_registered": total,
            "verified_countable": verified_countable,
            "target_total": 50000,
            "completion_percent": round((verified_countable / 50000.0) * 100.0, 4),
            "by_implementation_status": by_impl,
            "by_verification_status": by_verif,
            "by_department": by_dept,
            "by_department_verified": by_dept_verified,
            "by_cost_classification": by_cost,
            "by_capability_type": by_type,
            "duplicates_rejected": dups,
        }

    def export_catalog_json(self, output_path: Path) -> Path:
        """Write a deterministic JSON snapshot of the Master Capability Registry."""
        stats = self.stats()
        tools = [json.loads(t.model_dump_json()) for t in self.list_tools(limit=100000)]
        payload = {
            "schema_version": "1.0.0",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "summary": stats,
            "tools": tools,
        }
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        return output_path

    def export_yaml_catalog(self, catalog_dir: Path) -> int:
        """Export individual tool YAML files grouped by department."""
        catalog_dir.mkdir(parents=True, exist_ok=True)
        tools = self.list_tools(limit=100000)
        for t in tools:
            dept_dir = catalog_dir / t.category
            dept_dir.mkdir(parents=True, exist_ok=True)
            path = dept_dir / f"{t.tool_id}.yaml"
            path.write_text(yaml.safe_dump(t.model_dump(), sort_keys=False, allow_unicode=True), encoding="utf-8")
        return len(tools)
