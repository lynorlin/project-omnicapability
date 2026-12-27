"""Local SQLite analytics, SciPy non-parametric stats, autocorrelation, and pivot aggregation."""

from __future__ import annotations

import re
import sqlite3
from collections import defaultdict
from typing import Any

import numpy as np
from scipy import stats

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "data_science.sql.sqlite_memory_query",
    "name": "In-Memory SQLite Analytical Query Runner",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "tabular_formats",
    "description": "Load JSON records into an ephemeral SQLite table 'records' and execute a validated read-only SELECT SQL query.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SQLite 3.49 in-memory OLAP query"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["records", "sql"],
        "properties": {
            "records": {"type": "array", "items": {"type": "object"}, "minItems": 1},
            "sql": {"type": "string", "minLength": 6},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["columns", "rows", "row_count"],
        "properties": {"columns": {"type": "array"}, "rows": {"type": "array"}, "row_count": {"type": "integer"}},
    },
})
def sqlite_memory_query(records: list[dict[str, Any]], sql: str) -> dict[str, Any]:
    clean_sql = sql.strip().rstrip(";")
    if not re.match(r"^(SELECT|WITH)\b", clean_sql, re.IGNORECASE) or ";" in clean_sql:
        raise ValueError("Only single read-only SELECT/WITH queries are permitted.")
    cols = sorted({k for r in records for k in r.keys()})
    conn = sqlite3.connect(":memory:")
    try:
        col_defs = ", ".join(f'"{c}"' for c in cols)
        conn.execute(f"CREATE TABLE records ({col_defs})")
        placeholders = ", ".join("?" for _ in cols)
        conn.executemany(
            f"INSERT INTO records ({col_defs}) VALUES ({placeholders})",
            [tuple(r.get(c) for c in cols) for r in records],
        )
        cur = conn.execute(clean_sql)
        out_cols = [d[0] for d in cur.description] if cur.description else []
        out_rows = [list(r) for r in cur.fetchall()]
        return {"columns": out_cols, "rows": out_rows, "row_count": len(out_rows)}
    finally:
        conn.close()


@capability_tool({
    "tool_id": "data_science.stats.scipy_mann_whitney",
    "name": "SciPy Mann-Whitney U Non-Parametric Test",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "statistics_outliers",
    "description": "Compare two independent non-normal samples using the Mann-Whitney U rank test via SciPy.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SciPy stats.mannwhitneyu"],
    "dependencies": ["scipy"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["sample_a", "sample_b"],
        "properties": {
            "sample_a": {"type": "array", "items": {"type": "number"}, "minItems": 2},
            "sample_b": {"type": "array", "items": {"type": "number"}, "minItems": 2},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["u_statistic", "p_value"],
        "properties": {"u_statistic": {"type": "number"}, "p_value": {"type": "number"}},
    },
})
def scipy_mann_whitney(sample_a: list[float], sample_b: list[float]) -> dict[str, Any]:
    res = stats.mannwhitneyu(sample_a, sample_b, alternative="two-sided")
    return {"u_statistic": round(float(res.statistic), 5), "p_value": round(float(res.pvalue), 6)}


@capability_tool({
    "tool_id": "data_science.timeseries.autocorrelation",
    "name": "Time-Series Lag Autocorrelation (ACF)",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "forecasting_ml",
    "description": "Compute sample autocorrelation coefficients for lags 1..max_lag on a numeric series.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Box-Jenkins Autocorrelation Function"],
    "dependencies": ["numpy"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["values", "max_lag"],
        "properties": {
            "values": {"type": "array", "items": {"type": "number"}, "minItems": 4},
            "max_lag": {"type": "integer", "minimum": 1, "maximum": 50},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["acf"],
        "properties": {"acf": {"type": "object"}},
    },
})
def autocorrelation(values: list[float], max_lag: int = 5) -> dict[str, Any]:
    arr = np.array(values, dtype=float)
    arr = arr - np.mean(arr)
    denom = float(np.dot(arr, arr))
    acf: dict[str, float] = {}
    for lag in range(1, min(max_lag, len(arr) - 1) + 1):
        num = float(np.dot(arr[:-lag], arr[lag:]))
        acf[str(lag)] = round(num / denom, 5) if denom > 0 else 0.0
    return {"acf": acf}


@capability_tool({
    "tool_id": "data_science.tabular.pivot_aggregate",
    "name": "Tabular Group-By Aggregator",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "tabular_formats",
    "description": "Group JSON records by a categorical key and compute sum, mean, min, max, and count on a numeric field.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Relational group-by aggregation"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["records", "group_key", "value_key"],
        "properties": {
            "records": {"type": "array", "items": {"type": "object"}, "minItems": 1},
            "group_key": {"type": "string"},
            "value_key": {"type": "string"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["groups"],
        "properties": {"groups": {"type": "object"}},
    },
})
def pivot_aggregate(records: list[dict[str, Any]], group_key: str, value_key: str) -> dict[str, Any]:
    buckets: dict[str, list[float]] = defaultdict(list)
    for r in records:
        g = str(r.get(group_key, "null"))
        if value_key in r and r[value_key] is not None:
            buckets[g].append(float(r[value_key]))
    out = {}
    for g, vals in sorted(buckets.items()):
        out[g] = {
            "count": len(vals),
            "sum": round(sum(vals), 4),
            "mean": round(sum(vals) / len(vals), 4),
            "min": min(vals),
            "max": max(vals),
        }
    return {"groups": out}
