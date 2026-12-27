"""Phase 3 expanded verified capabilities for Software Development."""

from __future__ import annotations

import ast
import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "software.code.python_call_graph",
    "name": "Python Intra-Module AST Call Graph Builder",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "code_intelligence",
    "description": "Construct a deterministic intra-module caller->callee call graph over Python functions via AST.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Python AST Static Call Graph Extraction"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["source"],
        "properties": {"source": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["functions", "edges", "entry_candidates", "leaf_functions"],
        "properties": {
            "functions": {"type": "array", "items": {"type": "string"}},
            "edges": {"type": "object"},
            "entry_candidates": {"type": "array", "items": {"type": "string"}},
            "leaf_functions": {"type": "array", "items": {"type": "string"}},
        },
    },
})
def python_call_graph(source: str) -> dict[str, Any]:
    """Extract defined function caller->callee adjacency edges."""
    tree = ast.parse(source)
    defined = [n.name for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    defined_set = set(defined)
    edges: dict[str, list[str]] = {}
    called_internal: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            callees: set[str] = set()
            for child in ast.walk(node):
                if isinstance(child, ast.Call):
                    if isinstance(child.func, ast.Name) and child.func.id in defined_set:
                        callees.add(child.func.id)
                    elif isinstance(child.func, ast.Attribute) and child.func.attr in defined_set:
                        callees.add(child.func.attr)
            ordered = sorted(callees)
            edges[node.name] = ordered
            called_internal.update(ordered)
    entries = sorted(f for f in defined_set if f not in called_internal)
    leaves = sorted(f for f, cs in edges.items() if not cs)
    return {"functions": sorted(defined_set), "edges": edges, "entry_candidates": entries, "leaf_functions": leaves}


@capability_tool({
    "tool_id": "software.code.python_security_sinks",
    "name": "Python AST Unsafe Execution & Deserialization Scanner",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "testing_debugging",
    "description": "Inspect Python AST calls for dangerous sinks (eval, exec, pickle.loads, unsafe yaml.load, shell=True).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Bandit-Style Python AST Security Sinks"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["source"],
        "properties": {"source": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["finding_count", "findings", "clean"],
        "properties": {"finding_count": {"type": "integer"}, "findings": {"type": "array"}, "clean": {"type": "boolean"}},
    },
})
def python_security_sinks(source: str) -> dict[str, Any]:
    """Scan Python source AST for unsafe dynamic execution and deserialization sinks."""
    tree = ast.parse(source)
    findings: list[dict[str, Any]] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        name = ""
        if isinstance(node.func, ast.Name):
            name = node.func.id
        elif isinstance(node.func, ast.Attribute):
            mod = getattr(node.func.value, "id", "")
            name = f"{mod}.{node.func.attr}" if mod else node.func.attr
        if name in {"eval", "exec", "pickle.loads", "pickle.load", "marshal.loads"}:
            findings.append({"line": node.lineno, "sink": name, "severity": "high"})
        elif name == "yaml.load":
            has_safe_loader = any(kw.arg == "Loader" for kw in node.keywords)
            if not has_safe_loader:
                findings.append({"line": node.lineno, "sink": "yaml.load_without_Loader", "severity": "high"})
        elif name.startswith("subprocess."):
            for kw in node.keywords:
                if kw.arg == "shell" and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                    findings.append({"line": node.lineno, "sink": f"{name}(shell=True)", "severity": "high"})
    return {"finding_count": len(findings), "findings": findings, "clean": len(findings) == 0}


@capability_tool({
    "tool_id": "software.repo.gitignore_coverage_audit",
    "name": "Repository .gitignore Hygiene & Secret Exclusion Auditor",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "repository_management",
    "description": "Verify .gitignore content covers essential build, database, cache, and credential patterns cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["GitHub Recommended .gitignore Hygiene"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["gitignore_text"],
        "properties": {"gitignore_text": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["covered", "missing_recommended", "hygiene_score_pct"],
        "properties": {"covered": {"type": "array"}, "missing_recommended": {"type": "array"}, "hygiene_score_pct": {"type": "number"}},
    },
})
def gitignore_coverage_audit(gitignore_text: str) -> dict[str, Any]:
    """Audit .gitignore patterns against essential repository exclusions."""
    lines = {l.strip() for l in gitignore_text.splitlines() if l.strip() and not l.strip().startswith("#")}
    recommended = ["__pycache__/", "*.py[cod]", ".env", "*.key", "*.pem", "*.db", "dist/", "build/"]
    covered = [p for p in recommended if p in lines or p.rstrip("/") in lines]
    missing = [p for p in recommended if p not in covered]
    score = (len(covered) / len(recommended)) * 100.0
    return {"covered": covered, "missing_recommended": missing, "hygiene_score_pct": round(score, 2)}


@capability_tool({
    "tool_id": "software.test.junit_xml_parse",
    "name": "JUnit XML CI Test Report Summarizer",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "testing_debugging",
    "description": "Parse standard JUnit XML suite results into pass/fail/error/skip counts, total time, and failing testcase IDs.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["JUnit XML CI Telemetry Format"],
    "dependencies": ["lxml"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["xml_text"],
        "properties": {"xml_text": {"type": "string", "minLength": 10}},
    },
    "output_schema": {
        "type": "object",
        "required": ["total_tests", "failures", "errors", "skipped", "failed_cases"],
        "properties": {
            "total_tests": {"type": "integer"},
            "failures": {"type": "integer"},
            "errors": {"type": "integer"},
            "skipped": {"type": "integer"},
            "failed_cases": {"type": "array", "items": {"type": "string"}},
        },
    },
})
def junit_xml_parse(xml_text: str) -> dict[str, Any]:
    """Parse JUnit XML test execution results via lxml."""
    from lxml import etree

    root = etree.fromstring(xml_text.encode("utf-8"))
    cases = root.xpath(".//testcase")
    if not cases:
        raise ValueError("No <testcase> entries found in JUnit XML.")
    failures = 0
    errors = 0
    skipped = 0
    failed_names: list[str] = []
    for tc in cases:
        name = tc.attrib.get("name", "unknown")
        if tc.xpath("./failure"):
            failures += 1
            failed_names.append(name)
        elif tc.xpath("./error"):
            errors += 1
            failed_names.append(name)
        elif tc.xpath("./skipped"):
            skipped += 1
    return {
        "total_tests": len(cases),
        "failures": failures,
        "errors": errors,
        "skipped": skipped,
        "failed_cases": failed_names,
    }


@capability_tool({
    "tool_id": "software.code.env_contract_diff",
    "name": "Source Env-Var Usage vs .env.example Contract Auditor",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "development_generation",
    "description": "Scan Python/JS source code for os.environ/process.env lookups and compare against documented .env.example keys.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["12-Factor Environment Configuration Contract"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["source", "env_example_text"],
        "properties": {"source": {"type": "string", "minLength": 1}, "env_example_text": {"type": "string"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["referenced_keys", "undocumented_in_example", "unused_in_code"],
        "properties": {
            "referenced_keys": {"type": "array", "items": {"type": "string"}},
            "undocumented_in_example": {"type": "array", "items": {"type": "string"}},
            "unused_in_code": {"type": "array", "items": {"type": "string"}},
        },
    },
})
def env_contract_diff(source: str, env_example_text: str) -> dict[str, Any]:
    """Cross-check environment variables read in code against .env.example."""
    code_keys = set(re.findall(r"(?:os\.environ(?:\.get)?\[?\"|os\.getenv\(\s*\"|process\.env\.)([A-Z][A-Z0-9_]+)", source))
    example_keys = set(re.findall(r"^\s*([A-Z][A-Z0-9_]+)\s*=", env_example_text, re.MULTILINE))
    return {
        "referenced_keys": sorted(code_keys),
        "undocumented_in_example": sorted(code_keys - example_keys),
        "unused_in_code": sorted(example_keys - code_keys),
    }
