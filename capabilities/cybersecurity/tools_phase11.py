"""Phase 11 expanded verified capabilities for Cybersecurity & Diagnostics."""

from __future__ import annotations

import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "cybersecurity.policy_config.iam_wildcard_action_lint",
    "name": "Cloud IAM Policy Statement Wildcard Privilege Auditor",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "policy_config",
    "description": "Audit IAM policy JSON statements for Allow rules combining wildcard '*' Action or Resource privileges.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["CIS Cloud Least-Privilege IAM Policy Auditing"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["statements"],
        "properties": {"statements": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["Effect"]}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["findings", "least_privilege_ok"],
        "properties": {"findings": {"type": "array"}, "least_privilege_ok": {"type": "boolean"}},
    },
})
def iam_wildcard_action_lint(statements: list[dict[str, Any]]) -> dict[str, Any]:
    """Flag IAM Allow statements with full '*' actions or '*' resources."""
    if not statements:
        raise ValueError("statements must not be empty.")
    findings: list[dict[str, Any]] = []
    for idx, st in enumerate(statements):
        if str(st.get("Effect", "")).lower() != "allow":
            continue
        actions = st.get("Action", [])
        resources = st.get("Resource", [])
        act_list = actions if isinstance(actions, list) else [actions]
        res_list = resources if isinstance(resources, list) else [resources]
        if "*" in act_list or any(str(a).endswith(":*") for a in act_list):
            findings.append({"statement_index": idx, "issue": "wildcard_action"})
        if "*" in res_list:
            findings.append({"statement_index": idx, "issue": "wildcard_resource"})
    return {"findings": findings, "least_privilege_ok": len(findings) == 0}


@capability_tool({
    "tool_id": "cybersecurity.static_secrets.private_key_pkcs8_pem_verify",
    "name": "PEM / PKCS#8 Structural Block Delimiter Symmetry Checker",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "static_secrets",
    "description": "Verify PEM armor header/footer symmetry and base64 body syntax without exposing raw key material.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RFC 7468 Textual Encodings of PKIX, PKCS, and CMS Structures"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["pem_text"],
        "properties": {"pem_text": {"type": "string", "minLength": 20}},
    },
    "output_schema": {
        "type": "object",
        "required": ["valid_structure", "block_label", "is_encrypted_pkcs8"],
        "properties": {"valid_structure": {"type": "boolean"}, "block_label": {"type": "string"}, "is_encrypted_pkcs8": {"type": "boolean"}},
    },
})
def private_key_pkcs8_pem_verify(pem_text: str) -> dict[str, Any]:
    """Check PEM armor BEGIN/END label symmetry and base64 payload syntax."""
    if not pem_text.strip():
        raise ValueError("pem_text must not be blank.")
    m = re.search(r"-----BEGIN ([A-Z0-9 ]+)-----(.*?)-----END \1-----", pem_text, flags=re.DOTALL)
    if not m:
        return {"valid_structure": False, "block_label": "", "is_encrypted_pkcs8": False}
    label = m.group(1)
    body = re.sub(r"\s+", "", m.group(2))
    b64_ok = bool(body) and bool(re.fullmatch(r"[A-Za-z0-9+/=]+", body))
    return {"valid_structure": b64_ok, "block_label": label, "is_encrypted_pkcs8": "ENCRYPTED" in label}


@capability_tool({
    "tool_id": "cybersecurity.integrity_logs.nginx_access_status_burst_scan",
    "name": "HTTP Access Log 401/403/404 Auth & Recon Burst Detector",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "integrity_logs",
    "description": "Aggregate HTTP client request statuses to flag IPs exceeding auth/probe failure thresholds.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Web Server Recon & Auth Brute-Force Anomaly Detection"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["events", "threshold"],
        "properties": {
            "events": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["client_ip", "status"]}},
            "threshold": {"type": "integer", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["flagged_ips", "total_suspicious_hits"],
        "properties": {"flagged_ips": {"type": "array"}, "total_suspicious_hits": {"type": "integer"}},
    },
})
def nginx_access_status_burst_scan(events: list[dict[str, Any]], threshold: int = 5) -> dict[str, Any]:
    """Identify client IPs generating excessive 401/403/404/429 responses."""
    counts: dict[str, int] = {}
    tot_bad = 0
    for ev in events:
        status = int(ev["status"])
        ip = str(ev["client_ip"]).strip()
        if not ip:
            raise ValueError("client_ip must not be blank.")
        if status in (401, 403, 404, 429):
            counts[ip] = counts.get(ip, 0) + 1
            tot_bad += 1
    flagged = [{"ip": ip, "count": c} for ip, c in sorted(counts.items()) if c >= threshold]
    return {"flagged_ips": flagged, "total_suspicious_hits": tot_bad}


@capability_tool({
    "tool_id": "cybersecurity.policy_config.docker_cap_drop_all_lint",
    "name": "Container Hardening Cap-Drop ALL & Read-Only RootFS Auditor",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "policy_config",
    "description": "Audit container runtime specs for privileged mode, allowPrivilegeEscalation, missing cap_drop ALL, or writable root.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["CIS Docker & Kubernetes Pod Security Standards (Restricted)"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["security_context"],
        "properties": {"security_context": {"type": "object", "minProperties": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["violations", "restricted_compliant"],
        "properties": {"violations": {"type": "array"}, "restricted_compliant": {"type": "boolean"}},
    },
})
def docker_cap_drop_all_lint(security_context: dict[str, Any]) -> dict[str, Any]:
    """Audit container securityContext configuration against CIS Restricted baseline."""
    if not security_context:
        raise ValueError("security_context must not be empty.")
    violations: list[str] = []
    if security_context.get("privileged") is True:
        violations.append("privileged: true is forbidden")
    if security_context.get("allowPrivilegeEscalation", True) is not False:
        violations.append("allowPrivilegeEscalation must be false")
    if security_context.get("readOnlyRootFilesystem") is not True:
        violations.append("readOnlyRootFilesystem should be true")
    drops = [str(c).upper() for c in security_context.get("cap_drop", [])]
    if "ALL" not in drops:
        violations.append("cap_drop must include ALL")
    return {"violations": violations, "restricted_compliant": len(violations) == 0}


@capability_tool({
    "tool_id": "cybersecurity.static_secrets.env_file_secret_exposure_lint",
    "name": "Dotenv (.env) Template Populated Credential Value Auditor",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "static_secrets",
    "description": "Scan .env or .env.example files for secret-like keys accidentally assigned non-placeholder live values.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Pre-Commit .env.example Hygiene Enforcement"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["dotenv_text"],
        "properties": {"dotenv_text": {"type": "string", "minLength": 4}},
    },
    "output_schema": {
        "type": "object",
        "required": ["exposed_keys", "template_clean"],
        "properties": {"exposed_keys": {"type": "array"}, "template_clean": {"type": "boolean"}},
    },
})
def env_file_secret_exposure_lint(dotenv_text: str) -> dict[str, Any]:
    """Detect populated credential values in .env template text."""
    if not dotenv_text.strip():
        raise ValueError("dotenv_text must not be blank.")
    placeholders = {"", "changeme", "your_key_here", "replace_me", "xxx", "todo", "<secret>"}
    exposed: list[str] = []
    for raw in dotenv_text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = (p.strip() for p in line.split("=", 1))
        val = v.strip('"').strip("'").lower()
        if any(tok in k.upper() for tok in ("SECRET", "TOKEN", "PASSWORD", "API_KEY", "PRIVATE_KEY")):
            if val not in placeholders and not (val.startswith("<") and val.endswith(">")):
                exposed.append(k)
    return {"exposed_keys": exposed, "template_clean": len(exposed) == 0}
