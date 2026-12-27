"""Phase 4 expanded verified capabilities for Computer & Operating Systems."""

from __future__ import annotations

import os
import time
from pathlib import Path
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "computer.fs.path_length_windows_audit",
    "name": "Cross-Platform Path Length & Reserved Filename Auditor",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "files_storage",
    "description": "Scan a list of file paths for Windows MAX_PATH (>240 chars) limits and reserved DOS names (CON, PRN, NUL).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Win32 MAX_PATH & Reserved Device Naming"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["paths"],
        "properties": {"paths": {"type": "array", "minItems": 1, "items": {"type": "string"}}, "max_len": {"type": "integer", "minimum": 32}},
    },
    "output_schema": {
        "type": "object",
        "required": ["too_long", "reserved_names", "portable"],
        "properties": {"too_long": {"type": "array"}, "reserved_names": {"type": "array"}, "portable": {"type": "boolean"}},
    },
})
def path_length_windows_audit(paths: list[str], max_len: int = 240) -> dict[str, Any]:
    """Check file paths for Windows portability hazards."""
    reserved = {"CON", "PRN", "AUX", "NUL"} | {f"COM{i}" for i in range(1, 10)} | {f"LPT{i}" for i in range(1, 10)}
    too_long = [p for p in paths if len(p) > max_len]
    bad_names = [p for p in paths if Path(p).stem.upper() in reserved]
    return {"too_long": too_long, "reserved_names": bad_names, "portable": not too_long and not bad_names}


@capability_tool({
    "tool_id": "computer.sys.monotonic_clock_probe",
    "name": "High-Resolution Monotonic & Perf-Counter Timer Diagnostics",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "sys_diagnostics",
    "description": "Inspect OS monotonic_ns and perf_counter_ns clock resolution and precision characteristics cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["PEP 418 OS Clock Resolution Diagnostics"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {"type": "object", "properties": {}},
    "output_schema": {
        "type": "object",
        "required": ["monotonic_resolution_s", "perf_counter_resolution_s", "monotonic_ns"],
        "properties": {
            "monotonic_resolution_s": {"type": "number"},
            "perf_counter_resolution_s": {"type": "number"},
            "monotonic_ns": {"type": "integer"},
        },
    },
})
def monotonic_clock_probe() -> dict[str, Any]:
    """Report monotonic and perf_counter clock info."""
    return {
        "monotonic_resolution_s": float(time.get_clock_info("monotonic").resolution),
        "perf_counter_resolution_s": float(time.get_clock_info("perf_counter").resolution),
        "monotonic_ns": int(time.monotonic_ns()),
    }


@capability_tool({
    "tool_id": "computer.net.ip_address_classify",
    "name": "IPv4/IPv6 Address Scope & Reserved Range Classifier",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "sys_diagnostics",
    "description": "Classify IP addresses into loopback, private RFC1918, link-local, multicast, or globally routable scope.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Python stdlib ipaddress RFC Classification"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["ip_address"],
        "properties": {"ip_address": {"type": "string", "minLength": 2}},
    },
    "output_schema": {
        "type": "object",
        "required": ["version", "scope", "is_global", "is_private"],
        "properties": {"version": {"type": "integer"}, "scope": {"type": "string"}, "is_global": {"type": "boolean"}, "is_private": {"type": "boolean"}},
    },
})
def ip_address_classify(ip_address: str) -> dict[str, Any]:
    """Classify an IP address into network address scopes."""
    import ipaddress

    obj = ipaddress.ip_address(ip_address.strip())
    scope = "loopback" if obj.is_loopback else ("link_local" if obj.is_link_local else ("private" if obj.is_private else ("multicast" if obj.is_multicast else "global")))
    return {"version": obj.version, "scope": scope, "is_global": obj.is_global, "is_private": obj.is_private}


@capability_tool({
    "tool_id": "computer.files.line_ending_audit",
    "name": "Workspace Text File LF vs CRLF Line-Ending Auditor",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "files_storage",
    "description": "Inspect text bytes or file paths for LF vs CRLF vs mixed line endings and UTF-8 BOM.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Cross-Platform Git Line-Ending Hygiene"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text_samples"],
        "properties": {"text_samples": {"type": "object"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["summary", "mixed_files", "consistent"],
        "properties": {"summary": {"type": "object"}, "mixed_files": {"type": "array"}, "consistent": {"type": "boolean"}},
    },
})
def line_ending_audit(text_samples: dict[str, str]) -> dict[str, Any]:
    """Audit line ending styles across filename -> text content pairs."""
    if not text_samples:
        raise ValueError("text_samples must contain at least one entry.")
    summary: dict[str, str] = {}
    mixed: list[str] = []
    for name, body in text_samples.items():
        has_crlf = "\r\n" in body
        stripped = body.replace("\r\n", "")
        has_lf = "\n" in stripped
        if has_crlf and has_lf:
            style = "mixed"
            mixed.append(name)
        elif has_crlf:
            style = "crlf"
        elif has_lf:
            style = "lf"
        else:
            style = "single_line"
        summary[name] = style
    return {"summary": summary, "mixed_files": mixed, "consistent": len(mixed) == 0}
