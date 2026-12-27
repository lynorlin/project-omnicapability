"""Phase 5 expanded verified capabilities for Software Development."""

from __future__ import annotations

import ast
import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "software.code.python_unused_args",
    "name": "Python AST Unused Function Parameter Detector",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "code_intelligence",
    "description": "Detect declared parameters in Python functions that are never referenced in the function body cleanly via AST.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Static Dead-Parameter AST Linting"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["source"],
        "properties": {"source": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["unused_by_function", "clean"],
        "properties": {"unused_by_function": {"type": "object"}, "clean": {"type": "boolean"}},
    },
})
def python_unused_args(source: str) -> dict[str, Any]:
    """Identify declared parameters never loaded inside each Python function."""
    tree = ast.parse(source)
    unused_map: dict[str, list[str]] = {}
    for fn in ast.walk(tree):
        if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            declared = [
                a.arg for a in (list(fn.args.posonlyargs) + list(fn.args.args) + list(fn.args.kwonlyargs))
                if a.arg not in ("self", "cls") and not a.arg.startswith("_")
            ]
            used = {n.id for n in ast.walk(fn) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
            dead = sorted(p for p in declared if p not in used)
            if dead:
                unused_map[fn.name] = dead
    return {"unused_by_function": unused_map, "clean": len(unused_map) == 0}


@capability_tool({
    "tool_id": "software.deps.semver_conflict_check",
    "name": "Multi-Service SemVer Dependency Constraint Resolver",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "testing_debugging",
    "description": "Compare package min/max major.minor.patch requirements across services to find conflicting unsatisfiable pins.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Dependency Constraint Intersection Resolution"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["constraints"],
        "properties": {
            "constraints": {
                "type": "array",
                "minItems": 2,
                "items": {"type": "object", "required": ["package", "min_version", "max_version"]},
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["conflicts", "resolvable"],
        "properties": {"conflicts": {"type": "array"}, "resolvable": {"type": "boolean"}},
    },
})
def semver_conflict_check(constraints: list[dict[str, Any]]) -> dict[str, Any]:
    """Detect disjoint SemVer version intervals across shared packages."""
    def _tup(v: str) -> tuple[int, int, int]:
        parts = [int(p) for p in v.strip().lstrip("v").split(".")[:3]]
        while len(parts) < 3:
            parts.append(0)
        return parts[0], parts[1], parts[2]

    bounds: dict[str, tuple[tuple[int, int, int], tuple[int, int, int]]] = {}
    for c in constraints:
        pkg = str(c["package"]).lower()
        lo, hi = _tup(c["min_version"]), _tup(c["max_version"])
        if pkg not in bounds:
            bounds[pkg] = (lo, hi)
        else:
            prev_lo, prev_hi = bounds[pkg]
            bounds[pkg] = (max(prev_lo, lo), min(prev_hi, hi))
    conflicts = [
        {"package": pkg, "min_required": ".".join(map(str, lo)), "max_allowed": ".".join(map(str, hi))}
        for pkg, (lo, hi) in sorted(bounds.items())
        if lo > hi
    ]
    return {"conflicts": conflicts, "resolvable": len(conflicts) == 0}


@capability_tool({
    "tool_id": "software.git.commit_conventional_lint",
    "name": "Conventional Commits 1.0 Subject Line Linter",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "repository_management",
    "description": "Validate Git commit header subjects against Conventional Commits 1.0 types and 72-char length guideline.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Conventional Commits 1.0.0 Specification"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["subjects"],
        "properties": {"subjects": {"type": "array", "minItems": 1, "items": {"type": "string"}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["invalid_subjects", "all_valid"],
        "properties": {"invalid_subjects": {"type": "array"}, "all_valid": {"type": "boolean"}},
    },
})
def commit_conventional_lint(subjects: list[str]) -> dict[str, Any]:
    """Validate commit subject lines cleanly."""
    pat = re.compile(r"^(feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert)(?:\([a-zA-Z0-9_.-]+\))?!?: .+$")
    bad = [s for s in subjects if not pat.match(s.strip()) or len(s.strip()) > 72]
    return {"invalid_subjects": bad, "all_valid": len(bad) == 0}
