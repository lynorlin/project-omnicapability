"""Phase 8 expanded verified capabilities for Cybersecurity & Diagnostics."""

from __future__ import annotations

import ast
import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "cybersecurity.static_secrets.private_key_pem_header_scan",
    "name": "Embedded Private Key PEM Header Secret Scanner",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "static_secrets",
    "description": "Scan text or config files for embedded unencrypted RSA, EC, DSA, PKCS8, or OpenSSH private key PEM headers.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Gitleaks / TruffleHog Asymmetric Private Key Detector"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text"],
        "properties": {"text": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["key_headers_found", "clean"],
        "properties": {"key_headers_found": {"type": "array"}, "clean": {"type": "boolean"}},
    },
})
def private_key_pem_header_scan(text: str) -> dict[str, Any]:
    """Detect exposed PEM private key markers without echoing secrets."""
    pat = re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |ENCRYPTED )?PRIVATE KEY-----")
    hits = sorted(set(pat.findall(text)))
    return {"key_headers_found": hits, "clean": len(hits) == 0}


@capability_tool({
    "tool_id": "cybersecurity.policy_config.ssh_config_hardening_lint",
    "name": "OpenSSH sshd_config Security Directive Hardening Linter",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "policy_config",
    "description": "Audit OpenSSH sshd_config directives against CIS hardening rules (PermitRootLogin no, PasswordAuthentication no, X11Forwarding no).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["CIS OpenSSH Server Hardening Benchmark"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["sshd_config"],
        "properties": {"sshd_config": {"type": "string", "minLength": 10}},
    },
    "output_schema": {
        "type": "object",
        "required": ["findings", "hardened"],
        "properties": {"findings": {"type": "array"}, "hardened": {"type": "boolean"}},
    },
})
def ssh_config_hardening_lint(sshd_config: str) -> dict[str, Any]:
    """Audit parsed OpenSSH server directives cleanly."""
    kv: dict[str, str] = {}
    for raw in sshd_config.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        parts = line.split(None, 1)
        if len(parts) == 2:
            kv[parts[0].lower()] = parts[1].strip().lower()
    if not kv:
        raise ValueError("No sshd_config directives parsed.")
    findings: list[str] = []
    if kv.get("permitrootlogin") != "no":
        findings.append("PermitRootLogin must be set to 'no'")
    if kv.get("passwordauthentication") != "no":
        findings.append("PasswordAuthentication must be set to 'no'")
    if kv.get("x11forwarding") not in (None, "no"):
        findings.append("X11Forwarding should be 'no'")
    return {"findings": findings, "hardened": len(findings) == 0}


@capability_tool({
    "tool_id": "cybersecurity.integrity_logs.failed_login_bruteforce_scan",
    "name": "Auth Log Sliding-Window Brute-Force IP Detector",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "integrity_logs",
    "description": "Group failed authentication timestamps by source IP and flag IPs exceeding max_attempts inside window_seconds.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Fail2Ban Sliding-Window Failed Auth Triage"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["events", "window_seconds", "max_attempts"],
        "properties": {
            "events": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["ip", "epoch"]}},
            "window_seconds": {"type": "number", "minimum": 1},
            "max_attempts": {"type": "integer", "minimum": 2},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["flagged_ips", "clean"],
        "properties": {"flagged_ips": {"type": "array"}, "clean": {"type": "boolean"}},
    },
})
def failed_login_bruteforce_scan(
    events: list[dict[str, Any]], window_seconds: float, max_attempts: int
) -> dict[str, Any]:
    """Identify brute-force source IPs via two-pointer time window scan."""
    by_ip: dict[str, list[float]] = {}
    for ev in events:
        by_ip.setdefault(str(ev["ip"]), []).append(float(ev["epoch"]))
    flagged: list[dict[str, Any]] = []
    for ip, ts in sorted(by_ip.items()):
        ts.sort()
        lo = 0
        peak = 0
        for hi in range(len(ts)):
            while ts[hi] - ts[lo] > window_seconds:
                lo += 1
            peak = max(peak, hi - lo + 1)
        if peak >= max_attempts:
            flagged.append({"ip": ip, "peak_attempts_in_window": peak})
    return {"flagged_ips": flagged, "clean": len(flagged) == 0}


@capability_tool({
    "tool_id": "cybersecurity.static_secrets.weak_hash_call_ast_scan",
    "name": "Python AST Weak MD5/SHA1 Hash Call Security Linter",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "static_secrets",
    "description": "Scan Python code via AST for hashlib.md5/sha1 calls missing usedforsecurity=False.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Bandit B324 / CWE-327 Weak Hash Primitive Audit"],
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
def weak_hash_call_ast_scan(source: str) -> dict[str, Any]:
    """Flag unguarded hashlib.md5/sha1 calls via Python AST."""
    tree = ast.parse(source)
    findings = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in ("md5", "sha1"):
            safe = any(
                kw.arg == "usedforsecurity" and isinstance(kw.value, ast.Constant) and kw.value.value is False
                for kw in node.keywords
            )
            if not safe:
                findings.append({"algorithm": node.func.attr, "line": node.lineno})
    return {"findings": findings, "clean": len(findings) == 0}
