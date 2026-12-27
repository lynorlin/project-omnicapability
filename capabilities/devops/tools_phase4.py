"""Phase 4 expanded verified capabilities for Cloud & DevOps."""

from __future__ import annotations

import math
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "devops.k8s.hpa_autoscale_sim",
    "name": "Kubernetes HPA Desired Replicas Autoscale Calculator",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "containers_k8s",
    "description": "Simulate Kubernetes HorizontalPodAutoscaler target replica scaling with 10% deadband tolerance.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Kubernetes HPA Algorithm Specification"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["current_replicas", "current_util_pct", "target_util_pct", "min_replicas", "max_replicas"],
        "properties": {
            "current_replicas": {"type": "integer", "minimum": 1},
            "current_util_pct": {"type": "number", "minimum": 0},
            "target_util_pct": {"type": "number", "minimum": 1},
            "min_replicas": {"type": "integer", "minimum": 1},
            "max_replicas": {"type": "integer", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["desired_replicas", "scaled", "utilization_ratio"],
        "properties": {"desired_replicas": {"type": "integer"}, "scaled": {"type": "boolean"}, "utilization_ratio": {"type": "number"}},
    },
})
def hpa_autoscale_sim(
    current_replicas: int,
    current_util_pct: float,
    target_util_pct: float,
    min_replicas: int,
    max_replicas: int,
) -> dict[str, Any]:
    """Compute Kubernetes HPA scaling decision cleanly."""
    if min_replicas > max_replicas:
        raise ValueError("min_replicas cannot exceed max_replicas.")
    ratio = current_util_pct / target_util_pct
    if abs(1.0 - ratio) <= 0.10:
        desired = max(min_replicas, min(max_replicas, current_replicas))
    else:
        raw = math.ceil(current_replicas * ratio)
        desired = max(min_replicas, min(max_replicas, raw))
    return {"desired_replicas": desired, "scaled": desired != current_replicas, "utilization_ratio": round(ratio, 4)}


@capability_tool({
    "tool_id": "devops.ci.matrix_job_count",
    "name": "CI Build Matrix Expansion & Runner Wave Estimator",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "cicd_iac",
    "description": "Expand axis combinations across OS/language/arch CI matrices minus exclusions and estimate total runner minutes.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["GitHub Actions Strategy Matrix Sizing"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["axes"],
        "properties": {
            "axes": {"type": "object"},
            "exclude_count": {"type": "integer", "minimum": 0},
            "avg_job_minutes": {"type": "number", "minimum": 0.1},
            "concurrent_runners": {"type": "integer", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["total_jobs", "estimated_wall_minutes"],
        "properties": {"total_jobs": {"type": "integer"}, "estimated_wall_minutes": {"type": "number"}},
    },
})
def matrix_job_count(
    axes: dict[str, list[Any]],
    exclude_count: int = 0,
    avg_job_minutes: float = 3.0,
    concurrent_runners: int = 4,
) -> dict[str, Any]:
    """Calculate CI matrix job explosion and runner wave duration."""
    if not axes:
        raise ValueError("axes must contain at least one matrix dimension.")
    total = 1
    for vals in axes.values():
        total *= max(1, len(vals))
    jobs = max(0, total - exclude_count)
    waves = math.ceil(jobs / concurrent_runners)
    return {"total_jobs": jobs, "estimated_wall_minutes": round(waves * avg_job_minutes, 2)}


@capability_tool({
    "tool_id": "devops.slo.burn_rate_alert",
    "name": "SRE Multi-Window SLO Error Budget Burn-Rate Evaluator",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "observability_ops",
    "description": "Compute current error budget burn rate relative to 30-day SLO target and classify page/ticket severity.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Google SRE Workbook Ch.5 Multiwindow Burn-Rate Alerts"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["slo_target_pct", "observed_error_rate"],
        "properties": {
            "slo_target_pct": {"type": "number", "minimum": 90.0, "maximum": 99.999},
            "observed_error_rate": {"type": "number", "minimum": 0.0, "maximum": 1.0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["error_budget", "burn_rate", "alert_tier"],
        "properties": {"error_budget": {"type": "number"}, "burn_rate": {"type": "number"}, "alert_tier": {"type": "string"}},
    },
})
def burn_rate_alert(slo_target_pct: float, observed_error_rate: float) -> dict[str, Any]:
    """Evaluate SRE SLO burn rate alert urgency."""
    budget = max(1e-7, 1.0 - (slo_target_pct / 100.0))
    burn = observed_error_rate / budget
    tier = "page_critical" if burn >= 14.4 else ("page_high" if burn >= 6.0 else ("ticket" if burn >= 1.0 else "ok"))
    return {"error_budget": round(budget, 6), "burn_rate": round(burn, 3), "alert_tier": tier}


@capability_tool({
    "tool_id": "devops.backup.rpo_rto_verify",
    "name": "Disaster Recovery RPO & RTO SLA Compliance Checker",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "observability_ops",
    "description": "Verify backup frequency and archive restore time (size / throughput + startup) satisfy declared RPO/RTO SLAs.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Disaster Recovery RPO/RTO Verification"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["backup_interval_min", "snapshot_gb", "restore_mb_per_sec", "target_rpo_min", "target_rto_min"],
        "properties": {
            "backup_interval_min": {"type": "number", "minimum": 1},
            "snapshot_gb": {"type": "number", "minimum": 0.1},
            "restore_mb_per_sec": {"type": "number", "minimum": 1},
            "target_rpo_min": {"type": "number", "minimum": 1},
            "target_rto_min": {"type": "number", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["actual_rpo_min", "estimated_rto_min", "rpo_met", "rto_met"],
        "properties": {
            "actual_rpo_min": {"type": "number"},
            "estimated_rto_min": {"type": "number"},
            "rpo_met": {"type": "boolean"},
            "rto_met": {"type": "boolean"},
        },
    },
})
def rpo_rto_verify(
    backup_interval_min: float,
    snapshot_gb: float,
    restore_mb_per_sec: float,
    target_rpo_min: float,
    target_rto_min: float,
    boot_overhead_min: float = 5.0,
) -> dict[str, Any]:
    """Validate DR backup interval and restore transfer bandwidth against SLA."""
    est_rto = ((snapshot_gb * 1024.0) / restore_mb_per_sec) / 60.0 + boot_overhead_min
    return {
        "actual_rpo_min": round(backup_interval_min, 2),
        "estimated_rto_min": round(est_rto, 2),
        "rpo_met": backup_interval_min <= target_rpo_min,
        "rto_met": est_rto <= target_rto_min,
    }
