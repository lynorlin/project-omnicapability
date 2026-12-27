"""DevOps Phase 2C capabilities (SemVer range matching, systemd lint, Prometheus lint, port matrix)."""

from __future__ import annotations

import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "devops.release.semver_range_check",
    "name": "SemVer Version Range Satisfiability Checker",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "cicd_observability",
    "description": "Evaluate whether a semantic version X.Y.Z satisfies ^, ~, >=, <=, >, <, or exact range constraints.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SemVer 2.0.0 Comparator Ranges"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["version", "constraint"],
        "properties": {
            "version": {"type": "string", "pattern": r"^\d+\.\d+\.\d+$"},
            "constraint": {"type": "string", "minLength": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["satisfies"],
        "properties": {"satisfies": {"type": "boolean"}},
    },
})
def semver_range_check(version: str, constraint: str) -> dict[str, Any]:
    vt = tuple(int(x) for x in version.split("."))
    c = constraint.strip()
    if c.startswith("^"):
        b = tuple(int(x) for x in c[1:].split("."))
        upper = (b[0] + 1, 0, 0) if b[0] > 0 else (0, b[1] + 1, 0)
        return {"satisfies": b <= vt < upper}
    if c.startswith("~"):
        b = tuple(int(x) for x in c[1:].split("."))
        return {"satisfies": b <= vt < (b[0], b[1] + 1, 0)}
    for op, fn in ((">=", lambda a, b: a >= b), ("<=", lambda a, b: a <= b), (">", lambda a, b: a > b), ("<", lambda a, b: a < b)):
        if c.startswith(op):
            b = tuple(int(x) for x in c[len(op) :].strip().split("."))
            return {"satisfies": fn(vt, b)}
    b = tuple(int(x) for x in c.lstrip("=").strip().split("."))
    return {"satisfies": vt == b}


@capability_tool({
    "tool_id": "devops.linux.systemd_unit_audit",
    "name": "Systemd Service Unit Hardening Auditor",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "containers_iac",
    "description": "Audit a systemd .service unit file for missing Restart policy, root execution, and sandboxing directives.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["systemd.exec Sandboxing"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["unit_text"],
        "properties": {"unit_text": {"type": "string", "minLength": 10}},
    },
    "output_schema": {
        "type": "object",
        "required": ["findings", "hardened"],
        "properties": {"findings": {"type": "array"}, "hardened": {"type": "boolean"}},
    },
})
def systemd_unit_audit(unit_text: str) -> dict[str, Any]:
    findings: list[str] = []
    if "ExecStart=" not in unit_text:
        findings.append("Missing ExecStart= directive.")
    if "Restart=" not in unit_text:
        findings.append("Missing Restart= policy (e.g. Restart=on-failure).")
    if "User=" not in unit_text:
        findings.append("Missing non-root User= directive.")
    if "NoNewPrivileges=true" not in unit_text:
        findings.append("Add NoNewPrivileges=true under [Service].")
    return {"findings": findings, "hardened": len(findings) == 0}


@capability_tool({
    "tool_id": "devops.observability.prometheus_metric_lint",
    "name": "Prometheus Metric Name & Exposition Linter",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "cicd_observability",
    "description": "Validate Prometheus metric names against naming conventions (snake_case, _total on counters, base units).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Prometheus Metric & Label Naming"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["metric_name", "metric_type"],
        "properties": {
            "metric_name": {"type": "string", "minLength": 2},
            "metric_type": {"type": "string", "enum": ["counter", "gauge", "histogram", "summary"]},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["valid", "warnings"],
        "properties": {"valid": {"type": "boolean"}, "warnings": {"type": "array"}},
    },
})
def prometheus_metric_lint(metric_name: str, metric_type: str) -> dict[str, Any]:
    warnings: list[str] = []
    if not re.match(r"^[a-z_:][a-z0-9_:]*$", metric_name):
        warnings.append("Metric name must use lowercase ASCII letters, digits, underscores, or colons.")
    if metric_type == "counter" and not metric_name.endswith("_total"):
        warnings.append("Counter metrics should end with '_total'.")
    if "ms" in metric_name.lower() or "kilobytes" in metric_name.lower():
        warnings.append("Prefer base SI units ('_seconds', '_bytes') in Prometheus metrics.")
    return {"valid": len(warnings) == 0, "warnings": warnings}


@capability_tool({
    "tool_id": "devops.ops.port_conflict_matrix",
    "name": "Service Port Allocation Conflict Detector",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "capacity_cost",
    "description": "Detect duplicate host port bindings across a list of service definitions.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Host port binding collision detection"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["bindings"],
        "properties": {
            "bindings": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "required": ["service", "port"],
                    "properties": {"service": {"type": "string"}, "port": {"type": "integer", "minimum": 1, "maximum": 65535}},
                },
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["conflicts", "conflict_free"],
        "properties": {"conflicts": {"type": "array"}, "conflict_free": {"type": "boolean"}},
    },
})
def port_conflict_matrix(bindings: list[dict[str, Any]]) -> dict[str, Any]:
    by_port: dict[int, list[str]] = {}
    for b in bindings:
        by_port.setdefault(int(b["port"]), []).append(b["service"])
    conflicts = [{"port": p, "services": svcs} for p, svcs in sorted(by_port.items()) if len(svcs) > 1]
    return {"conflicts": conflicts, "conflict_free": len(conflicts) == 0}
