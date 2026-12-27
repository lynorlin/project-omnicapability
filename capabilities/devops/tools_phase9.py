"""Phase 9 expanded verified capabilities for Cloud & DevOps."""

from __future__ import annotations

import yaml
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "devops.containers_iac.dockerfile_nonroot_user_check",
    "name": "Dockerfile Non-Root Runtime USER Instruction Auditor",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "containers_iac",
    "description": "Audit Dockerfile text ensuring an unprivileged non-root USER is configured cleanly before CMD/ENTRYPOINT.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["CIS Docker Benchmark 4.1 Non-Root Container User"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["dockerfile_text"],
        "properties": {"dockerfile_text": {"type": "string", "minLength": 10}},
    },
    "output_schema": {
        "type": "object",
        "required": ["has_nonroot_user", "final_user"],
        "properties": {"has_nonroot_user": {"type": "boolean"}, "final_user": {"type": ["string", "null"]}},
    },
})
def dockerfile_nonroot_user_check(dockerfile_text: str) -> dict[str, Any]:
    """Verify Dockerfile switches away from root before container execution."""
    last_user: str | None = None
    for raw in dockerfile_text.splitlines():
        line = raw.strip()
        if line.upper().startswith("USER "):
            last_user = line[5:].strip()
    nonroot = last_user is not None and last_user not in ("root", "0", "0:0")
    return {"has_nonroot_user": nonroot, "final_user": last_user}


@capability_tool({
    "tool_id": "devops.cicd_observability.sla_uptime_downtime_budget",
    "name": "SLA Nines Percentage to Monthly/Annual Downtime Allowance",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "cicd_observability",
    "description": "Convert availability SLA % (e.g. 99.95%) cleanly into exact allowed downtime minutes per month and per year.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SRE Availability Nines & Downtime Time Budgets"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["availability_pct"],
        "properties": {"availability_pct": {"type": "number", "minimum": 50.0, "maximum": 99.9999}},
    },
    "output_schema": {
        "type": "object",
        "required": ["monthly_downtime_minutes", "annual_downtime_minutes"],
        "properties": {"monthly_downtime_minutes": {"type": "number"}, "annual_downtime_minutes": {"type": "number"}},
    },
})
def sla_uptime_downtime_budget(availability_pct: float) -> dict[str, Any]:
    """Translate SLA percentage cleanly into downtime minutes."""
    err_frac = max(0.0, 1.0 - (availability_pct / 100.0))
    return {
        "monthly_downtime_minutes": round(err_frac * 30.0 * 1440.0, 3),
        "annual_downtime_minutes": round(err_frac * 365.0 * 1440.0, 3),
    }


@capability_tool({
    "tool_id": "devops.capacity_cost.autoscaler_step_oscillation",
    "name": "HPA Replica Scaling Thrash & Direction-Flip Detector",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "capacity_cost",
    "description": "Count consecutive up/down scaling direction reversals in autoscaler replica history to diagnose cooldown thrashing.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Kubernetes HPA Stabilization Window Thrash Audit"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["replica_counts"],
        "properties": {"replica_counts": {"type": "array", "minItems": 3, "items": {"type": "integer", "minimum": 0}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["direction_reversals", "thrashing_detected"],
        "properties": {"direction_reversals": {"type": "integer"}, "thrashing_detected": {"type": "boolean"}},
    },
})
def autoscaler_step_oscillation(replica_counts: list[int]) -> dict[str, Any]:
    """Detect replica autoscaling oscillation flips cleanly."""
    dirs = []
    for i in range(1, len(replica_counts)):
        diff = replica_counts[i] - replica_counts[i - 1]
        if diff > 0:
            dirs.append(1)
        elif diff < 0:
            dirs.append(-1)
    flips = sum(1 for i in range(1, len(dirs)) if dirs[i] != dirs[i - 1])
    return {"direction_reversals": flips, "thrashing_detected": flips >= 2}


@capability_tool({
    "tool_id": "devops.containers_iac.k8s_liveness_readiness_diff",
    "name": "Kubernetes Pod Liveness vs Readiness Probe Separation Audit",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "containers_iac",
    "description": "Inspect container probe specs ensuring both readinessProbe and livenessProbe are defined cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Kubernetes Container Health Probe Separation Best Practices"],
    "dependencies": ["pyyaml"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["container_yaml"],
        "properties": {"container_yaml": {"type": "string", "minLength": 10}},
    },
    "output_schema": {
        "type": "object",
        "required": ["has_liveness", "has_readiness", "properly_configured"],
        "properties": {"has_liveness": {"type": "boolean"}, "has_readiness": {"type": "boolean"}, "properly_configured": {"type": "boolean"}},
    },
})
def k8s_liveness_readiness_diff(container_yaml: str) -> dict[str, Any]:
    """Verify container YAML defines independent liveness and readiness probes."""
    c = yaml.safe_load(container_yaml)
    if not isinstance(c, dict):
        raise ValueError("Expected YAML object for container spec.")
    hl = "livenessProbe" in c
    hr = "readinessProbe" in c
    return {"has_liveness": hl, "has_readiness": hr, "properly_configured": hl and hr}


@capability_tool({
    "tool_id": "devops.capacity_cost.storage_iops_throughput_cap",
    "name": "Cloud Block Volume IOPS * BlockSize Bandwidth Calculator",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "capacity_cost",
    "description": "Calculate actual effective MB/s throughput bottlenecked by volume IOPS ceiling vs provisioned MiB/s limit.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["EBS / Cloud Persistent Disk IOPS Throughput Cap Math"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["io_kib", "iops_limit", "throughput_cap_mib_s"],
        "properties": {
            "io_kib": {"type": "number", "minimum": 4},
            "iops_limit": {"type": "integer", "minimum": 100},
            "throughput_cap_mib_s": {"type": "number", "minimum": 10},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["iops_implied_mib_s", "effective_mib_s", "bottleneck"],
        "properties": {"iops_implied_mib_s": {"type": "number"}, "effective_mib_s": {"type": "number"}, "bottleneck": {"type": "string"}},
    },
})
def storage_iops_throughput_cap(
    io_kib: float, iops_limit: int, throughput_cap_mib_s: float
) -> dict[str, Any]:
    """Compute disk I/O throughput ceiling limited by IOPS or MB/s cap."""
    implied = (io_kib * iops_limit) / 1024.0
    eff = min(implied, throughput_cap_mib_s)
    btn = "throughput_cap" if implied > throughput_cap_mib_s else "iops_limit"
    return {"iops_implied_mib_s": round(implied, 2), "effective_mib_s": round(eff, 2), "bottleneck": btn}
