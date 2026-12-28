"""Phase 10 expanded verified capabilities for Software Development."""

from __future__ import annotations

import ast
import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "software.code_intelligence.python_empty_except_scan",
    "name": "Python AST Bare Except & Swallowed Exception Scanner",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "code_intelligence",
    "description": "Detect bare except: clauses and silent 'except Exception: pass' handlers in Python source via AST.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["PEP 8 / Bandit B110 Try-Except-Pass Linting"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["source"],
        "properties": {"source": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["findings", "clean"],
        "properties": {"findings": {"type": "array"}, "clean": {"type": "boolean"}},
    },
})
def python_empty_except_scan(source: str) -> dict[str, Any]:
    """Scan Python AST try/except handlers for bare or silent except blocks."""
    tree = ast.parse(source)
    findings = []
    for n in ast.walk(tree):
        if isinstance(n, ast.ExceptHandler):
            if n.type is None:
                findings.append({"line": n.lineno, "kind": "bare_except"})
            elif len(n.body) == 1 and isinstance(n.body[0], ast.Pass):
                findings.append({"line": n.lineno, "kind": "except_pass"})
    return {"findings": findings, "clean": len(findings) == 0}


@capability_tool({
    "tool_id": "software.development_generation.dataclass_to_sql_ddl",
    "name": "Typed Entity Field Map to SQLite/Postgres CREATE TABLE DDL",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "development_generation",
    "description": "Compile structured table name + column type specs into clean SQL CREATE TABLE IF NOT EXISTS DDL statements.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["ANSI SQL DDL Schema Generation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["table_name", "columns"],
        "properties": {"table_name": {"type": "string", "minLength": 2}, "columns": {"type": "object", "minProperties": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["sql_ddl", "column_count"],
        "properties": {"sql_ddl": {"type": "string"}, "column_count": {"type": "integer"}},
    },
})
def dataclass_to_sql_ddl(table_name: str, columns: dict[str, str]) -> dict[str, Any]:
    """Generate clean CREATE TABLE DDL from typed field mappings."""
    if not columns:
        raise ValueError("columns dictionary must not be empty.")
    t_safe = re.sub(r"[^a-zA-Z0-9_]", "_", table_name.strip())
    type_map = {"int": "INTEGER", "integer": "INTEGER", "float": "REAL", "number": "REAL", "bool": "BOOLEAN", "str": "TEXT", "string": "TEXT"}
    defs = []
    for col, ty in columns.items():
        c_safe = re.sub(r"[^a-zA-Z0-9_]", "_", str(col).strip())
        sql_t = type_map.get(str(ty).lower(), "TEXT")
        pk = " PRIMARY KEY" if c_safe == "id" else " NOT NULL"
        defs.append(f"  {c_safe} {sql_t}{pk}")
    ddl = f"CREATE TABLE IF NOT EXISTS {t_safe} (\n" + ",\n".join(defs) + "\n);"
    return {"sql_ddl": ddl, "column_count": len(columns)}


@capability_tool({
    "tool_id": "software.testing_debugging.flaky_retry_budget_sim",
    "name": "CI Suite Pass Probability Under Per-Test Flake & Retry Caps",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "testing_debugging",
    "description": "Compute green-build suite probability given per-test reliability p, suite test count, and max retries cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Binomial Independent CI Flake Probability Model"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["per_test_pass_prob", "test_count", "max_retries"],
        "properties": {
            "per_test_pass_prob": {"type": "number", "minimum": 0.5, "maximum": 1.0},
            "test_count": {"type": "integer", "minimum": 1, "maximum": 10000},
            "max_retries": {"type": "integer", "minimum": 0, "maximum": 10},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["suite_pass_no_retry_pct", "suite_pass_with_retry_pct"],
        "properties": {"suite_pass_no_retry_pct": {"type": "number"}, "suite_pass_with_retry_pct": {"type": "number"}},
    },
})
def flaky_retry_budget_sim(
    per_test_pass_prob: float, test_count: int, max_retries: int
) -> dict[str, Any]:
    """Calculate overall CI suite pass probability with and without retries."""
    no_ret = (per_test_pass_prob ** test_count) * 100.0
    p_eff = 1.0 - ((1.0 - per_test_pass_prob) ** (max_retries + 1))
    with_ret = (p_eff ** test_count) * 100.0
    return {"suite_pass_no_retry_pct": round(no_ret, 2), "suite_pass_with_retry_pct": round(with_ret, 2)}


@capability_tool({
    "tool_id": "software.repository_management.conventional_scope_stats",
    "name": "Conventional Commit Scope & Prefix Distribution Profiler",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "repository_management",
    "description": "Summarize Git commit header subjects by commit type and optional scope counts cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Conventional Commits 1.0 Scope Telemetry"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["subjects"],
        "properties": {"subjects": {"type": "array", "minItems": 1, "items": {"type": "string"}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["by_type", "by_scope", "total_parsed"],
        "properties": {"by_type": {"type": "object"}, "by_scope": {"type": "object"}, "total_parsed": {"type": "integer"}},
    },
})
def conventional_scope_stats(subjects: list[str]) -> dict[str, Any]:
    """Aggregate Conventional Commit type and scope frequencies."""
    by_t: dict[str, int] = {}
    by_s: dict[str, int] = {}
    rx = re.compile(r"^([a-z]+)(?:\(([^)]+)\))?!?:")
    parsed = 0
    for s in subjects:
        m = rx.match(s.strip())
        if not m:
            continue
        parsed += 1
        t, sc = m.group(1), m.group(2) or "_unscoped"
        by_t[t] = by_t.get(t, 0) + 1
        by_s[sc] = by_s.get(sc, 0) + 1
    if parsed == 0:
        raise ValueError("No valid Conventional Commit headers matched.")
    return {"by_type": by_t, "by_scope": by_s, "total_parsed": parsed}


@capability_tool({
    "tool_id": "software.code_intelligence.python_dataclass_frozen_audit",
    "name": "Python AST Dataclass Immutability (frozen=True) Auditor",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "code_intelligence",
    "description": "Scan Python classes decorated with @dataclass inspecting whether frozen=True immutability is enabled.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Python dataclasses frozen=True Value Object Safety"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["source"],
        "properties": {"source": {"type": "string", "minLength": 10}},
    },
    "output_schema": {
        "type": "object",
        "required": ["dataclasses", "unfrozen_classes", "all_frozen"],
        "properties": {"dataclasses": {"type": "array"}, "unfrozen_classes": {"type": "array"}, "all_frozen": {"type": "boolean"}},
    },
})
def python_dataclass_frozen_audit(source: str) -> dict[str, Any]:
    """Audit @dataclass classes via AST for frozen=True usage."""
    tree = ast.parse(source)
    all_dc: list[str] = []
    unfrozen: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            for dec in node.decorator_list:
                seg = ast.get_source_segment(source, dec) or ""
                if "dataclass" in seg:
                    all_dc.append(node.name)
                    if "frozen=True" not in seg.replace(" ", ""):
                        unfrozen.append(node.name)
                    break
    if not all_dc:
        raise ValueError("No @dataclass classes found in source.")
    return {"dataclasses": all_dc, "unfrozen_classes": unfrozen, "all_frozen": len(unfrozen) == 0}
