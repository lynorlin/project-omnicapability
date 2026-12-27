"""Phase 6 expanded verified capabilities for Cybersecurity & Diagnostics."""

from __future__ import annotations

import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "cybersecurity.crypto.key_material_bias_audit",
    "name": "Symmetric Key Hex Entropy, Zero-Byte & Bit-Bias Audit",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "privacy_audit",
    "description": "Audit hex-encoded symmetric key material for minimum bit-length (>=128-bit), repeated zero bytes, and Hamming weight bias.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["NIST SP 800-90B Basic Bit-Balance & Weak-Key Hygiene"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["key_hex"],
        "properties": {"key_hex": {"type": "string", "minLength": 4}},
    },
    "output_schema": {
        "type": "object",
        "required": ["bit_length", "ones_ratio", "weak_patterns", "strong_candidate"],
        "properties": {
            "bit_length": {"type": "integer"},
            "ones_ratio": {"type": "number"},
            "weak_patterns": {"type": "array"},
            "strong_candidate": {"type": "boolean"},
        },
    },
})
def key_material_bias_audit(key_hex: str) -> dict[str, Any]:
    """Validate candidate key hex entropy & bit distribution without storing keys."""
    raw = bytes.fromhex(key_hex.strip())
    if not raw:
        raise ValueError("key_hex must decode to at least 1 byte.")
    bits = len(raw) * 8
    ones = sum(b.bit_count() for b in raw)
    ratio = ones / max(1, bits)
    weak: list[str] = []
    if bits < 128:
        weak.append(f"Bit length {bits} < 128")
    if len(set(raw)) <= max(1, len(raw) // 4):
        weak.append("Low unique byte diversity")
    if abs(ratio - 0.5) > 0.20:
        weak.append("Severe Hamming weight bit bias")
    return {"bit_length": bits, "ones_ratio": round(ratio, 4), "weak_patterns": weak, "strong_candidate": len(weak) == 0}


@capability_tool({
    "tool_id": "cybersecurity.logs.sudo_cmd_audit",
    "name": "Shell Execution & Privilege Audit Command Risk Triage",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "integrity_audit",
    "description": "Inspect shell command audit lines for pipe-to-shell downloads, recursive root wipes, or chmod 777 misuse.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Defensive Linux Auditd / Shell Command Review"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["commands"],
        "properties": {"commands": {"type": "array", "minItems": 1, "items": {"type": "string"}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["flagged_commands", "clean"],
        "properties": {"flagged_commands": {"type": "array"}, "clean": {"type": "boolean"}},
    },
})
def sudo_cmd_audit(commands: list[str]) -> dict[str, Any]:
    """Flag hazardous shell command lines from audit history."""
    pats = [
        ("pipe_to_shell", re.compile(r"(?:curl|wget)\s+[^|]+\|\s*(?:sh|bash)", re.IGNORECASE)),
        ("chmod_777", re.compile(r"\bchmod\s+(?:-R\s+)?0?777\b")),
        ("root_wipe", re.compile(r"\brm\s+-[rRf]{2,}\s+/(?:\s|$)")),
    ]
    flagged = []
    for cmd in commands:
        for rule, rx in pats:
            if rx.search(cmd):
                flagged.append({"rule": rule, "command": cmd[:120]})
                break
    return {"flagged_commands": flagged, "clean": len(flagged) == 0}


@capability_tool({
    "tool_id": "cybersecurity.headers.cookie_set_parse",
    "name": "HTTP Set-Cookie Security Attribute Parser",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "web_app_sec",
    "description": "Parse a raw Set-Cookie response header and report Secure, HttpOnly, SameSite attributes and security gaps.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RFC 6265bis HTTP Cookies Security Directives"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["set_cookie_header"],
        "properties": {"set_cookie_header": {"type": "string", "minLength": 3}},
    },
    "output_schema": {
        "type": "object",
        "required": ["cookie_name", "secure", "http_only", "samesite", "hardened"],
        "properties": {
            "cookie_name": {"type": "string"},
            "secure": {"type": "boolean"},
            "http_only": {"type": "boolean"},
            "samesite": {"type": ["string", "null"]},
            "hardened": {"type": "boolean"},
        },
    },
})
def cookie_set_parse(set_cookie_header: str) -> dict[str, Any]:
    """Audit raw HTTP Set-Cookie header directives."""
    if not set_cookie_header.strip():
        raise ValueError("Set-Cookie header must not be blank.")
    parts = [p.strip() for p in set_cookie_header.split(";") if p.strip()]
    if not parts or "=" not in parts[0]:
        raise ValueError("Set-Cookie header missing name=value pair.")
    name = parts[0].split("=", 1)[0].strip()
    lower_attrs = [p.lower() for p in parts[1:]]
    sec = "secure" in lower_attrs
    ho = "httponly" in lower_attrs
    ss = None
    for p in parts[1:]:
        if p.lower().startswith("samesite="):
            ss = p.split("=", 1)[1].strip()
    hardened = sec and ho and (ss in ("Strict", "Lax", "strict", "lax"))
    return {"cookie_name": name, "secure": sec, "http_only": ho, "samesite": ss, "hardened": hardened}


@capability_tool({
    "tool_id": "cybersecurity.supplychain.package_json_pin_audit",
    "name": "npm package.json Unpinned Range & HTTP Registry Auditor",
    "version": "1.0.0",
    "category": "cybersecurity",
    "subcategory": "supply_chain",
    "description": "Inspect package.json dependencies dict for wildcards ('*', 'latest') and insecure git+http:// references.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["npm Supply-Chain Dependency Pinning Hygiene"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["dependencies"],
        "properties": {"dependencies": {"type": "object", "minProperties": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["unpinned_or_insecure", "clean"],
        "properties": {"unpinned_or_insecure": {"type": "array"}, "clean": {"type": "boolean"}},
    },
})
def package_json_pin_audit(dependencies: dict[str, str]) -> dict[str, Any]:
    """Flag wildcard/latest/insecure git+http npm dependency ranges."""
    bad = []
    for pkg, ver in sorted(dependencies.items()):
        v = str(ver).strip()
        if v in ("*", "latest", "") or v.startswith("git+http://") or v.startswith("http://"):
            bad.append({"package": pkg, "spec": v})
    return {"unpinned_or_insecure": bad, "clean": len(bad) == 0}
