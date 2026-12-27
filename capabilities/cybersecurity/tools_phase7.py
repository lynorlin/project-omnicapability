"""Phase 7 expanded verified capabilities for Cybersecurity & Diagnostics."""

from __future__ import annotations

import ast
import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "cybersecurity.policy.hsts_header_audit",
    "name": "HTTP Strict-Transport-Security (HSTS) Policy Auditor",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "policy_config",
    "description": "Parse Strict-Transport-Security header for max-age >= 31536000 (1yr), includeSubDomains, and preload readiness.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RFC 6797 & hstspreload.org Hardening Baseline"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["header_value"],
        "properties": {"header_value": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["max_age_seconds", "include_subdomains", "preload", "meets_1yr_baseline"],
        "properties": {
            "max_age_seconds": {"type": "integer"},
            "include_subdomains": {"type": "boolean"},
            "preload": {"type": "boolean"},
            "meets_1yr_baseline": {"type": "boolean"},
        },
    },
})
def hsts_header_audit(header_value: str) -> dict[str, Any]:
    """Audit Strict-Transport-Security response header directives cleanly."""
    m = re.search(r"max-age\s*=\s*(\d+)", header_value, re.IGNORECASE)
    if not m:
        raise ValueError("HSTS header missing valid max-age directive.")
    age = int(m.group(1))
    low = header_value.lower()
    sub = "includesubdomains" in low
    pre = "preload" in low
    return {
        "max_age_seconds": age,
        "include_subdomains": sub,
        "preload": pre,
        "meets_1yr_baseline": age >= 31536000 and sub,
    }


@capability_tool({
    "tool_id": "cybersecurity.static.sql_concat_sink_scan",
    "name": "Python AST Unparameterized SQL String-Format execute() Scanner",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "static_secrets",
    "description": "Detect Python .execute(f'...') / .execute('...' + var) dynamic SQL string formatting patterns via AST.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["OWASP SQL Injection Parameterization AST Rule (B608)"],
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
def sql_concat_sink_scan(source: str) -> dict[str, Any]:
    """Flag unparameterized SQL execute() string interpolations in Python AST."""
    tree = ast.parse(source)
    sql_kw = re.compile(r"\b(SELECT|INSERT|UPDATE|DELETE|DROP)\b", re.IGNORECASE)
    findings = []
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr in ("execute", "executemany")
            and node.args
        ):
            arg0 = node.args[0]
            if isinstance(arg0, (ast.JoinedStr, ast.BinOp)):
                src_seg = ast.get_source_segment(source, arg0) or ""
                if sql_kw.search(src_seg):
                    findings.append({"line": node.lineno, "call": node.func.attr})
    return {"findings": findings, "clean": len(findings) == 0}


@capability_tool({
    "tool_id": "cybersecurity.integrity.chmod_umask_risk_eval",
    "name": "POSIX File Permission Octal Mode Security Classifier",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "integrity_logs",
    "description": "Audit octal POSIX permission bits (e.g. '0644', '0777', '0600') against asset sensitivity (public vs secret_key).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["CIS Unix File Permission Bit Hardening"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["octal_mode", "sensitivity"],
        "properties": {
            "octal_mode": {"type": "string", "minLength": 3},
            "sensitivity": {"type": "string", "enum": ["secret_key", "config", "public"]},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["world_writable", "world_readable", "compliant"],
        "properties": {"world_writable": {"type": "boolean"}, "world_readable": {"type": "boolean"}, "compliant": {"type": "boolean"}},
    },
})
def chmod_umask_risk_eval(octal_mode: str, sensitivity: str) -> dict[str, Any]:
    """Evaluate octal POSIX permission bits safely against file sensitivity."""
    clean = octal_mode.strip().lstrip("0o") or "0"
    if not re.fullmatch(r"[0-7]{3,4}", clean):
        raise ValueError(f"Invalid octal permission mode: {octal_mode!r}")
    val = int(clean, 8)
    ww = bool(val & 0o002)
    wr = bool(val & 0o004)
    gw = bool(val & 0o020)
    gr = bool(val & 0o040)
    if sensitivity == "secret_key":
        ok = not (ww or wr or gw or gr)
    elif sensitivity == "config":
        ok = not (ww or gw)
    else:
        ok = not ww
    return {"world_writable": ww, "world_readable": wr, "compliant": ok}


@capability_tool({
    "tool_id": "cybersecurity.policy.cors_wildcard_cred_check",
    "name": "CORS Origin Wildcard + Credentials Misconfiguration Checker",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "policy_config",
    "description": "Audit HTTP CORS origin allowlists combined with Allow-Credentials for '*' or 'null' origin vulnerabilities.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["OWASP HTML5 CORS Misconfiguration Cheat Sheet"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["allowed_origins", "allow_credentials"],
        "properties": {"allowed_origins": {"type": "array", "minItems": 1, "items": {"type": "string"}}, "allow_credentials": {"type": "boolean"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["issues", "secure"],
        "properties": {"issues": {"type": "array"}, "secure": {"type": "boolean"}},
    },
})
def cors_wildcard_cred_check(allowed_origins: list[str], allow_credentials: bool) -> dict[str, Any]:
    """Audit CORS allow_origins configuration cleanly."""
    issues = []
    for o in allowed_origins:
        low = o.strip().lower()
        if low == "null":
            issues.append("Allows opaque 'null' origin")
        if low == "*" and allow_credentials:
            issues.append("Wildcard '*' paired with allow_credentials=true")
        elif low.startswith("http://") and "localhost" not in low and "127.0.0.1" not in low:
            issues.append(f"Cleartext HTTP origin allowed: {o}")
    return {"issues": issues, "secure": len(issues) == 0}
