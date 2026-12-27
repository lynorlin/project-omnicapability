"""Phase 7 expanded verified capabilities for Software Development."""

from __future__ import annotations

import ast
import fnmatch
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "software.code.python_nesting_depth_audit",
    "name": "Python AST Control-Flow Max Nesting Depth Auditor",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "code_intelligence",
    "description": "Compute maximum control-flow nesting depth (if/for/while/try/with) per Python function via AST.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["AST Control-Flow Nesting Complexity Thresholds"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["source"],
        "properties": {
            "source": {"type": "string", "minLength": 5},
            "max_allowed": {"type": "integer", "minimum": 1, "maximum": 20},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["depths_by_function", "violations", "clean"],
        "properties": {"depths_by_function": {"type": "object"}, "violations": {"type": "array"}, "clean": {"type": "boolean"}},
    },
})
def python_nesting_depth_audit(source: str, max_allowed: int = 4) -> dict[str, Any]:
    """Compute AST block nesting depth for each Python function."""
    branch_nodes = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.Try, ast.With, ast.AsyncWith)
    tree = ast.parse(source)

    def _depth(node: ast.AST, cur: int) -> int:
        best = cur
        for ch in ast.iter_child_nodes(node):
            if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                continue
            nxt = cur + 1 if isinstance(ch, branch_nodes) else cur
            best = max(best, _depth(ch, nxt))
        return best

    depths: dict[str, int] = {}
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            depths[n.name] = _depth(n, 0)
    violations = [{"function": k, "depth": v} for k, v in sorted(depths.items()) if v > max_allowed]
    return {"depths_by_function": depths, "violations": violations, "clean": len(violations) == 0}


@capability_tool({
    "tool_id": "software.test.pytest_junit_flaky_rate",
    "name": "Multi-Run CI Test Flakiness & Reliability Scorer",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "testing_debugging",
    "description": "Aggregate historical pass/fail test outcome runs to flag flaky tests (both pass and fail seen) and compute pass rate.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["CI Flaky Test Entropy & Mixed-Outcome Analysis"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["test_runs"],
        "properties": {"test_runs": {"type": "object"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["flaky_tests", "always_failing", "overall_pass_rate_pct"],
        "properties": {"flaky_tests": {"type": "array"}, "always_failing": {"type": "array"}, "overall_pass_rate_pct": {"type": "number"}},
    },
})
def pytest_junit_flaky_rate(test_runs: dict[str, list[bool]]) -> dict[str, Any]:
    """Identify flaky and persistently failing tests across run vectors."""
    if not test_runs:
        raise ValueError("test_runs mapping must not be empty.")
    flaky: list[str] = []
    always_fail: list[str] = []
    tot_cases = passed_cases = 0
    for name, outcomes in sorted(test_runs.items()):
        if not outcomes:
            continue
        tot_cases += len(outcomes)
        p_cnt = sum(1 for o in outcomes if bool(o))
        passed_cases += p_cnt
        if 0 < p_cnt < len(outcomes):
            flaky.append(name)
        elif p_cnt == 0:
            always_fail.append(name)
    if tot_cases == 0:
        raise ValueError("At least one test outcome boolean is required.")
    return {
        "flaky_tests": flaky,
        "always_failing": always_fail,
        "overall_pass_rate_pct": round((passed_cases / tot_cases) * 100.0, 2),
    }


@capability_tool({
    "tool_id": "software.repo.codeowners_route_match",
    "name": "GitHub CODEOWNERS Last-Match Ownership Resolver",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "repository_management",
    "description": "Resolve responsible @owner teams for modified repository file paths using CODEOWNERS last-matching-pattern semantics.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["GitHub CODEOWNERS Last-Match Precedence Spec"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["codeowners_text", "paths"],
        "properties": {
            "codeowners_text": {"type": "string", "minLength": 3},
            "paths": {"type": "array", "minItems": 1, "items": {"type": "string"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["owners_by_path", "unowned_paths"],
        "properties": {"owners_by_path": {"type": "object"}, "unowned_paths": {"type": "array"}},
    },
})
def codeowners_route_match(codeowners_text: str, paths: list[str]) -> dict[str, Any]:
    """Match file paths against CODEOWNERS rules with last-match precedence."""
    rules: list[tuple[str, list[str]]] = []
    for raw in codeowners_text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) >= 2:
            rules.append((parts[0].lstrip("/"), parts[1:]))
    if not rules:
        raise ValueError("No valid CODEOWNERS rules parsed.")
    by_path: dict[str, list[str]] = {}
    unowned: list[str] = []
    for p in paths:
        norm = p.strip().lstrip("./")
        matched: list[str] = []
        for pat, owners in rules:
            target = pat[:-1] + "*" if pat.endswith("/") else pat
            if fnmatch.fnmatch(norm, target) or fnmatch.fnmatch(norm, f"*/{target}") or norm.startswith(pat):
                matched = owners
        by_path[norm] = matched
        if not matched:
            unowned.append(norm)
    return {"owners_by_path": by_path, "unowned_paths": unowned}


@capability_tool({
    "tool_id": "software.deps.license_allowlist_gate",
    "name": "SPDX Dependency License Policy Allow/Deny Gate",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "repository_management",
    "description": "Audit package-to-SPDX license inventories against an explicit organizational allowlist and flag unknown or denied licenses.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SPDX Open-Source Dependency Compliance Policy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["packages", "allowed_licenses"],
        "properties": {
            "packages": {"type": "object"},
            "allowed_licenses": {"type": "array", "minItems": 1, "items": {"type": "string"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["violations", "compliant"],
        "properties": {"violations": {"type": "array"}, "compliant": {"type": "boolean"}},
    },
})
def license_allowlist_gate(packages: dict[str, str], allowed_licenses: list[str]) -> dict[str, Any]:
    """Validate project dependency SPDX licenses against allowlist policy."""
    if not packages:
        raise ValueError("packages inventory must not be empty.")
    allowed = {x.upper() for x in allowed_licenses}
    viols = [{"package": k, "license": v} for k, v in sorted(packages.items()) if str(v).upper() not in allowed]
    return {"violations": viols, "compliant": len(viols) == 0}
