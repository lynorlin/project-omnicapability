"""Phase 8 expanded verified capabilities for Software Development."""

from __future__ import annotations

import ast
import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "software.code.python_magic_number_scan",
    "name": "Python AST Hard-Coded Magic Number Constant Scanner",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "code_intelligence",
    "description": "Scan Python function bodies via AST for unnamed numeric constants outside trivial {-1, 0, 1, 2} values.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Martin Clean Code / PLR2004 Magic Value Lint"],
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
def python_magic_number_scan(source: str) -> dict[str, Any]:
    """Identify unnamed non-trivial numeric literals in Python functions."""
    tree = ast.parse(source)
    allowed = {-1, 0, 1, 2, 0.0, 1.0, 2.0}
    findings: list[dict[str, Any]] = []
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for node in ast.walk(fn):
            if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
                if node.value not in allowed:
                    findings.append({"function": fn.name, "line": node.lineno, "value": node.value})
    return {"findings": findings, "clean": len(findings) == 0}


@capability_tool({
    "tool_id": "software.development_generation.openapi_stub_router_gen",
    "name": "AST-Validated FastAPI APIRouter Stub Code Generator",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "development_generation",
    "description": "Generate clean syntactically AST-verified FastAPI APIRouter endpoint stubs from route specs.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["FastAPI APIRouter Scaffold Pattern"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["prefix", "routes"],
        "properties": {
            "prefix": {"type": "string", "minLength": 1},
            "routes": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["method", "path", "name"]}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["python_code", "ast_valid", "route_count"],
        "properties": {"python_code": {"type": "string"}, "ast_valid": {"type": "boolean"}, "route_count": {"type": "integer"}},
    },
})
def openapi_stub_router_gen(prefix: str, routes: list[dict[str, Any]]) -> dict[str, Any]:
    """Generate FastAPI APIRouter source verified via ast.parse."""
    lines = ["from fastapi import APIRouter", "", f"router = APIRouter(prefix={prefix!r})", ""]
    allowed_methods = {"get", "post", "put", "patch", "delete"}
    for rt in routes:
        m = str(rt["method"]).lower()
        if m not in allowed_methods:
            raise ValueError(f"Unsupported HTTP method: {m!r}")
        fn = re.sub(r"[^a-z0-9_]", "_", str(rt["name"]).lower()).strip("_") or "handler"
        p = "/" + str(rt["path"]).lstrip("/")
        lines.extend([
            f"@router.{m}({p!r})",
            f"async def {fn}() -> dict:",
            f'    return {{"endpoint": {fn!r}, "status": "ok"}}',
            "",
        ])
    code = "\n".join(lines)
    ast.parse(code)
    return {"python_code": code, "ast_valid": True, "route_count": len(routes)}


@capability_tool({
    "tool_id": "software.testing_debugging.stacktrace_frame_extract",
    "name": "Python Traceback Stack Frame & Culprit Extractor",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "testing_debugging",
    "description": "Parse Python stack trace strings into ordered (file, line, function) frames and root exception type/message.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Python CPython Traceback Frame Format"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["traceback_text"],
        "properties": {"traceback_text": {"type": "string", "minLength": 15}},
    },
    "output_schema": {
        "type": "object",
        "required": ["frames", "exception_type", "exception_message"],
        "properties": {"frames": {"type": "array"}, "exception_type": {"type": ["string", "null"]}, "exception_message": {"type": "string"}},
    },
})
def stacktrace_frame_extract(traceback_text: str) -> dict[str, Any]:
    """Extract call frames and exception summary from Python tracebacks."""
    frame_re = re.compile(r'File "([^"]+)", line (\d+), in (\S+)')
    frames = [{"file": f, "line": int(ln), "function": fn} for f, ln, fn in frame_re.findall(traceback_text)]
    if not frames:
        raise ValueError("No valid stack frames found in traceback_text.")
    lines = [ln.strip() for ln in traceback_text.strip().splitlines() if ln.strip()]
    last = lines[-1]
    if ":" in last:
        exc_type, exc_msg = [p.strip() for p in last.split(":", 1)]
    else:
        exc_type, exc_msg = last, ""
    return {"frames": frames, "exception_type": exc_type, "exception_message": exc_msg}


@capability_tool({
    "tool_id": "software.repository_management.branch_stale_age_audit",
    "name": "Git Repository Stale & Merged Branch Cleanup Auditor",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "repository_management",
    "description": "Audit repository branches by last commit epoch and merge state to surface safe prune or stale-warning candidates.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Git Branch Hygiene & Stale Cleanup Policy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["branches", "now_epoch", "stale_days"],
        "properties": {
            "branches": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["name", "last_commit_epoch", "merged"]}},
            "now_epoch": {"type": "number", "minimum": 1},
            "stale_days": {"type": "number", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["merged_prune", "stale_unmerged"],
        "properties": {"merged_prune": {"type": "array"}, "stale_unmerged": {"type": "array"}},
    },
})
def branch_stale_age_audit(
    branches: list[dict[str, Any]], now_epoch: float, stale_days: float
) -> dict[str, Any]:
    """Identify already-merged and aging stale Git branches read-only."""
    protected = {"main", "master", "develop"}
    merged_prune: list[str] = []
    stale_unmerged: list[str] = []
    cutoff = stale_days * 86400.0
    for b in branches:
        name = str(b["name"])
        if name in protected:
            continue
        age = max(0.0, now_epoch - float(b["last_commit_epoch"]))
        if b.get("merged"):
            merged_prune.append(name)
        elif age >= cutoff:
            stale_unmerged.append(name)
    return {"merged_prune": sorted(merged_prune), "stale_unmerged": sorted(stale_unmerged)}
