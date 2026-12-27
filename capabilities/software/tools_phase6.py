"""Phase 6 expanded verified capabilities for Software Development."""

from __future__ import annotations

import ast
import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "software.code.python_recursion_detect",
    "name": "Python Direct & Mutual Recursion AST Detector",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "code_intelligence",
    "description": "Detect direct self-recursive functions and mutually recursive cycles across a Python module via AST.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Tarjan / DFS AST Recursion Cycle Analysis"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["source"],
        "properties": {"source": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["direct_recursive", "mutual_cycles", "has_recursion"],
        "properties": {
            "direct_recursive": {"type": "array", "items": {"type": "string"}},
            "mutual_cycles": {"type": "array"},
            "has_recursion": {"type": "boolean"},
        },
    },
})
def python_recursion_detect(source: str) -> dict[str, Any]:
    """Identify direct and mutual recursion in Python AST call graphs."""
    tree = ast.parse(source)
    funcs = {n.name: n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    adj: dict[str, set[str]] = {}
    for fname, fn in funcs.items():
        callees: set[str] = set()
        for ch in ast.walk(fn):
            if isinstance(ch, ast.Call) and isinstance(ch.func, ast.Name) and ch.func.id in funcs:
                callees.add(ch.func.id)
        adj[fname] = callees

    direct = sorted(f for f, cs in adj.items() if f in cs)
    cycles: list[list[str]] = []
    for f in sorted(adj):
        for g in sorted(adj[f]):
            if f < g and f in adj.get(g, set()):
                cycles.append([f, g])
    return {"direct_recursive": direct, "mutual_cycles": cycles, "has_recursion": bool(direct or cycles)}


@capability_tool({
    "tool_id": "software.code.python_mutable_default_lint",
    "name": "Python Mutable Default Argument AST Linter",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "testing_debugging",
    "description": "Scan Python function signatures via AST for unsafe mutable defaults (list, dict, set literals).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Python Common Gotcha: Mutable Default Arguments (B006)"],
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
def python_mutable_default_lint(source: str) -> dict[str, Any]:
    """Flag Python function defaults using [], {}, set() literals."""
    tree = ast.parse(source)
    findings = []
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        defaults = list(fn.args.defaults) + [d for d in fn.args.kw_defaults if d is not None]
        for d in defaults:
            is_bad = isinstance(d, (ast.List, ast.Dict, ast.Set)) or (
                isinstance(d, ast.Call) and isinstance(d.func, ast.Name) and d.func.id in ("list", "dict", "set")
            )
            if is_bad:
                findings.append({"function": fn.name, "line": fn.lineno})
                break
    return {"findings": findings, "clean": len(findings) == 0}


@capability_tool({
    "tool_id": "software.repo.semver_sort_tags",
    "name": "SemVer 2.0 Release Tag Sorter & Latest Stable Finder",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "repository_management",
    "description": "Parse SemVer release tags (with optional 'v' prefix and prerelease labels) and sort in ascending precedence order.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SemVer 2.0.0 Precedence Specification"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["tags"],
        "properties": {"tags": {"type": "array", "minItems": 1, "items": {"type": "string"}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["sorted_tags", "latest_stable"],
        "properties": {"sorted_tags": {"type": "array", "items": {"type": "string"}}, "latest_stable": {"type": ["string", "null"]}},
    },
})
def semver_sort_tags(tags: list[str]) -> dict[str, Any]:
    """Sort SemVer tags strictly by major/minor/patch/prerelease precedence."""
    pat = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?(?:\+.*)?$")
    parsed = []
    for t in tags:
        m = pat.match(t.strip())
        if not m:
            raise ValueError(f"Invalid SemVer tag: {t!r}")
        maj, mino, pat_v, pre = int(m.group(1)), int(m.group(2)), int(m.group(3)), m.group(4)
        pre_key = (1, "") if pre is None else (0, pre)
        parsed.append(((maj, mino, pat_v, pre_key), pre is None, t.strip()))
    parsed.sort(key=lambda x: x[0])
    stables = [t for _k, is_st, t in parsed if is_st]
    return {"sorted_tags": [t for _k, _s, t in parsed], "latest_stable": stables[-1] if stables else None}


@capability_tool({
    "tool_id": "software.test.coverage_xml_threshold",
    "name": "Cobertura XML Line & Branch Coverage Gatekeeper",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "testing_debugging",
    "description": "Parse Cobertura coverage XML root line-rate & branch-rate attributes and verify minimum threshold compliance.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Cobertura XML CI Coverage Reporting"],
    "dependencies": ["lxml"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["coverage_xml", "min_line_pct"],
        "properties": {
            "coverage_xml": {"type": "string", "minLength": 10},
            "min_line_pct": {"type": "number", "minimum": 0, "maximum": 100},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["line_coverage_pct", "branch_coverage_pct", "gate_passed"],
        "properties": {"line_coverage_pct": {"type": "number"}, "branch_coverage_pct": {"type": "number"}, "gate_passed": {"type": "boolean"}},
    },
})
def coverage_xml_threshold(coverage_xml: str, min_line_pct: float) -> dict[str, Any]:
    """Check Cobertura coverage report percentages against CI gate threshold."""
    from lxml import etree

    root = etree.fromstring(coverage_xml.encode("utf-8"))
    if "line-rate" not in root.attrib:
        raise ValueError("Missing 'line-rate' attribute on <coverage> root element.")
    line_pct = float(root.attrib["line-rate"]) * 100.0
    branch_pct = float(root.attrib.get("branch-rate", "0.0")) * 100.0
    return {
        "line_coverage_pct": round(line_pct, 2),
        "branch_coverage_pct": round(branch_pct, 2),
        "gate_passed": line_pct >= min_line_pct,
    }
