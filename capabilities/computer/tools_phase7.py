"""Phase 7 expanded verified capabilities for Computer & Operating Systems."""

from __future__ import annotations

import ipaddress
import os
import platform
import struct
import time
from pathlib import Path
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "computer.system.cpu_core_topology_probe",
    "name": "Local CPU Logical Core Count & Pointer Architecture Probe",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "system_inspection",
    "description": "Report host logical CPU count, Python pointer width (32/64-bit), machine ISA, and OS release cleanly read-only.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Cross-Platform Python stdlib os/platform Inspection"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {"type": "object", "properties": {"include_machine": {"type": "boolean"}}},
    "output_schema": {
        "type": "object",
        "required": ["logical_cpus", "pointer_bits", "os_name"],
        "properties": {"logical_cpus": {"type": "integer"}, "pointer_bits": {"type": "integer"}, "os_name": {"type": "string"}},
    },
})
def cpu_core_topology_probe(include_machine: bool = True) -> dict[str, Any]:
    """Read local CPU count and pointer architecture safely."""
    res: dict[str, Any] = {
        "logical_cpus": os.cpu_count() or 1,
        "pointer_bits": struct.calcsize("P") * 8,
        "os_name": platform.system(),
    }
    if include_machine:
        res["machine_isa"] = platform.machine()
    return res


@capability_tool({
    "tool_id": "computer.filesystem.stale_lockfile_scan",
    "name": "Read-Only Stale .lock / .pid Lockfile Age Auditor",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "filesystem_utilities",
    "description": "Scan a directory tree read-only for leftover .lock or .pid files older than max_age_hours without deleting them.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Safe Non-Destructive Stale Lockfile Inspection"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["root_path"],
        "properties": {"root_path": {"type": "string", "minLength": 1}, "max_age_hours": {"type": "number", "minimum": 0}},
    },
    "output_schema": {
        "type": "object",
        "required": ["stale_lockfiles", "stale_count"],
        "properties": {"stale_lockfiles": {"type": "array"}, "stale_count": {"type": "integer"}},
    },
})
def stale_lockfile_scan(root_path: str, max_age_hours: float = 24.0) -> dict[str, Any]:
    """Locate aged .lock/.pid files read-only inside root_path."""
    root = Path(root_path)
    if not root.is_dir():
        raise FileNotFoundError(f"Directory not found: {root_path}")
    now = time.time()
    cutoff = max_age_hours * 3600.0
    found = []
    for p in root.rglob("*"):
        if p.is_file() and p.suffix.lower() in (".lock", ".pid", ".lck"):
            age_h = (now - p.stat().st_mtime) / 3600.0
            if (now - p.stat().st_mtime) >= cutoff:
                found.append({"path": str(p.relative_to(root)), "age_hours": round(age_h, 2)})
    return {"stale_lockfiles": sorted(found, key=lambda x: x["path"]), "stale_count": len(found)}


@capability_tool({
    "tool_id": "computer.filesystem.largest_files_top_n",
    "name": "Directory Top-N Largest Disk Consumers Profiler",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "filesystem_utilities",
    "description": "Report the N largest files inside a directory tree with exact byte and MiB sizes cleanly read-only.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Disk Footprint Heavy-Hitter Inspection"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["root_path"],
        "properties": {"root_path": {"type": "string", "minLength": 1}, "top_n": {"type": "integer", "minimum": 1, "maximum": 50}},
    },
    "output_schema": {
        "type": "object",
        "required": ["top_files", "scanned_count"],
        "properties": {"top_files": {"type": "array"}, "scanned_count": {"type": "integer"}},
    },
})
def largest_files_top_n(root_path: str, top_n: int = 5) -> dict[str, Any]:
    """Rank top-N largest files under root_path safely read-only."""
    root = Path(root_path)
    if not root.is_dir():
        raise FileNotFoundError(f"Directory not found: {root_path}")
    items = [(p.stat().st_size, str(p.relative_to(root))) for p in root.rglob("*") if p.is_file()]
    items.sort(reverse=True)
    return {
        "top_files": [{"path": rel, "bytes": sz, "mib": round(sz / (1024 * 1024), 4)} for sz, rel in items[:top_n]],
        "scanned_count": len(items),
    }


@capability_tool({
    "tool_id": "computer.system.cidr_subnet_hosts_calc",
    "name": "IPv4/IPv6 CIDR Subnet Boundary & Host Capacity Calculator",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "system_inspection",
    "description": "Compute network address, broadcast/last address, prefix length, and usable host capacity for any IPv4/IPv6 CIDR block.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RFC 4632 CIDR Address Subnetting"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["cidr"],
        "properties": {"cidr": {"type": "string", "minLength": 3}},
    },
    "output_schema": {
        "type": "object",
        "required": ["network_address", "broadcast_address", "prefix_len", "total_addresses"],
        "properties": {
            "network_address": {"type": "string"},
            "broadcast_address": {"type": "string"},
            "prefix_len": {"type": "integer"},
            "total_addresses": {"type": "integer"},
        },
    },
})
def cidr_subnet_hosts_calc(cidr: str) -> dict[str, Any]:
    """Calculate exact CIDR subnet boundaries via Python ipaddress."""
    net = ipaddress.ip_network(cidr.strip(), strict=False)
    return {
        "network_address": str(net.network_address),
        "broadcast_address": str(net.broadcast_address),
        "prefix_len": int(net.prefixlen),
        "total_addresses": int(net.num_addresses),
    }
