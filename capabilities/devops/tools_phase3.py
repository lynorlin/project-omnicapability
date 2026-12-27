"""Phase 3 expanded verified capabilities for Cloud & DevOps."""

from __future__ import annotations

import math
import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "devops.k8s.resource_quota_fit",
    "name": "Kubernetes Pod CPU/Memory Request & Overcommit Calculator",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "containers_k8s",
    "description": "Sum Kubernetes Pod container requests/limits and verify node CPU millicores & memory MiB fit cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Kubernetes Resource Management Model"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["pods", "node_cpu_millicores", "node_memory_mib"],
        "properties": {
            "pods": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["name", "cpu_m", "mem_mib", "replicas"]}},
            "node_cpu_millicores": {"type": "integer", "minimum": 100},
            "node_memory_mib": {"type": "integer", "minimum": 128},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["total_cpu_m", "total_mem_mib", "fits_single_node", "nodes_required"],
        "properties": {"total_cpu_m": {"type": "integer"}, "total_mem_mib": {"type": "integer"}, "fits_single_node": {"type": "boolean"}, "nodes_required": {"type": "integer"}},
    },
})
def resource_quota_fit(pods: list[dict[str, Any]], node_cpu_millicores: int, node_memory_mib: int) -> dict[str, Any]:
    """Calculate total Kubernetes cluster resource requirements across pod replicas."""
    cpu = sum(int(p["cpu_m"]) * int(p["replicas"]) for p in pods)
    mem = sum(int(p["mem_mib"]) * int(p["replicas"]) for p in pods)
    nodes = max(math.ceil(cpu / node_cpu_millicores), math.ceil(mem / node_memory_mib))
    return {
        "total_cpu_m": cpu,
        "total_mem_mib": mem,
        "fits_single_node": nodes <= 1,
        "nodes_required": nodes,
    }


@capability_tool({
    "tool_id": "devops.deploy.canary_rollout_steps",
    "name": "Progressive Canary Deployment Schedule Builder",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "cicd_iac",
    "description": "Generate deterministic canary traffic weights (e.g. 5%, 25%, 50%, 100%) and cumulative soak minutes.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Argo Rollouts / Flagger Canary Progression"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["weights_pct", "soak_minutes_per_stage"],
        "properties": {
            "weights_pct": {"type": "array", "minItems": 2, "items": {"type": "integer", "minimum": 1, "maximum": 100}},
            "soak_minutes_per_stage": {"type": "integer", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["stages", "total_rollout_minutes", "ends_at_100"],
        "properties": {"stages": {"type": "array"}, "total_rollout_minutes": {"type": "integer"}, "ends_at_100": {"type": "boolean"}},
    },
})
def canary_rollout_steps(weights_pct: list[int], soak_minutes_per_stage: int) -> dict[str, Any]:
    """Generate progressive deployment canary waves cleanly."""
    if sorted(weights_pct) != weights_pct:
        raise ValueError("Canary weights must be non-decreasing.")
    stages = []
    elapsed = 0
    for idx, w in enumerate(weights_pct, start=1):
        hold = 0 if w == 100 else soak_minutes_per_stage
        stages.append({"stage": idx, "traffic_pct": w, "hold_minutes": hold, "start_minute": elapsed})
        elapsed += hold
    return {"stages": stages, "total_rollout_minutes": elapsed, "ends_at_100": weights_pct[-1] == 100}


@capability_tool({
    "tool_id": "devops.sre.mttr_mtbf_calc",
    "name": "SRE Incident MTTR, MTBF & Availability Calculator",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "observability_ops",
    "description": "Compute Mean Time To Recovery (MTTR), Mean Time Between Failures (MTBF), and uptime percentage.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Google SRE Reliability Availability Metrics"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["observation_hours", "outage_durations_minutes"],
        "properties": {
            "observation_hours": {"type": "number", "minimum": 1},
            "outage_durations_minutes": {"type": "array", "minItems": 1, "items": {"type": "number", "minimum": 0.1}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["mttr_minutes", "mtbf_hours", "availability_pct"],
        "properties": {"mttr_minutes": {"type": "number"}, "mtbf_hours": {"type": "number"}, "availability_pct": {"type": "number"}},
    },
})
def mttr_mtbf_calc(observation_hours: float, outage_durations_minutes: list[float]) -> dict[str, Any]:
    """Calculate MTTR, MTBF, and percentage uptime cleanly."""
    total_min = observation_hours * 60.0
    downtime_min = sum(outage_durations_minutes)
    mttr = downtime_min / len(outage_durations_minutes)
    uptime_hours = max(0.0, (total_min - downtime_min) / 60.0)
    mtbf = uptime_hours / len(outage_durations_minutes)
    avail = ((total_min - downtime_min) / total_min) * 100.0
    return {"mttr_minutes": round(mttr, 2), "mtbf_hours": round(mtbf, 2), "availability_pct": round(avail, 4)}


@capability_tool({
    "tool_id": "devops.docker.image_layer_audit",
    "name": "Dockerfile Multi-Stage & Layer Cache Auditor",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "containers_k8s",
    "description": "Analyze Dockerfile instructions for multi-stage AS builds, non-root USER declaration, and copy-order hygiene.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Docker Multi-Stage & BuildKit Best Practices"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["dockerfile_text"],
        "properties": {"dockerfile_text": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["stage_count", "is_multistage", "sets_nonroot_user", "uses_latest_tag"],
        "properties": {
            "stage_count": {"type": "integer"},
            "is_multistage": {"type": "boolean"},
            "sets_nonroot_user": {"type": "boolean"},
            "uses_latest_tag": {"type": "boolean"},
        },
    },
})
def image_layer_audit(dockerfile_text: str) -> dict[str, Any]:
    """Audit Dockerfile stages, tags, and non-root USER usage."""
    from_lines = re.findall(r"^\s*FROM\s+(\S+)", dockerfile_text, re.IGNORECASE | re.MULTILINE)
    user_lines = re.findall(r"^\s*USER\s+(\S+)", dockerfile_text, re.IGNORECASE | re.MULTILINE)
    uses_latest = any(img.endswith(":latest") or ":" not in img for img in from_lines)
    nonroot = any(u.lower() not in ("root", "0") for u in user_lines)
    return {
        "stage_count": len(from_lines),
        "is_multistage": len(from_lines) >= 2,
        "sets_nonroot_user": nonroot,
        "uses_latest_tag": uses_latest,
    }


@capability_tool({
    "tool_id": "devops.release.changelog_semver_check",
    "name": "Conventional Commits Release Bump Calculator",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "cicd_iac",
    "description": "Inspect commit titles against Conventional Commits 1.0 to determine major/minor/patch SemVer bump.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Conventional Commits 1.0.0 Specification"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["commits"],
        "properties": {"commits": {"type": "array", "minItems": 1, "items": {"type": "string"}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["recommended_bump", "feat_count", "fix_count", "breaking_count"],
        "properties": {
            "recommended_bump": {"type": "string"},
            "feat_count": {"type": "integer"},
            "fix_count": {"type": "integer"},
            "breaking_count": {"type": "integer"},
        },
    },
})
def changelog_semver_check(commits: list[str]) -> dict[str, Any]:
    """Recommend SemVer bump tier from commit messages."""
    breaking = sum(1 for c in commits if "BREAKING CHANGE" in c or re.match(r"^[a-z]+(?:\([^)]+\))?!:", c))
    feats = sum(1 for c in commits if re.match(r"^feat(?:\([^)]+\))?!?:", c))
    fixes = sum(1 for c in commits if re.match(r"^fix(?:\([^)]+\))?!?:", c))
    bump = "major" if breaking > 0 else ("minor" if feats > 0 else ("patch" if fixes > 0 else "none"))
    return {"recommended_bump": bump, "feat_count": feats, "fix_count": fixes, "breaking_count": breaking}
