"""Phase 6 expanded verified capabilities for Computer & Operating Systems."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "computer.fs.zero_byte_empty_scan",
    "name": "Zero-Byte File & Empty Directory Scanner",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "files_storage",
    "description": "Scan a directory tree read-only for 0-byte empty files and empty folders cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Safe Read-Only Empty Artifact Discovery"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["root_path"],
        "properties": {"root_path": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["zero_byte_files", "empty_dirs"],
        "properties": {"zero_byte_files": {"type": "array"}, "empty_dirs": {"type": "array"}},
    },
})
def zero_byte_empty_scan(root_path: str) -> dict[str, Any]:
    """Identify zero-byte files and empty subdirectories without mutating disk."""
    root = Path(root_path)
    if not root.is_dir():
        raise FileNotFoundError(f"Directory not found: {root_path}")
    zeros = [str(p) for p in root.rglob("*") if p.is_file() and p.stat().st_size == 0]
    empties = [str(p) for p in root.rglob("*") if p.is_dir() and not any(p.iterdir())]
    return {"zero_byte_files": sorted(zeros), "empty_dirs": sorted(empties)}


@capability_tool({
    "tool_id": "computer.sys.mac_address_normalize",
    "name": "IEEE 802 MAC Address Validator & Format Normalizer",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "sys_diagnostics",
    "description": "Validate and normalize colon/hyphen/Cisco-dot MAC addresses into canonical colon format and check unicast/multicast bits.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["IEEE 802 EUI-48 Address Notation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["mac"],
        "properties": {"mac": {"type": "string", "minLength": 12}},
    },
    "output_schema": {
        "type": "object",
        "required": ["canonical_colon", "oui_prefix", "is_unicast", "is_universally_administered"],
        "properties": {
            "canonical_colon": {"type": "string"},
            "oui_prefix": {"type": "string"},
            "is_unicast": {"type": "boolean"},
            "is_universally_administered": {"type": "boolean"},
        },
    },
})
def mac_address_normalize(mac: str) -> dict[str, Any]:
    """Parse and inspect IEEE 802 EUI-48 MAC hardware address bits."""
    hex_digits = re.sub(r"[^0-9A-Fa-f]", "", mac)
    if len(hex_digits) != 12:
        raise ValueError(f"Expected 12 hex digits in MAC address, got {mac!r}")
    octets = [hex_digits[i : i + 2].upper() for i in range(0, 12, 2)]
    first = int(octets[0], 16)
    return {
        "canonical_colon": ":".join(octets),
        "oui_prefix": ":".join(octets[:3]),
        "is_unicast": (first & 0x01) == 0,
        "is_universally_administered": (first & 0x02) == 0,
    }


@capability_tool({
    "tool_id": "computer.net.uri_query_sanitize",
    "name": "Log-Safe URI Sensitive Query Parameter Redactor",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "sys_diagnostics",
    "description": "Redact sensitive query parameters (token, api_key, sig, secret, password, code) from URLs before logging.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Credential-Safe URL Telemetry Sanitization"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["url"],
        "properties": {"url": {"type": "string", "minLength": 4}},
    },
    "output_schema": {
        "type": "object",
        "required": ["sanitized_url", "redacted_keys"],
        "properties": {"sanitized_url": {"type": "string"}, "redacted_keys": {"type": "array", "items": {"type": "string"}}},
    },
})
def uri_query_sanitize(url: str) -> dict[str, Any]:
    """Mask sensitive query parameters inside URL strings cleanly."""
    p = urlparse(url.strip())
    sens = re.compile(r"(token|key|sig|secret|pass|auth|code)", re.IGNORECASE)
    redacted: list[str] = []
    pairs = []
    for k, v in parse_qsl(p.query, keep_blank_values=True):
        if sens.search(k):
            redacted.append(k)
            pairs.append((k, "REDACTED"))
        else:
            pairs.append((k, v))
    clean = urlunparse((p.scheme, p.netloc, p.path, p.params, urlencode(pairs), p.fragment))
    return {"sanitized_url": clean, "redacted_keys": sorted(set(redacted))}


@capability_tool({
    "tool_id": "computer.diagnostics.small_file_fragment_ratio",
    "name": "Directory Small-File Fragmentation & Block Efficiency Audit",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "files_storage",
    "description": "Measure share of tiny files (<4 KiB cluster block) and average file size across a directory cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["4KiB Filesystem Block Slack & Small-File Profiling"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["root_path"],
        "properties": {"root_path": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["file_count", "avg_bytes", "tiny_under_4k_pct"],
        "properties": {"file_count": {"type": "integer"}, "avg_bytes": {"type": "number"}, "tiny_under_4k_pct": {"type": "number"}},
    },
})
def small_file_fragment_ratio(root_path: str) -> dict[str, Any]:
    """Compute tiny-file (<4KB) distribution across workspace files."""
    root = Path(root_path)
    if not root.is_dir():
        raise FileNotFoundError(f"Directory not found: {root_path}")
    sizes = [p.stat().st_size for p in root.rglob("*") if p.is_file() and ".git" not in p.parts]
    if not sizes:
        return {"file_count": 0, "avg_bytes": 0.0, "tiny_under_4k_pct": 0.0}
    tiny = sum(1 for s in sizes if s < 4096)
    return {
        "file_count": len(sizes),
        "avg_bytes": round(sum(sizes) / len(sizes), 2),
        "tiny_under_4k_pct": round((tiny / len(sizes)) * 100.0, 2),
    }
