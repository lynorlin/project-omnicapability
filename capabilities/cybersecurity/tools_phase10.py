"""Phase 10 expanded verified capabilities for Cybersecurity & Diagnostics."""

from __future__ import annotations

import ast
import hashlib
import re
from pathlib import Path
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "cybersecurity.policy_config.s3_bucket_public_acl_lint",
    "name": "Cloud Object Bucket ACL & Public Wildcard Policy Auditor",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "policy_config",
    "description": "Audit bucket security metadata for public wildcard '*' principals, public ACLs, or missing encryption.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["CIS Cloud Object Storage Public Access Prevention"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["bucket_policy"],
        "properties": {"bucket_policy": {"type": "object"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["findings", "private_secure"],
        "properties": {"findings": {"type": "array"}, "private_secure": {"type": "boolean"}},
    },
})
def s3_bucket_public_acl_lint(bucket_policy: dict[str, Any]) -> dict[str, Any]:
    """Audit cloud object storage policy JSON for public exposure."""
    if not bucket_policy:
        raise ValueError("bucket_policy must not be empty.")
    findings: list[str] = []
    acl = str(bucket_policy.get("acl", "")).lower()
    if "public" in acl or "authenticated" in acl:
        findings.append(f"Unsafe public ACL: {acl}")
    if not bucket_policy.get("encrypted", False):
        findings.append("Server-side encryption disabled")
    for st in bucket_policy.get("Statement", []):
        if st.get("Effect") == "Allow" and st.get("Principal") in ("*", {"AWS": "*"}):
            findings.append("Statement grants Allow to wildcard Principal '*'")
    return {"findings": findings, "private_secure": len(findings) == 0}


@capability_tool({
    "tool_id": "cybersecurity.static_secrets.aws_access_key_pattern_scan",
    "name": "Non-Echoing Cloud Access Key Prefix Pattern Detector",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "static_secrets",
    "description": "Scan text for AWS AKIA/ASIA access key shapes and GitHub ghp_/gho_ prefixes returning redacted line counts only.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Non-Echoing High-Precision Secret Regex Triage"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text"],
        "properties": {"text": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["hit_count", "hit_types", "clean"],
        "properties": {"hit_count": {"type": "integer"}, "hit_types": {"type": "array"}, "clean": {"type": "boolean"}},
    },
})
def aws_access_key_pattern_scan(text: str) -> dict[str, Any]:
    """Detect cloud/Git secret patterns cleanly without returning raw secret values."""
    patterns = [
        ("aws_access_key", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
        ("github_token", re.compile(r"\b(?:ghp|gho|ghu|ghs)_[A-Za-z0-9]{20,}\b")),
    ]
    types: list[str] = []
    hits = 0
    for kind, rx in patterns:
        found = rx.findall(text)
        if found:
            hits += len(found)
            types.append(kind)
    return {"hit_count": hits, "hit_types": types, "clean": hits == 0}


@capability_tool({
    "tool_id": "cybersecurity.integrity_logs.sha256_manifest_drift_verify",
    "name": "Read-Only Directory vs Expected SHA-256 Integrity Verifier",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "integrity_logs",
    "description": "Verify files on disk under root_path read-only against expected relative-path SHA-256 checksums.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["NIST SP 800-53 SI-7 Software File Integrity Verification"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["root_path", "expected_hashes"],
        "properties": {"root_path": {"type": "string", "minLength": 1}, "expected_hashes": {"type": "object"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["mismatched_files", "missing_files", "intact"],
        "properties": {"mismatched_files": {"type": "array"}, "missing_files": {"type": "array"}, "intact": {"type": "boolean"}},
    },
})
def sha256_manifest_drift_verify(root_path: str, expected_hashes: dict[str, str]) -> dict[str, Any]:
    """Verify file integrity hashes against baseline manifest safely read-only."""
    if not root_path.strip() or not expected_hashes:
        raise ValueError("Non-blank root_path and non-empty expected_hashes required.")
    root = Path(root_path)
    if not root.is_dir():
        raise FileNotFoundError(f"Directory not found: {root_path}")
    mism: list[str] = []
    miss: list[str] = []
    for rel, exp in sorted(expected_hashes.items()):
        p = (root / rel).resolve()
        if not p.is_file():
            miss.append(rel)
        else:
            actual = hashlib.sha256(p.read_bytes()).hexdigest()
            if actual.lower() != str(exp).lower():
                mism.append(rel)
    return {"mismatched_files": mism, "missing_files": miss, "intact": not mism and not miss}


@capability_tool({
    "tool_id": "cybersecurity.policy_config.password_policy_nist_check",
    "name": "NIST SP 800-63B Authentication Password Policy Auditor",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "policy_config",
    "description": "Audit password policy config against NIST SP 800-63B (>=8 char min, breach corpus check, rate-limit, no arbitrary rotation).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["NIST SP 800-63B Section 5.1.1 Memorized Secret Rules"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["min_length", "checks_breach_list", "max_attempts_rate_limited", "forces_periodic_expiry"],
        "properties": {
            "min_length": {"type": "integer", "minimum": 1},
            "checks_breach_list": {"type": "boolean"},
            "max_attempts_rate_limited": {"type": "boolean"},
            "forces_periodic_expiry": {"type": "boolean"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["gaps", "nist_aligned"],
        "properties": {"gaps": {"type": "array"}, "nist_aligned": {"type": "boolean"}},
    },
})
def password_policy_nist_check(
    min_length: int,
    checks_breach_list: bool,
    max_attempts_rate_limited: bool,
    forces_periodic_expiry: bool,
) -> dict[str, Any]:
    """Audit password rule configuration against NIST 800-63B."""
    gaps: list[str] = []
    if min_length < 8:
        gaps.append("min_length must be >= 8 characters")
    if not checks_breach_list:
        gaps.append("Should check passwords against known breached password lists")
    if not max_attempts_rate_limited:
        gaps.append("Missing authentication rate limiting")
    if forces_periodic_expiry:
        gaps.append("Arbitrary periodic expiry without compromise violates 800-63B guidance")
    return {"gaps": gaps, "nist_aligned": len(gaps) == 0}


@capability_tool({
    "tool_id": "cybersecurity.static_secrets.subprocess_shell_true_scan",
    "name": "Python AST subprocess(shell=True) & os.system Sink Auditor",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "static_secrets",
    "description": "Scan Python AST calls for command-injection patterns subprocess.*(..., shell=True) and os.system().",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Bandit B602/B605 Subprocess Shell Injection AST Scan"],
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
def subprocess_shell_true_scan(source: str) -> dict[str, Any]:
    """Detect shell=True and os.system invocation risks via Python AST."""
    tree = ast.parse(source)
    findings = []
    for n in ast.walk(tree):
        if not isinstance(n, ast.Call):
            continue
        if isinstance(n.func, ast.Attribute) and n.func.attr == "system" and isinstance(n.func.value, ast.Name) and n.func.value.id == "os":
            findings.append({"line": n.lineno, "kind": "os.system"})
        elif any(kw.arg == "shell" and isinstance(kw.value, ast.Constant) and kw.value.value is True for kw in n.keywords):
            findings.append({"line": n.lineno, "kind": "shell_true"})
    return {"findings": findings, "clean": len(findings) == 0}
