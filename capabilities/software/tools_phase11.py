"""Phase 11 expanded verified capabilities for Software Development."""

from __future__ import annotations

import ast
import builtins
import re
from typing import Any

from core.runtime.engine import capability_tool

_BUILTIN_NAMES = {name for name in dir(builtins) if not name.startswith("_")}


@capability_tool({
    "tool_id": "software.code_intelligence.python_broad_raise_lint",
    "name": "Python AST Broad Exception Raise Linter",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "code_intelligence",
    "description": "Detect Python 'raise Exception(...)' or 'raise BaseException(...)' statements that obscure failure semantics.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Pylint W0719 Broad Exception Raised"],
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
def python_broad_raise_lint(source: str) -> dict[str, Any]:
    """Scan Python AST raise statements for overly broad Exception/BaseException raises."""
    if not source.strip():
        raise ValueError("source must not be blank.")
    tree = ast.parse(source)
    findings: list[dict[str, Any]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Raise) and node.exc is not None:
            exc_name = ""
            if isinstance(node.exc, ast.Call) and isinstance(node.exc.func, ast.Name):
                exc_name = node.exc.func.id
            elif isinstance(node.exc, ast.Name):
                exc_name = node.exc.id
            if exc_name in ("Exception", "BaseException"):
                findings.append({"line": node.lineno, "exception": exc_name})
    return {"findings": findings, "clean": len(findings) == 0}


@capability_tool({
    "tool_id": "software.development_generation.env_var_schema_ts_gen",
    "name": "Typed Env Contract to TypeScript Zod Validation Schema Generator",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "development_generation",
    "description": "Compile typed environment variable specs into a deterministic TypeScript Zod runtime validation schema.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Zod Runtime Environment Configuration Validation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["variables"],
        "properties": {"variables": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["name", "type"]}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["zod_schema", "field_count"],
        "properties": {"zod_schema": {"type": "string"}, "field_count": {"type": "integer"}},
    },
})
def env_var_schema_ts_gen(variables: list[dict[str, Any]]) -> dict[str, Any]:
    """Generate TypeScript Zod object schema validating environment variables."""
    if not variables:
        raise ValueError("variables must not be empty.")
    type_map = {
        "string": "z.string().min(1)",
        "url": "z.string().url()",
        "int": "z.coerce.number().int()",
        "port": "z.coerce.number().int().min(1).max(65535)",
        "bool": "z.coerce.boolean()",
    }
    lines = ["import { z } from 'zod';", "", "export const EnvSchema = z.object({"]
    for item in variables:
        name = re.sub(r"[^A-Za-z0-9_]", "_", str(item["name"]).strip())
        if not name:
            raise ValueError("Variable name must not be blank.")
        z_expr = type_map.get(str(item["type"]).lower(), "z.string()")
        if item.get("optional"):
            z_expr += ".optional()"
        lines.append(f"  {name}: {z_expr},")
    lines.append("});")
    return {"zod_schema": "\n".join(lines), "field_count": len(variables)}


@capability_tool({
    "tool_id": "software.testing_debugging.property_shrink_interval_steps",
    "name": "Property-Based Test Counterexample Binary Shrink Trace Planner",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "testing_debugging",
    "description": "Compute binary-search shrink probe sequence converging from a failing positive integer toward minimal boundary.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Hypothesis / QuickCheck Integer Delta-Debugging Shrinking"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["failing_value", "lower_bound"],
        "properties": {"failing_value": {"type": "integer", "minimum": 1}, "lower_bound": {"type": "integer", "minimum": 0}},
    },
    "output_schema": {
        "type": "object",
        "required": ["candidates", "step_count"],
        "properties": {"candidates": {"type": "array"}, "step_count": {"type": "integer"}},
    },
})
def property_shrink_interval_steps(failing_value: int, lower_bound: int = 0) -> dict[str, Any]:
    """Generate bisection shrink sequence from failing_value down toward lower_bound."""
    if failing_value <= lower_bound:
        raise ValueError("failing_value must exceed lower_bound.")
    hi = failing_value
    lo = lower_bound
    probes: list[int] = []
    while hi - lo > 1:
        mid = (lo + hi) // 2
        probes.append(mid)
        hi = mid
    if lower_bound not in probes:
        probes.append(lower_bound)
    return {"candidates": probes, "step_count": len(probes)}


@capability_tool({
    "tool_id": "software.repository_management.git_diff_stat_totals",
    "name": "Git Unified Diff Per-File Insertion & Deletion Churn Analyzer",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "repository_management",
    "description": "Parse unified git diff text to tally additions, deletions, net line delta, and churn hotspots per file.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Git Unified Diff Patch Accounting"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["diff_text"],
        "properties": {"diff_text": {"type": "string", "minLength": 10}},
    },
    "output_schema": {
        "type": "object",
        "required": ["files_changed", "total_insertions", "total_deletions", "per_file"],
        "properties": {
            "files_changed": {"type": "integer"},
            "total_insertions": {"type": "integer"},
            "total_deletions": {"type": "integer"},
            "per_file": {"type": "array"},
        },
    },
})
def git_diff_stat_totals(diff_text: str) -> dict[str, Any]:
    """Tally per-file line insertions and deletions from unified diff patches."""
    if not diff_text.strip():
        raise ValueError("diff_text must not be blank.")
    files: dict[str, dict[str, int]] = {}
    cur_file: str | None = None
    for line in diff_text.splitlines():
        if line.startswith("+++ b/") or line.startswith("+++ "):
            cur_file = line[6:] if line.startswith("+++ b/") else line[4:].strip()
            files.setdefault(cur_file, {"insertions": 0, "deletions": 0})
        elif cur_file is not None:
            if line.startswith("+") and not line.startswith("+++"):
                files[cur_file]["insertions"] += 1
            elif line.startswith("-") and not line.startswith("---"):
                files[cur_file]["deletions"] += 1
    per_file = [
        {"file": f, "insertions": c["insertions"], "deletions": c["deletions"], "churn": c["insertions"] + c["deletions"]}
        for f, c in sorted(files.items(), key=lambda kv: kv[1]["insertions"] + kv[1]["deletions"], reverse=True)
    ]
    return {
        "files_changed": len(per_file),
        "total_insertions": sum(x["insertions"] for x in per_file),
        "total_deletions": sum(x["deletions"] for x in per_file),
        "per_file": per_file,
    }


@capability_tool({
    "tool_id": "software.code_intelligence.python_shadow_builtin_scan",
    "name": "Python AST Shadowed Builtin Identifier Scanner",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "code_intelligence",
    "description": "Scan Python parameters and local assignments via AST for names shadowing built-in functions/types (list, id, dict, sum).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Pylint W0622 Redefining Built-in Identifier"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["source"],
        "properties": {"source": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["shadows", "clean"],
        "properties": {"shadows": {"type": "array"}, "clean": {"type": "boolean"}},
    },
})
def python_shadow_builtin_scan(source: str) -> dict[str, Any]:
    """Detect Python AST bindings that shadow standard built-in identifiers."""
    if not source.strip():
        raise ValueError("source must not be blank.")
    tree = ast.parse(source)
    shadows: list[dict[str, Any]] = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for arg in list(node.args.args) + list(node.args.kwonlyargs):
                if arg.arg in _BUILTIN_NAMES:
                    shadows.append({"line": node.lineno, "name": arg.arg, "kind": "parameter"})
        elif isinstance(node, ast.Assign):
            for tgt in node.targets:
                if isinstance(tgt, ast.Name) and tgt.id in _BUILTIN_NAMES:
                    shadows.append({"line": node.lineno, "name": tgt.id, "kind": "assignment"})
    return {"shadows": shadows, "clean": len(shadows) == 0}
