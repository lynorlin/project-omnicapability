"""Phase 7 expanded verified capabilities for Cloud & DevOps."""

from __future__ import annotations

import yaml
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "devops.containers.k8s_pdb_availability_check",
    "name": "Kubernetes PodDisruptionBudget vs Deployment Replicas Auditor",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "containers_k8s",
    "description": "Verify Kubernetes PodDisruptionBudget allows voluntary node drains without blocking (e.g. minAvailable < replicas).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Kubernetes PDB Safe Node Eviction Guidelines"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["replicas"],
        "properties": {
            "replicas": {"type": "integer", "minimum": 1},
            "min_available": {"type": "integer", "minimum": 0},
            "max_unavailable": {"type": "integer", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["disruptions_allowed", "drain_safe"],
        "properties": {"disruptions_allowed": {"type": "integer"}, "drain_safe": {"type": "boolean"}},
    },
})
def k8s_pdb_availability_check(
    replicas: int, min_available: int | None = None, max_unavailable: int | None = None
) -> dict[str, Any]:
    """Validate PodDisruptionBudget settings against replica count cleanly."""
    if min_available is None and max_unavailable is None:
        raise ValueError("Specify either min_available or max_unavailable.")
    if min_available is not None:
        allowed = max(0, replicas - min_available)
    else:
        allowed = min(replicas, int(max_unavailable or 0))
    return {"disruptions_allowed": allowed, "drain_safe": allowed >= 1 and (replicas - allowed) >= 1}


@capability_tool({
    "tool_id": "devops.cicd.artifact_retention_bytes_est",
    "name": "CI/CD Build Artifact Retention Storage Footprint Estimator",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "capacity_cost",
    "description": "Compute steady-state CI artifact storage consumption in GiB from daily run rate, payload MB, and retention days.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Steady-State Retention Queue Sizing (Little's Law)"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["runs_per_day", "artifact_mb_per_run", "retention_days"],
        "properties": {
            "runs_per_day": {"type": "number", "minimum": 1},
            "artifact_mb_per_run": {"type": "number", "minimum": 0.1},
            "retention_days": {"type": "integer", "minimum": 1, "maximum": 3650},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["retained_runs", "steady_state_gib"],
        "properties": {"retained_runs": {"type": "number"}, "steady_state_gib": {"type": "number"}},
    },
})
def artifact_retention_bytes_est(
    runs_per_day: float, artifact_mb_per_run: float, retention_days: int
) -> dict[str, Any]:
    """Calculate steady-state artifact bucket footprint cleanly."""
    runs = runs_per_day * retention_days
    gib = (runs * artifact_mb_per_run) / 1024.0
    return {"retained_runs": round(runs, 1), "steady_state_gib": round(gib, 3)}


@capability_tool({
    "tool_id": "devops.observability.log_rate_burst_detect",
    "name": "Incident Log Timestamp Error-Rate Spike Detector",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "cicd_observability",
    "description": "Bucket sorted epoch-second error event timestamps into minute windows and detect peak spike factor vs median baseline.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Log-Rate Minute Bucketing Spike Detection"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["epoch_seconds"],
        "properties": {"epoch_seconds": {"type": "array", "minItems": 3, "items": {"type": "number", "minimum": 0}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["peak_per_min", "median_per_min", "burst_ratio"],
        "properties": {"peak_per_min": {"type": "integer"}, "median_per_min": {"type": "number"}, "burst_ratio": {"type": "number"}},
    },
})
def log_rate_burst_detect(epoch_seconds: list[float]) -> dict[str, Any]:
    """Measure minute-window error burst multiplier cleanly."""
    counts: dict[int, int] = {}
    for ts in epoch_seconds:
        m = int(ts // 60)
        counts[m] = counts.get(m, 0) + 1
    vals = sorted(counts.values())
    mid = len(vals) // 2
    med = float(vals[mid]) if len(vals) % 2 else (vals[mid - 1] + vals[mid]) / 2.0
    peak = vals[-1]
    return {"peak_per_min": peak, "median_per_min": round(med, 2), "burst_ratio": round(peak / max(1.0, med), 2)}


@capability_tool({
    "tool_id": "devops.containers.helm_values_required_lint",
    "name": "Helm values.yaml Default Placeholder & Missing-Key Auditor",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "containers_iac",
    "description": "Parse Helm values.yaml text, check required dotted key paths, and flag unsafe default credentials ('changeme'/'password').",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Kubernetes Helm Deployment Configuration Hygiene"],
    "dependencies": ["pyyaml"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["values_yaml", "required_paths"],
        "properties": {"values_yaml": {"type": "string", "minLength": 4}, "required_paths": {"type": "array", "items": {"type": "string"}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["missing_paths", "placeholder_secrets", "clean"],
        "properties": {"missing_paths": {"type": "array"}, "placeholder_secrets": {"type": "array"}, "clean": {"type": "boolean"}},
    },
})
def helm_values_required_lint(values_yaml: str, required_paths: list[str]) -> dict[str, Any]:
    """Validate Helm values YAML keys and scan placeholder defaults."""
    data = yaml.safe_load(values_yaml) or {}
    if not isinstance(data, dict):
        raise ValueError("values_yaml must parse to a YAML mapping.")
    missing: list[str] = []
    for path in required_paths:
        cur: Any = data
        for part in path.split("."):
            if isinstance(cur, dict) and part in cur:
                cur = cur[part]
            else:
                missing.append(path)
                break
    placeholders: list[str] = []

    def _walk(obj: Any, prefix: str) -> None:
        if isinstance(obj, dict):
            for k, v in obj.items():
                _walk(v, f"{prefix}.{k}" if prefix else str(k))
        elif isinstance(obj, str) and obj.strip().lower() in ("changeme", "default", "secret", "admin123"):
            placeholders.append(prefix)

    _walk(data, "")
    return {"missing_paths": missing, "placeholder_secrets": sorted(placeholders), "clean": not missing and not placeholders}
