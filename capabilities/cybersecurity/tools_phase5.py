"""Phase 5 expanded verified capabilities for Cybersecurity & Diagnostics."""

from __future__ import annotations

import base64
import hashlib
import hmac
import os
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "cybersecurity.crypto.pbkdf2_derive_verify",
    "name": "PBKDF2-HMAC-SHA256 Key Derivation & Constant-Time Verifier",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "privacy_audit",
    "description": "Derive or verify a PBKDF2-HMAC-SHA256 digest cleanly using configurable iteration count and salt.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["NIST SP 800-132 PBKDF2 Key Derivation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["password", "salt_hex"],
        "properties": {
            "password": {"type": "string", "minLength": 1},
            "salt_hex": {"type": "string", "minLength": 8},
            "iterations": {"type": "integer", "minimum": 10000},
            "expected_hex": {"type": "string"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["derived_hex", "verified", "iterations"],
        "properties": {"derived_hex": {"type": "string"}, "verified": {"type": "boolean"}, "iterations": {"type": "integer"}},
    },
})
def pbkdf2_derive_verify(
    password: str, salt_hex: str, iterations: int = 100000, expected_hex: str | None = None
) -> dict[str, Any]:
    """Derive and constant-time compare PBKDF2-HMAC-SHA256 password digests."""
    salt = bytes.fromhex(salt_hex)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations).hex()
    ok = hmac.compare_digest(dk, expected_hex.lower()) if expected_hex is not None else True
    return {"derived_hex": dk, "verified": ok, "iterations": iterations}


@capability_tool({
    "tool_id": "cybersecurity.net.open_ports_risk_score",
    "name": "Network Listening Port Exposure Risk Scorer",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "network_diag",
    "description": "Assess defensive exposure risk of declared listening TCP ports against plaintext/admin port baselines.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["CIS Benchmarks Defensive Network Surface Audit"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["ports"],
        "properties": {"ports": {"type": "array", "minItems": 1, "items": {"type": "integer", "minimum": 1, "maximum": 65535}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["high_risk_ports", "moderate_ports", "risk_grade"],
        "properties": {"high_risk_ports": {"type": "array"}, "moderate_ports": {"type": "array"}, "risk_grade": {"type": "string"}},
    },
})
def open_ports_risk_score(ports: list[int]) -> dict[str, Any]:
    """Classify exposed TCP ports cleanly by security surface severity."""
    high_risk_map = {21: "FTP", 23: "Telnet", 445: "SMB", 3389: "RDP", 6379: "Redis_Unauth", 27017: "Mongo_Default"}
    mod_map = {22: "SSH", 80: "HTTP_Plain", 3306: "MySQL", 5432: "Postgres"}
    high = [{"port": p, "service": high_risk_map[p]} for p in sorted(set(ports)) if p in high_risk_map]
    mod = [{"port": p, "service": mod_map[p]} for p in sorted(set(ports)) if p in mod_map]
    grade = "HIGH_EXPOSURE" if high else ("MODERATE" if mod else "LOW_EXPOSURE")
    return {"high_risk_ports": high, "moderate_ports": mod, "risk_grade": grade}


@capability_tool({
    "tool_id": "cybersecurity.sbom.license_copyleft_gate",
    "name": "SBOM Dependency License Compatibility & Copyleft Gate",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "supply_chain",
    "description": "Audit package SPDX license tags against permissive allowlists and flag strong copyleft or UNKNOWN entries.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SPDX Open-Source License Compatibility Compliance"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["packages"],
        "properties": {"packages": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["name", "license"]}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["flagged", "compliant"],
        "properties": {"flagged": {"type": "array"}, "compliant": {"type": "boolean"}},
    },
})
def license_copyleft_gate(packages: list[dict[str, Any]]) -> dict[str, Any]:
    """Screen dependency SPDX licenses for copyleft or missing declarations."""
    permissive = {"Apache-2.0", "MIT", "BSD-2-Clause", "BSD-3-Clause", "ISC", "PSF-2.0", "0BSD"}
    flagged = [
        {"name": p["name"], "license": p["license"]}
        for p in packages
        if str(p["license"]).strip() not in permissive
    ]
    return {"flagged": flagged, "compliant": len(flagged) == 0}
