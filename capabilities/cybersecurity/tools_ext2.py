"""Cybersecurity Phase 2C capabilities (PEM metadata, SRI integrity, SSRF URL risk check, lockfile pinning)."""

from __future__ import annotations

import base64
import hashlib
import ipaddress
import re
import urllib.parse
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "cybersecurity.certs.pem_block_inspect",
    "name": "PEM Certificate / Key Block Inspector",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "policy_config",
    "description": "Inspect PEM blocks locally, classify certificate vs public/private key headers, and compute SHA-256 DER fingerprint.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RFC 7468 PEM Encapsulation"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["pem_text"],
        "properties": {"pem_text": {"type": "string", "minLength": 20}},
    },
    "output_schema": {
        "type": "object",
        "required": ["blocks", "contains_private_key"],
        "properties": {"blocks": {"type": "array"}, "contains_private_key": {"type": "boolean"}},
    },
})
def pem_block_inspect(pem_text: str) -> dict[str, Any]:
    blocks = []
    has_priv = False
    for m in re.finditer(r"-----BEGIN ([A-Z0-9 ]+)-----(.*?)-----END \1-----", pem_text, re.DOTALL):
        label = m.group(1).strip()
        b64 = re.sub(r"\s+", "", m.group(2))
        der = base64.b64decode(b64)
        fp = hashlib.sha256(der).hexdigest()
        if "PRIVATE KEY" in label:
            has_priv = True
        blocks.append({"type": label, "der_bytes": len(der), "sha256_fingerprint": fp})
    return {"blocks": blocks, "contains_private_key": has_priv}


@capability_tool({
    "tool_id": "cybersecurity.web.sri_hash_generate",
    "name": "Subresource Integrity (SRI) Digest Generator",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "static_secrets",
    "description": "Compute W3C Subresource Integrity (sha256/sha384/sha512) attribute strings for static JS/CSS assets.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["W3C Subresource Integrity"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["asset_text"],
        "properties": {
            "asset_text": {"type": "string"},
            "algorithm": {"type": "string", "enum": ["sha256", "sha384", "sha512"]},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["integrity"],
        "properties": {"integrity": {"type": "string"}},
    },
})
def sri_hash_generate(asset_text: str, algorithm: str = "sha384") -> dict[str, Any]:
    digest = getattr(hashlib, algorithm)(asset_text.encode("utf-8")).digest()
    return {"integrity": f"{algorithm}-{base64.b64encode(digest).decode('ascii')}"}


@capability_tool({
    "tool_id": "cybersecurity.network.ssrf_url_audit",
    "name": "URL SSRF & Unsafe Scheme Risk Auditor",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "policy_config",
    "description": "Inspect outbound URLs for SSRF risks (loopback, link-local 169.254.169.254 metadata IPs, private RFC1918 IPs, non-HTTPS schemes).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["OWASP A10 Server-Side Request Forgery"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["url"],
        "properties": {"url": {"type": "string", "minLength": 4}},
    },
    "output_schema": {
        "type": "object",
        "required": ["safe_public_https", "risks"],
        "properties": {"safe_public_https": {"type": "boolean"}, "risks": {"type": "array"}},
    },
})
def ssrf_url_audit(url: str) -> dict[str, Any]:
    parsed = urllib.parse.urlparse(url.strip())
    risks: list[str] = []
    if parsed.scheme not in ("https", "http"):
        risks.append(f"Disallowed scheme '{parsed.scheme}'.")
    elif parsed.scheme != "https":
        risks.append("Non-HTTPS plain HTTP transport.")
    host = (parsed.hostname or "").lower()
    if not host:
        risks.append("Missing hostname.")
    elif host in ("localhost", "localhost.localdomain"):
        risks.append("Targets localhost.")
    else:
        try:
            ip = ipaddress.ip_address(host)
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
                risks.append(f"Targets non-public IP range: {ip}.")
        except ValueError:
            pass
    return {"safe_public_https": len(risks) == 0, "risks": risks}


@capability_tool({
    "tool_id": "cybersecurity.supplychain.requirements_pin_audit",
    "name": "Python Requirements Pinning Auditor",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "static_secrets",
    "description": "Audit requirements.txt lines for unpinned packages, >= floating ranges, and VCS git+ URLs.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Supply-chain dependency pinning hygiene"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["requirements_text"],
        "properties": {"requirements_text": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["unpinned", "vcs_links", "all_pinned"],
        "properties": {"unpinned": {"type": "array"}, "vcs_links": {"type": "array"}, "all_pinned": {"type": "boolean"}},
    },
})
def requirements_pin_audit(requirements_text: str) -> dict[str, Any]:
    unpinned: list[str] = []
    vcs: list[str] = []
    for raw in requirements_text.splitlines():
        ln = raw.split("#", 1)[0].strip()
        if not ln or ln.startswith("-"):
            continue
        if "git+" in ln or "://" in ln:
            vcs.append(ln)
        elif "==" not in ln:
            unpinned.append(ln)
    return {"unpinned": unpinned, "vcs_links": vcs, "all_pinned": not unpinned and not vcs}
