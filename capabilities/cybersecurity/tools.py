"""Cybersecurity and Diagnostics department capabilities (strictly defensive & authorized)."""

from __future__ import annotations

import hashlib
import math
import re
from collections import Counter
from pathlib import Path
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "cybersecurity.secrets.scan_text",
    "name": "Static Secret & Credential Scanner",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "static_secrets",
    "description": "Scan source code or config text for common credential patterns (AWS keys, GitHub PATs, private key headers, OpenAI keys) without exposing raw secrets.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Secret pattern defensive scanning"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text"],
        "properties": {"text": {"type": "string"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["findings", "finding_count"],
        "properties": {"findings": {"type": "array"}, "finding_count": {"type": "integer"}},
    },
})
def scan_text(text: str) -> dict[str, Any]:
    rules = [
        ("aws_access_key", r"\bAKIA[0-9A-Z]{16}\b"),
        ("github_token", r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),
        ("openai_key", r"\bsk-[A-Za-z0-9_-]{20,}\b"),
        ("private_key_pem", r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----"),
        ("generic_secret_assign", r"(?i)\b(password|secret|api_key|token)\s*[:=]\s*['\"][^'\"]{8,}['\"]"),
    ]
    findings = []
    for rule_name, pat in rules:
        for m in re.finditer(pat, text):
            line = text[: m.start()].count("\n") + 1
            raw = m.group(0)
            masked = raw[:4] + "..." + raw[-2:] if len(raw) > 8 else "[REDACTED]"
            findings.append({"rule": rule_name, "line": line, "masked_preview": masked})
    return {"findings": findings, "finding_count": len(findings)}


@capability_tool({
    "tool_id": "cybersecurity.secrets.shannon_entropy",
    "name": "Shannon Entropy Secret Heuristic",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "static_secrets",
    "description": "Compute Shannon entropy (bits/char) of a string to identify high-entropy cryptographic keys or tokens.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Shannon 1948 Information Entropy"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["value"],
        "properties": {"value": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["entropy_bits_per_char", "high_entropy_suspect"],
        "properties": {"entropy_bits_per_char": {"type": "number"}, "high_entropy_suspect": {"type": "boolean"}},
    },
})
def shannon_entropy(value: str) -> dict[str, Any]:
    counts = Counter(value)
    n = len(value)
    ent = -sum((c / n) * math.log2(c / n) for c in counts.values())
    return {"entropy_bits_per_char": round(ent, 4), "high_entropy_suspect": ent >= 4.2 and n >= 16}


@capability_tool({
    "tool_id": "cybersecurity.supplychain.sbom_cyclonedx",
    "name": "CycloneDX 1.5 SBOM Generator",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "static_secrets",
    "description": "Generate a CycloneDX 1.5 JSON Software Bill of Materials from pinned dependency specifications.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["OWASP CycloneDX 1.5 Specification"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["project_name", "dependencies"],
        "properties": {
            "project_name": {"type": "string"},
            "dependencies": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["name", "version"],
                    "properties": {"name": {"type": "string"}, "version": {"type": "string"}, "ecosystem": {"type": "string"}},
                },
            },
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["sbom", "component_count"],
        "properties": {"sbom": {"type": "object"}, "component_count": {"type": "integer"}},
    },
})
def sbom_cyclonedx(project_name: str, dependencies: list[dict[str, Any]]) -> dict[str, Any]:
    components = []
    for d in dependencies:
        eco = d.get("ecosystem", "pypi")
        purl = f"pkg:{eco}/{d['name']}@{d['version']}"
        components.append({
            "type": "library",
            "name": d["name"],
            "version": d["version"],
            "purl": purl,
        })
    sbom = {
        "bomFormat": "CycloneDX",
        "specVersion": "1.5",
        "version": 1,
        "metadata": {"component": {"type": "application", "name": project_name}},
        "components": components,
    }
    return {"sbom": sbom, "component_count": len(components)}


@capability_tool({
    "tool_id": "cybersecurity.policy.csp_audit",
    "name": "Content-Security-Policy Header Auditor",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "policy_config",
    "description": "Audit a Content-Security-Policy header string for unsafe-inline, unsafe-eval, wildcards, and missing directives.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["W3C Content Security Policy Level 3"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["csp_header"],
        "properties": {"csp_header": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["directives", "findings", "hardened"],
        "properties": {"directives": {"type": "object"}, "findings": {"type": "array"}, "hardened": {"type": "boolean"}},
    },
})
def csp_audit(csp_header: str) -> dict[str, Any]:
    directives: dict[str, list[str]] = {}
    for seg in csp_header.split(";"):
        parts = seg.strip().split()
        if parts:
            directives[parts[0].lower()] = parts[1:]
    findings: list[str] = []
    if "default-src" not in directives:
        findings.append("Missing default-src fallback directive.")
    if "object-src" not in directives:
        findings.append("Missing object-src 'none' restriction.")
    for name, vals in directives.items():
        if "'unsafe-inline'" in vals:
            findings.append(f"Directive {name} permits 'unsafe-inline'.")
        if "'unsafe-eval'" in vals:
            findings.append(f"Directive {name} permits 'unsafe-eval'.")
        if "*" in vals:
            findings.append(f"Directive {name} allows wildcard '*'.")
    return {"directives": directives, "findings": findings, "hardened": len(findings) == 0}


@capability_tool({
    "tool_id": "cybersecurity.policy.password_entropy",
    "name": "Password Character-Pool Entropy Evaluator",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "policy_config",
    "description": "Evaluate password strength using NIST-aligned length, character-pool bits of entropy, and repetition penalties.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["NIST SP 800-63B"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["candidate"],
        "properties": {"candidate": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["length", "estimated_entropy_bits", "rating"],
        "properties": {"length": {"type": "integer"}, "estimated_entropy_bits": {"type": "number"}, "rating": {"type": "string"}},
    },
})
def password_entropy(candidate: str) -> dict[str, Any]:
    pool = 0
    if any(c.islower() for c in candidate):
        pool += 26
    if any(c.isupper() for c in candidate):
        pool += 26
    if any(c.isdigit() for c in candidate):
        pool += 10
    if any(not c.isalnum() for c in candidate):
        pool += 32
    pool = max(pool, 1)
    bits = len(candidate) * math.log2(pool)
    unique_ratio = len(set(candidate)) / len(candidate)
    adjusted = round(bits * (0.5 + 0.5 * unique_ratio), 2)
    rating = "strong" if adjusted >= 70 and len(candidate) >= 12 else ("moderate" if adjusted >= 45 else "weak")
    return {"length": len(candidate), "estimated_entropy_bits": adjusted, "rating": rating}


@capability_tool({
    "tool_id": "cybersecurity.integrity.merkle_manifest",
    "name": "Directory SHA-256 Merkle Integrity Manifest",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "integrity_logs",
    "description": "Compute SHA-256 hashes of all files in a directory and aggregate them into a deterministic Merkle root hash.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Merkle Hash Tree integrity"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["directory"],
        "properties": {"directory": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["merkle_root", "file_count", "files"],
        "properties": {"merkle_root": {"type": "string"}, "file_count": {"type": "integer"}, "files": {"type": "object"}},
    },
})
def merkle_manifest(directory: str) -> dict[str, Any]:
    if not directory.strip():
        raise ValueError("directory must not be blank.")
    root_dir = Path(directory).resolve()
    if not root_dir.is_dir():
        raise FileNotFoundError(f"Directory does not exist: {directory}")
    files: dict[str, str] = {}
    for p in sorted(root_dir.rglob("*")):
        if p.is_file():
            rel = p.relative_to(root_dir).as_posix()
            files[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    if not files:
        return {"merkle_root": hashlib.sha256(b"").hexdigest(), "file_count": 0, "files": {}}
    layer = [hashlib.sha256(f"{k}:{v}".encode("utf-8")).hexdigest() for k, v in sorted(files.items())]
    while len(layer) > 1:
        nxt = []
        for i in range(0, len(layer), 2):
            left = layer[i]
            right = layer[i + 1] if i + 1 < len(layer) else left
            nxt.append(hashlib.sha256((left + right).encode("utf-8")).hexdigest())
        layer = nxt
    return {"merkle_root": layer[0], "file_count": len(files), "files": files}


@capability_tool({
    "tool_id": "cybersecurity.threat.stride_checklist",
    "name": "STRIDE Threat Model Generator",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "integrity_logs",
    "description": "Generate actionable STRIDE threat mitigations tailored to component exposure, auth, storage, and code execution traits.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Microsoft STRIDE Threat Modeling"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["component_name"],
        "properties": {
            "component_name": {"type": "string"},
            "internet_facing": {"type": "boolean"},
            "stores_secrets_or_pii": {"type": "boolean"},
            "executes_untrusted_input": {"type": "boolean"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["threats"],
        "properties": {"threats": {"type": "array"}},
    },
})
def stride_checklist(
    component_name: str,
    internet_facing: bool = False,
    stores_secrets_or_pii: bool = False,
    executes_untrusted_input: bool = False,
) -> dict[str, Any]:
    threats = [
        {"category": "Spoofing", "mitigation": f"Enforce explicit identity/capability authentication on {component_name}."},
        {"category": "Tampering", "mitigation": "Validate schemas and verify cryptographic integrity on state transitions."},
        {"category": "Repudiation", "mitigation": "Emit hash-chained audit logs with timestamp and actor provenance."},
        {"category": "Denial of Service", "mitigation": "Apply timeouts, payload caps, and bounded concurrency quotas."},
    ]
    if stores_secrets_or_pii:
        threats.append({"category": "Information Disclosure", "mitigation": "Encrypt secrets at rest and redact credentials from logs."})
    if internet_facing or executes_untrusted_input:
        threats.append({"category": "Elevation of Privilege", "mitigation": "Run untrusted code/inputs in least-privilege sandbox with path confinement."})
    return {"threats": threats}
