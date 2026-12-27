"""Software Development department capabilities (real AST, graph, diff, and semver tools)."""

from __future__ import annotations

import ast
import difflib
import hashlib
import re
from collections import defaultdict
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "software.code.ast_symbols",
    "name": "Python AST Symbol Extractor",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "code_intelligence",
    "description": "Parse Python source code into an AST and extract classes, functions, methods, arguments, decorators, and line ranges.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Python ast module"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["source"],
        "properties": {"source": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["classes", "functions", "imports", "line_count"],
        "properties": {
            "classes": {"type": "array"},
            "functions": {"type": "array"},
            "imports": {"type": "array"},
            "line_count": {"type": "integer"},
        },
    },
})
def ast_symbols(source: str) -> dict[str, Any]:
    tree = ast.parse(source)
    classes: list[dict[str, Any]] = []
    functions: list[dict[str, Any]] = []
    imports: list[str] = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name)
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            for alias in node.names:
                imports.append(f"{mod}.{alias.name}" if mod else alias.name)

    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            methods = [
                n.name for n in node.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
            ]
            classes.append({
                "name": node.name,
                "lineno": node.lineno,
                "end_lineno": getattr(node, "end_lineno", node.lineno),
                "methods": methods,
                "docstring": ast.get_docstring(node) or "",
            })
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            functions.append({
                "name": node.name,
                "async": isinstance(node, ast.AsyncFunctionDef),
                "args": [a.arg for a in node.args.args],
                "lineno": node.lineno,
                "end_lineno": getattr(node, "end_lineno", node.lineno),
                "docstring": ast.get_docstring(node) or "",
            })
    return {
        "classes": classes,
        "functions": functions,
        "imports": sorted(set(imports)),
        "line_count": len(source.splitlines()),
    }


@capability_tool({
    "tool_id": "software.code.cyclomatic_complexity",
    "name": "Cyclomatic Complexity Analyzer",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "code_intelligence",
    "description": "Calculate McCabe cyclomatic complexity per Python function using AST control-flow branch traversal.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["McCabe 1976", "Python ast"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["source"],
        "properties": {"source": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["functions", "average_complexity", "max_complexity"],
        "properties": {
            "functions": {"type": "array"},
            "average_complexity": {"type": "number"},
            "max_complexity": {"type": "integer"},
        },
    },
})
def cyclomatic_complexity(source: str) -> dict[str, Any]:
    tree = ast.parse(source)
    branch_nodes = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler, ast.With, ast.AsyncWith, ast.IfExp)
    results: list[dict[str, Any]] = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            score = 1
            for sub in ast.walk(node):
                if isinstance(sub, branch_nodes):
                    score += 1
                elif isinstance(sub, ast.BoolOp):
                    score += max(0, len(sub.values) - 1)
                elif isinstance(sub, ast.comprehension):
                    score += 1 + len(sub.ifs)
            results.append({"name": node.name, "lineno": node.lineno, "complexity": score})
    avg = round(sum(r["complexity"] for r in results) / len(results), 3) if results else 0.0
    mx = max((r["complexity"] for r in results), default=0)
    return {"functions": results, "average_complexity": avg, "max_complexity": mx}


@capability_tool({
    "tool_id": "software.code.unused_imports",
    "name": "Unused Import Detector",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "code_intelligence",
    "description": "Analyze Python AST import bindings against referenced identifiers to detect unused imports.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Python ast"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["source"],
        "properties": {"source": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["unused_imports", "total_imports"],
        "properties": {
            "unused_imports": {"type": "array"},
            "total_imports": {"type": "integer"},
        },
    },
})
def unused_imports(source: str) -> dict[str, Any]:
    tree = ast.parse(source)
    imported: list[dict[str, Any]] = []
    used_names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                bound = alias.asname or alias.name.split(".")[0]
                imported.append({"bound_name": bound, "module": alias.name, "lineno": node.lineno})
        elif isinstance(node, ast.ImportFrom):
            for alias in node.names:
                if alias.name == "*":
                    continue
                bound = alias.asname or alias.name
                imported.append({"bound_name": bound, "module": node.module or "", "lineno": node.lineno})
        elif isinstance(node, ast.Name):
            used_names.add(node.id)
        elif isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            used_names.add(node.value.id)

    unused = [item for item in imported if item["bound_name"] not in used_names]
    return {"unused_imports": unused, "total_imports": len(imported)}


@capability_tool({
    "tool_id": "software.code.dependency_graph",
    "name": "Module Dependency & Cycle Analyzer",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "code_intelligence",
    "description": "Construct an internal import dependency graph across named Python files and detect circular dependency cycles.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Graph DFS cycle detection"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["files"],
        "properties": {
            "files": {"type": "object", "minProperties": 1, "additionalProperties": {"type": "string"}}
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["edges", "cycles"],
        "properties": {"edges": {"type": "object"}, "cycles": {"type": "array"}},
    },
})
def dependency_graph(files: dict[str, str]) -> dict[str, Any]:
    known_mods = set(files.keys())
    edges: dict[str, list[str]] = {m: [] for m in known_mods}
    for mod, src in files.items():
        tree = ast.parse(src)
        deps: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    if a.name in known_mods:
                        deps.add(a.name)
            elif isinstance(node, ast.ImportFrom) and node.module in known_mods:
                deps.add(node.module)
        edges[mod] = sorted(deps)

    cycles: list[list[str]] = []
    state: dict[str, int] = {}
    stack: list[str] = []

    def dfs(u: str) -> None:
        state[u] = 1
        stack.append(u)
        for v in edges.get(u, []):
            if state.get(v, 0) == 0:
                dfs(v)
            elif state.get(v) == 1 and v in stack:
                idx = stack.index(v)
                cycles.append(stack[idx:] + [v])
        stack.pop()
        state[u] = 2

    for mod in sorted(known_mods):
        if state.get(mod, 0) == 0:
            dfs(mod)
    return {"edges": edges, "cycles": cycles}


@capability_tool({
    "tool_id": "software.code.duplicate_blocks",
    "name": "Duplicate Code Block Detector",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "code_intelligence",
    "description": "Detect repeated normalized line blocks across source files using sliding-window SHA-256 hashing.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Rolling window block hashing"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["files"],
        "properties": {
            "files": {"type": "object", "minProperties": 1, "additionalProperties": {"type": "string"}},
            "window_lines": {"type": "integer", "minimum": 2, "maximum": 30},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["duplicates", "duplicate_count"],
        "properties": {"duplicates": {"type": "array"}, "duplicate_count": {"type": "integer"}},
    },
})
def duplicate_blocks(files: dict[str, str], window_lines: int = 4) -> dict[str, Any]:
    buckets: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for fname, text in files.items():
        norm_lines = [ln.strip() for ln in text.splitlines() if ln.strip() and not ln.strip().startswith("#")]
        if len(norm_lines) < window_lines:
            continue
        for i in range(len(norm_lines) - window_lines + 1):
            block = "\n".join(norm_lines[i : i + window_lines])
            digest = hashlib.sha256(block.encode("utf-8")).hexdigest()[:16]
            buckets[digest].append({"file": fname, "start_index": i + 1, "preview": norm_lines[i]})
    dups = [{"hash": h, "occurrences": occ} for h, occ in buckets.items() if len(occ) > 1]
    return {"duplicates": dups, "duplicate_count": len(dups)}


@capability_tool({
    "tool_id": "software.repo.semver_bump",
    "name": "Conventional Commit SemVer Calculator",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "repository_management",
    "description": "Determine the next Semantic Version bump (major, minor, patch) from Conventional Commit messages.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SemVer 2.0.0", "Conventional Commits 1.0.0"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["current_version", "commits"],
        "properties": {
            "current_version": {"type": "string", "pattern": r"^\d+\.\d+\.\d+$"},
            "commits": {"type": "array", "items": {"type": "string"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["next_version", "bump_type"],
        "properties": {"next_version": {"type": "string"}, "bump_type": {"type": "string"}},
    },
})
def semver_bump(current_version: str, commits: list[str]) -> dict[str, Any]:
    major, minor, patch = [int(x) for x in current_version.split(".")]
    bump = "none"
    for msg in commits:
        if "BREAKING CHANGE" in msg or re.match(r"^[a-z]+(\([^)]+\))?!:", msg):
            bump = "major"
            break
        if re.match(r"^feat(\([^)]+\))?:", msg):
            bump = "minor"
        elif bump == "none" and re.match(r"^(fix|perf|refactor)(\([^)]+\))?:", msg):
            bump = "patch"
    if bump == "major":
        major, minor, patch = major + 1, 0, 0
    elif bump == "minor":
        minor, patch = minor + 1, 0
    elif bump == "patch":
        patch += 1
    return {"next_version": f"{major}.{minor}.{patch}", "bump_type": bump}


@capability_tool({
    "tool_id": "software.repo.changelog_generate",
    "name": "Structured Changelog Generator",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "repository_management",
    "description": "Group commit messages by Conventional Commit category into a release Markdown changelog.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Keep a Changelog", "Conventional Commits"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["version", "commits"],
        "properties": {
            "version": {"type": "string", "minLength": 1},
            "commits": {"type": "array", "items": {"type": "string"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["markdown", "sections"],
        "properties": {"markdown": {"type": "string"}, "sections": {"type": "object"}},
    },
})
def changelog_generate(version: str, commits: list[str]) -> dict[str, Any]:
    sections: dict[str, list[str]] = {"Added": [], "Fixed": [], "Changed": [], "Other": []}
    for c in commits:
        clean = c.strip()
        if clean.startswith("feat"):
            sections["Added"].append(clean)
        elif clean.startswith("fix"):
            sections["Fixed"].append(clean)
        elif clean.startswith(("refactor", "perf", "chore", "docs")):
            sections["Changed"].append(clean)
        else:
            sections["Other"].append(clean)
    lines = [f"## [{version}]"]
    for heading, items in sections.items():
        if items:
            lines.append(f"\n### {heading}")
            lines.extend(f"- {item}" for item in items)
    return {"markdown": "\n".join(lines), "sections": sections}


@capability_tool({
    "tool_id": "software.test.unified_diff",
    "name": "Unified Diff & Churn Analyzer",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "testing_debugging",
    "description": "Compute unified diff patch and exact line addition/deletion churn metrics between two text versions.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Python difflib"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["before", "after"],
        "properties": {
            "before": {"type": "string"},
            "after": {"type": "string"},
            "filename": {"type": "string"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["diff", "added_lines", "removed_lines"],
        "properties": {
            "diff": {"type": "string"},
            "added_lines": {"type": "integer"},
            "removed_lines": {"type": "integer"},
        },
    },
})
def unified_diff(before: str, after: str, filename: str = "file.txt") -> dict[str, Any]:
    diff_lines = list(
        difflib.unified_diff(
            before.splitlines(),
            after.splitlines(),
            fromfile=f"a/{filename}",
            tofile=f"b/{filename}",
            lineterm="",
        )
    )
    added = sum(1 for ln in diff_lines if ln.startswith("+") and not ln.startswith("+++"))
    removed = sum(1 for ln in diff_lines if ln.startswith("-") and not ln.startswith("---"))
    return {"diff": "\n".join(diff_lines), "added_lines": added, "removed_lines": removed}
