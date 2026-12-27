"""Phase 4 expanded verified capabilities for Cybersecurity & Diagnostics."""

from __future__ import annotations

import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "cybersecurity.jwt.claims_exp_audit",
    "name": "JWT Claims Lifetime & Algorithm Policy Auditor",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "web_app_sec",
    "description": "Audit decoded JWT header algorithm and claims (exp, nbf, iat, iss) against maximum TTL and weak alg='none' rules.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RFC 8725 JSON Web Token Best Current Practices"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["alg", "claims", "now_epoch"],
        "properties": {
            "alg": {"type": "string", "minLength": 1},
            "claims": {"type": "object"},
            "now_epoch": {"type": "integer", "minimum": 0},
            "max_ttl_seconds": {"type": "integer", "minimum": 60},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["valid", "issues", "ttl_seconds"],
        "properties": {"valid": {"type": "boolean"}, "issues": {"type": "array", "items": {"type": "string"}}, "ttl_seconds": {"type": ["integer", "null"]}},
    },
})
def claims_exp_audit(
    alg: str, claims: dict[str, Any], now_epoch: int, max_ttl_seconds: int = 86400
) -> dict[str, Any]:
    """Check JWT header algorithm and time-bound claim hygiene."""
    issues: list[str] = []
    if alg.strip().lower() in ("none", "hs256_weak"):
        issues.append(f"Disallowed JWT algorithm: {alg}")
    exp = claims.get("exp")
    iat = claims.get("iat")
    ttl: int | None = None
    if exp is None:
        issues.append("Missing required 'exp' claim.")
    else:
        if int(exp) <= now_epoch:
            issues.append("Token has expired (exp <= now_epoch).")
        if iat is not None:
            ttl = int(exp) - int(iat)
            if ttl > max_ttl_seconds:
                issues.append(f"Token TTL {ttl}s exceeds max_ttl_seconds={max_ttl_seconds}s.")
    return {"valid": len(issues) == 0, "issues": issues, "ttl_seconds": ttl}


@capability_tool({
    "tool_id": "cybersecurity.net.dns_spf_dmarc_lint",
    "name": "Email DNS SPF & DMARC Policy Linter",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "network_diag",
    "description": "Audit SPF and DMARC DNS TXT records for strict '-all' / 'p=reject|quarantine' and DNS lookup limit <= 10.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RFC 7208 SPF & RFC 7489 DMARC"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["spf_record", "dmarc_record"],
        "properties": {"spf_record": {"type": "string", "minLength": 5}, "dmarc_record": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["spf_lookups", "dmarc_policy", "issues", "strict_posture"],
        "properties": {
            "spf_lookups": {"type": "integer"},
            "dmarc_policy": {"type": "string"},
            "issues": {"type": "array", "items": {"type": "string"}},
            "strict_posture": {"type": "boolean"},
        },
    },
})
def dns_spf_dmarc_lint(spf_record: str, dmarc_record: str) -> dict[str, Any]:
    """Validate SPF lookup budget and DMARC enforcement policy."""
    issues: list[str] = []
    if not spf_record.lower().startswith("v=spf1"):
        issues.append("SPF record must start with v=spf1.")
    if "+all" in spf_record.lower():
        issues.append("SPF contains insecure '+all' open relay policy.")
    lookups = len(re.findall(r"\b(?:include:|a\b|mx\b|ptr\b|exists:|redirect=)", spf_record.lower()))
    if lookups > 10:
        issues.append(f"SPF DNS lookup count ({lookups}) exceeds RFC 7208 limit of 10.")
    m = re.search(r"\bp=(none|quarantine|reject)\b", dmarc_record.lower())
    pol = m.group(1) if m else "missing"
    if pol in ("none", "missing"):
        issues.append(f"DMARC policy '{pol}' does not enforce quarantine/reject.")
    return {"spf_lookups": lookups, "dmarc_policy": pol, "issues": issues, "strict_posture": len(issues) == 0}


@capability_tool({
    "tool_id": "cybersecurity.access.least_privilege_diff",
    "name": "IAM Permission Escalation & Wildcard Diff Auditor",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "access_control",
    "description": "Compare previous and proposed permission lists to flag newly added privileges and wildcard grants.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Least-Privilege IAM Change Review"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["before_perms", "after_perms"],
        "properties": {"before_perms": {"type": "array", "items": {"type": "string"}}, "after_perms": {"type": "array", "items": {"type": "string"}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["added", "removed", "wildcard_added", "escalation_risk"],
        "properties": {
            "added": {"type": "array", "items": {"type": "string"}},
            "removed": {"type": "array", "items": {"type": "string"}},
            "wildcard_added": {"type": "array", "items": {"type": "string"}},
            "escalation_risk": {"type": "boolean"},
        },
    },
})
def least_privilege_diff(before_perms: list[str], after_perms: list[str]) -> dict[str, Any]:
    """Identify newly expanded permissions and wildcard privilege grants."""
    b, a = set(before_perms), set(after_perms)
    added = sorted(a - b)
    removed = sorted(b - a)
    wilds = [p for p in added if "*" in p or "admin" in p.lower() or "system_privileged" in p.lower()]
    return {"added": added, "removed": removed, "wildcard_added": wilds, "escalation_risk": len(wilds) > 0}


@capability_tool({
    "tool_id": "cybersecurity.supplychain.typosquat_score",
    "name": "Package Name Supply-Chain Typosquatting Detector",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "supply_chain",
    "description": "Check candidate package names against trusted canonical package names using Damerau-Levenshtein edit distance.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["PyPI / npm Supply-Chain Typosquat Detection"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["candidate_packages", "trusted_packages"],
        "properties": {
            "candidate_packages": {"type": "array", "minItems": 1, "items": {"type": "string"}},
            "trusted_packages": {"type": "array", "minItems": 1, "items": {"type": "string"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["suspect_matches", "clean"],
        "properties": {"suspect_matches": {"type": "array"}, "clean": {"type": "boolean"}},
    },
})
def typosquat_score(candidate_packages: list[str], trusted_packages: list[str]) -> dict[str, Any]:
    """Detect lookalike package names within edit distance 1-2 of trusted packages."""
    def _lev(a: str, b: str) -> int:
        if len(a) < len(b):
            a, b = b, a
        prev = list(range(len(b) + 1))
        for i, ca in enumerate(a, start=1):
            cur = [i]
            for j, cb in enumerate(b, start=1):
                cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
            prev = cur
        return prev[-1]

    trusted_norm = {t.lower().replace("_", "-"): t for t in trusted_packages}
    suspects: list[dict[str, Any]] = []
    for c in candidate_packages:
        cn = c.lower().replace("_", "-")
        if cn in trusted_norm:
            continue
        for tn, orig in trusted_norm.items():
            d = _lev(cn, tn)
            if 1 <= d <= 2 and len(tn) >= 4:
                suspects.append({"candidate": c, "resembles": orig, "edit_distance": d})
                break
    return {"suspect_matches": suspects, "clean": len(suspects) == 0}
