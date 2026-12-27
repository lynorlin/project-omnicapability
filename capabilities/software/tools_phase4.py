"""Phase 4 expanded verified capabilities for Software Development."""

from __future__ import annotations

import ast
import re
from collections import defaultdict
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "software.code.python_type_coverage",
    "name": "Python Static Type-Annotation Coverage Auditor",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "code_intelligence",
    "description": "Compute function parameter & return annotation coverage percentages across Python source via AST.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["PEP 484 Static Type Annotation Coverage"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["source"],
        "properties": {"source": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["function_count", "typed_return_pct", "typed_param_pct"],
        "properties": {"function_count": {"type": "integer"}, "typed_return_pct": {"type": "number"}, "typed_param_pct": {"type": "number"}},
    },
})
def python_type_coverage(source: str) -> dict[str, Any]:
    """Measure Python AST parameter and return type hint coverage."""
    tree = ast.parse(source)
    funcs = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    if not funcs:
        raise ValueError("No functions found to measure type coverage.")
    ret_typed = sum(1 for f in funcs if f.returns is not None)
    tot_params = 0
    typed_params = 0
    for f in funcs:
        for arg in list(f.args.posonlyargs) + list(f.args.args) + list(f.args.kwonlyargs):
            if arg.arg in ("self", "cls"):
                continue
            tot_params += 1
            if arg.annotation is not None:
                typed_params += 1
    return {
        "function_count": len(funcs),
        "typed_return_pct": round((ret_typed / len(funcs)) * 100.0, 2),
        "typed_param_pct": round((typed_params / max(1, tot_params)) * 100.0, 2),
    }


@capability_tool({
    "tool_id": "software.repo.conventional_changelog_group",
    "name": "Conventional Commit Categorizer & Release Notes Formatter",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "repository_management",
    "description": "Group commit subjects by Conventional Commit prefixes (feat, fix, perf, docs, refactor) into Markdown release notes.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Keep a Changelog & Conventional Commits"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["commits"],
        "properties": {"commits": {"type": "array", "minItems": 1, "items": {"type": "string"}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["sections", "markdown"],
        "properties": {"sections": {"type": "object"}, "markdown": {"type": "string"}},
    },
})
def conventional_changelog_group(commits: list[str]) -> dict[str, Any]:
    """Bucket commits into release note Markdown sections."""
    groups: dict[str, list[str]] = defaultdict(list)
    for c in commits:
        m = re.match(r"^(feat|fix|perf|docs|refactor|chore|test)(?:\([^)]+\))?!?:\s*(.+)$", c.strip())
        if m:
            groups[m.group(1)].append(m.group(2).strip())
        else:
            groups["other"].append(c.strip())
    labels = {"feat": "Features", "fix": "Fixes", "perf": "Performance", "docs": "Documentation", "refactor": "Refactors", "test": "Tests", "chore": "Chores", "other": "Other"}
    md_lines = []
    for key in ("feat", "fix", "perf", "docs", "refactor", "test", "chore", "other"):
        if key in groups:
            md_lines.append(f"### {labels[key]}")
            for msg in groups[key]:
                md_lines.append(f"- {msg}")
    return {"sections": dict(groups), "markdown": "\n".join(md_lines)}
