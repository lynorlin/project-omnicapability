"""Phase 9 expanded verified capabilities for Software Development."""

from __future__ import annotations

import ast
import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "software.code_intelligence.python_global_mutation_scan",
    "name": "Python AST Function-Level Global Mutation Scanner",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "code_intelligence",
    "description": "Detect Python functions declaring module-level `global` state mutations via AST traversal.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Python AST ast.Global Functional Purity Linting (PLW0603)"],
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
def python_global_mutation_scan(source: str) -> dict[str, Any]:
    """Identify functions mutating module globals via AST ast.Global nodes."""
    tree = ast.parse(source)
    findings: list[dict[str, Any]] = []
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for node in ast.walk(fn):
            if isinstance(node, ast.Global):
                findings.append({"function": fn.name, "line": node.lineno, "names": list(node.names)})
    return {"findings": findings, "clean": len(findings) == 0}


@capability_tool({
    "tool_id": "software.development_generation.pydantic_model_from_sample",
    "name": "AST-Validated Pydantic v2 Model Source Generator",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "development_generation",
    "description": "Generate an AST-verified Pydantic v2 BaseModel Python class from a sample JSON object dictionary.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Pydantic v2 BaseModel Python Code Scaffolding"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["class_name", "sample"],
        "properties": {"class_name": {"type": "string", "minLength": 2}, "sample": {"type": "object", "minProperties": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["python_code", "field_count", "ast_valid"],
        "properties": {"python_code": {"type": "string"}, "field_count": {"type": "integer"}, "ast_valid": {"type": "boolean"}},
    },
})
def pydantic_model_from_sample(class_name: str, sample: dict[str, Any]) -> dict[str, Any]:
    """Generate clean Pydantic BaseModel class code from sample keys."""
    if not sample:
        raise ValueError("sample dictionary must not be empty.")
    cls = re.sub(r"[^A-Za-z0-9_]", "", class_name) or "GeneratedModel"
    lines = ["from __future__ import annotations", "from typing import Any", "from pydantic import BaseModel", "", f"class {cls}(BaseModel):"]
    for k, v in sample.items():
        fname = re.sub(r"[^A-Za-z0-9_]", "_", str(k)).strip("_") or "field"
        if isinstance(v, bool):
            tname = "bool"
        elif isinstance(v, int):
            tname = "int"
        elif isinstance(v, float):
            tname = "float"
        elif isinstance(v, str):
            tname = "str"
        elif isinstance(v, list):
            tname = "list[Any]"
        elif isinstance(v, dict):
            tname = "dict[str, Any]"
        else:
            tname = "Any | None = None"
        lines.append(f"    {fname}: {tname}")
    code = "\n".join(lines) + "\n"
    ast.parse(code)
    return {"python_code": code, "field_count": len(sample), "ast_valid": True}


@capability_tool({
    "tool_id": "software.testing_debugging.mutation_operator_preview",
    "name": "Python AST Boundary Mutation-Testing Mutant Previewer",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "testing_debugging",
    "description": "Enumerate AST comparison/boolean operator mutants (Eq->NotEq, Lt->LtE, And->Or) in Python code for test suite strength prep.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Jia & Harman Mutation Testing Operator Catalog"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["source"],
        "properties": {"source": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["mutants", "mutant_count"],
        "properties": {"mutants": {"type": "array"}, "mutant_count": {"type": "integer"}},
    },
})
def mutation_operator_preview(source: str) -> dict[str, Any]:
    """Identify candidate mutation-testing operators via Python AST."""
    tree = ast.parse(source)
    cmp_map = {ast.Eq: ("==", "!="), ast.NotEq: ("!=", "=="), ast.Lt: ("<", "<="), ast.Gt: (">", ">=")}
    bool_map = {ast.And: ("and", "or"), ast.Or: ("or", "and")}
    mutants: list[dict[str, Any]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Compare):
            for op in node.ops:
                if type(op) in cmp_map:
                    o, r = cmp_map[type(op)]
                    mutants.append({"line": node.lineno, "original": o, "mutant": r})
        elif isinstance(node, ast.BoolOp) and type(node.op) in bool_map:
            o, r = bool_map[type(node.op)]
            mutants.append({"line": node.lineno, "original": o, "mutant": r})
    return {"mutants": mutants, "mutant_count": len(mutants)}


@capability_tool({
    "tool_id": "software.repository_management.release_tag_gap_audit",
    "name": "SemVer Release Bump vs Conventional Commit Parity Auditor",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "repository_management",
    "description": "Verify proposed SemVer bump (major/minor/patch) satisfies Conventional Commits requirements in included commit headers.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Conventional Commits 1.0 & SemVer Parity Rule"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["commits", "proposed_bump"],
        "properties": {
            "commits": {"type": "array", "minItems": 1, "items": {"type": "string"}},
            "proposed_bump": {"type": "string", "enum": ["major", "minor", "patch"]},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["required_bump", "bump_sufficient"],
        "properties": {"required_bump": {"type": "string"}, "bump_sufficient": {"type": "boolean"}},
    },
})
def release_tag_gap_audit(commits: list[str], proposed_bump: str) -> dict[str, Any]:
    """Audit proposed version bump tier against commit breaking/feature headers."""
    rank = {"patch": 0, "minor": 1, "major": 2}
    req = "patch"
    for c in commits:
        s = c.strip()
        if "BREAKING CHANGE" in s or re.match(r"^[a-z]+(\([^)]+\))?!:", s):
            req = "major"
            break
        if s.startswith("feat:") or s.startswith("feat("):
            req = "minor"
    return {"required_bump": req, "bump_sufficient": rank[proposed_bump] >= rank[req]}


@capability_tool({
    "tool_id": "software.code_intelligence.python_circular_import_lint",
    "name": "Intra-Package Python AST Circular Import Cycle Detector",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "code_intelligence",
    "description": "Parse Python module sources keyed by dotted name via AST and detect circular import cycles.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Python AST Intra-Package Import Graph Cycle Audit"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["modules"],
        "properties": {"modules": {"type": "object", "minProperties": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["has_cycle", "cycle_path"],
        "properties": {"has_cycle": {"type": "boolean"}, "cycle_path": {"type": "array"}},
    },
})
def python_circular_import_lint(modules: dict[str, str]) -> dict[str, Any]:
    """Detect circular import dependencies across dotted Python module sources."""
    if len(modules) < 2:
        raise ValueError("Require at least 2 modules to analyze import cycles.")
    known = set(modules.keys())
    adj: dict[str, list[str]] = {m: [] for m in known}
    for mod, src in modules.items():
        tree = ast.parse(src)
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                for al in n.names:
                    if al.name in known and al.name != mod:
                        adj[mod].append(al.name)
            elif isinstance(n, ast.ImportFrom) and n.module in known and n.module != mod:
                adj[mod].append(n.module)
    color: dict[str, int] = {}
    stack: list[str] = []

    def _dfs(u: str) -> list[str] | None:
        color[u] = 1
        stack.append(u)
        for v in sorted(adj[u]):
            c = color.get(v, 0)
            if c == 1:
                return stack[stack.index(v) :] + [v]
            if c == 0:
                res = _dfs(v)
                if res:
                    return res
        stack.pop()
        color[u] = 2
        return None

    for m in sorted(known):
        if color.get(m, 0) == 0:
            cyc = _dfs(m)
            if cyc:
                return {"has_cycle": True, "cycle_path": cyc}
    return {"has_cycle": False, "cycle_path": []}
