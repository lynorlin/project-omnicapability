"""Cloud and DevOps department capabilities (Dockerfile, Compose, K8s, GitHub Actions, SLOs)."""

from __future__ import annotations

import re
from typing import Any

import yaml

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "devops.containers.dockerfile_lint",
    "name": "Dockerfile Best-Practice & Security Linter",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "containers_iac",
    "description": "Lint a Dockerfile for unpinned :latest tags, root execution, ADD misuse, and missing HEALTHCHECK.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Docker Security Best Practices"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["dockerfile"],
        "properties": {"dockerfile": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["findings", "passed"],
        "properties": {"findings": {"type": "array"}, "passed": {"type": "boolean"}},
    },
})
def dockerfile_lint(dockerfile: str) -> dict[str, Any]:
    findings: list[dict[str, str]] = []
    lines = [ln.strip() for ln in dockerfile.splitlines() if ln.strip() and not ln.strip().startswith("#")]
    has_user = False
    has_health = False
    for ln in lines:
        up = ln.upper()
        if up.startswith("FROM ") and (":latest" in ln or ":" not in ln.split()[1]):
            findings.append({"rule": "pinned-base-image", "message": f"Pin explicit version tag in '{ln}'."})
        if up.startswith("ADD ") and "http" not in ln.lower():
            findings.append({"rule": "prefer-copy", "message": "Use COPY instead of ADD for local files."})
        if up.startswith("USER ") and "root" not in ln.lower():
            has_user = True
        if up.startswith("HEALTHCHECK "):
            has_health = True
    if not has_user:
        findings.append({"rule": "non-root-user", "message": "Specify a non-root USER instruction."})
    if not has_health:
        findings.append({"rule": "healthcheck", "message": "Consider adding a HEALTHCHECK instruction."})
    return {"findings": findings, "passed": len(findings) == 0}


@capability_tool({
    "tool_id": "devops.containers.compose_audit",
    "name": "Docker Compose Configuration Auditor",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "containers_iac",
    "description": "Parse docker-compose YAML and flag privileged services, host networking, and missing restart policies.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Compose Specification"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["compose_yaml"],
        "properties": {"compose_yaml": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["services", "findings"],
        "properties": {"services": {"type": "array"}, "findings": {"type": "array"}},
    },
})
def compose_audit(compose_yaml: str) -> dict[str, Any]:
    doc = yaml.safe_load(compose_yaml) or {}
    services = doc.get("services", {}) if isinstance(doc, dict) else {}
    findings: list[dict[str, str]] = []
    for svc_name, cfg in services.items():
        if not isinstance(cfg, dict):
            continue
        if cfg.get("privileged") is True:
            findings.append({"service": svc_name, "issue": "Container runs with privileged: true."})
        if cfg.get("network_mode") == "host":
            findings.append({"service": svc_name, "issue": "Container shares host network namespace."})
        if "restart" not in cfg and "deploy" not in cfg:
            findings.append({"service": svc_name, "issue": "Missing explicit restart policy."})
    return {"services": list(services.keys()), "findings": findings}


@capability_tool({
    "tool_id": "devops.kubernetes.manifest_audit",
    "name": "Kubernetes Workload Hardening Auditor",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "containers_iac",
    "description": "Audit Kubernetes Deployment/Pod YAML for missing CPU/memory limits, latest image tags, and runAsNonRoot.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Kubernetes Pod Security Standards"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["manifest_yaml"],
        "properties": {"manifest_yaml": {"type": "string", "minLength": 10}},
    },
    "output_schema": {
        "type": "object",
        "required": ["findings", "compliant"],
        "properties": {"findings": {"type": "array"}, "compliant": {"type": "boolean"}},
    },
})
def k8s_manifest_audit(manifest_yaml: str) -> dict[str, Any]:
    doc = yaml.safe_load(manifest_yaml) or {}
    spec = doc.get("spec", {})
    pod_spec = spec.get("template", {}).get("spec", spec)
    findings: list[str] = []
    for c in pod_spec.get("containers", []):
        cname = c.get("name", "unnamed")
        img = c.get("image", "")
        if img.endswith(":latest") or ":" not in img:
            findings.append(f"Container '{cname}' uses unpinned image '{img}'.")
        limits = c.get("resources", {}).get("limits", {})
        if not limits.get("cpu") or not limits.get("memory"):
            findings.append(f"Container '{cname}' lacks cpu/memory resource limits.")
        sec = c.get("securityContext", {})
        if not sec.get("runAsNonRoot"):
            findings.append(f"Container '{cname}' should set securityContext.runAsNonRoot: true.")
    return {"findings": findings, "compliant": len(findings) == 0}


@capability_tool({
    "tool_id": "devops.cicd.gha_workflow_audit",
    "name": "GitHub Actions Workflow Security Linter",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "cicd_observability",
    "description": "Audit GitHub Actions YAML for unpinned third-party actions, missing top-level permissions, and pull_request_target risk.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["GitHub Actions Security Hardening"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["workflow_yaml"],
        "properties": {"workflow_yaml": {"type": "string", "minLength": 10}},
    },
    "output_schema": {
        "type": "object",
        "required": ["findings", "secure"],
        "properties": {"findings": {"type": "array"}, "secure": {"type": "boolean"}},
    },
})
def gha_workflow_audit(workflow_yaml: str) -> dict[str, Any]:
    doc = yaml.safe_load(workflow_yaml) or {}
    findings: list[str] = []
    if "permissions" not in doc:
        findings.append("Missing explicit least-privilege 'permissions:' block.")
    on_block = doc.get("on") or doc.get(True) or {}
    if isinstance(on_block, dict) and "pull_request_target" in on_block:
        findings.append("Trigger 'pull_request_target' executes with write token; ensure untrusted PR code is not checked out.")
    for job_id, job in (doc.get("jobs") or {}).items():
        for step in (job.get("steps") or []):
            uses = step.get("uses", "")
            if uses and not re.search(r"@[0-9a-f]{40}$", uses):
                findings.append(f"Job '{job_id}' action '{uses}' is not pinned to a 40-char commit SHA.")
    return {"findings": findings, "secure": len(findings) == 0}


@capability_tool({
    "tool_id": "devops.sre.slo_error_budget",
    "name": "SRE SLO Error Budget Calculator",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "cicd_observability",
    "description": "Compute allowable downtime seconds/minutes and error budget over a rolling window from an availability SLO percentage.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Google SRE Workbook Error Budgets"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["slo_percent"],
        "properties": {
            "slo_percent": {"type": "number", "exclusiveMinimum": 0, "maximum": 99.9999},
            "window_days": {"type": "integer", "minimum": 1, "maximum": 365},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["error_budget_fraction", "allowed_downtime_minutes", "allowed_downtime_seconds"],
        "properties": {
            "error_budget_fraction": {"type": "number"},
            "allowed_downtime_minutes": {"type": "number"},
            "allowed_downtime_seconds": {"type": "number"},
        },
    },
})
def slo_error_budget(slo_percent: float, window_days: int = 30) -> dict[str, Any]:
    err_frac = (100.0 - slo_percent) / 100.0
    total_mins = window_days * 24 * 60
    allowed_mins = total_mins * err_frac
    return {
        "error_budget_fraction": round(err_frac, 8),
        "allowed_downtime_minutes": round(allowed_mins, 3),
        "allowed_downtime_seconds": round(allowed_mins * 60.0, 2),
    }


@capability_tool({
    "tool_id": "devops.ops.env_diff_template",
    "name": "Environment Template Key Parity Checker",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "containers_iac",
    "description": "Compare key names between .env.example and active .env text without returning or logging any secret values.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["12-Factor Config Parity"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["template_text", "actual_text"],
        "properties": {"template_text": {"type": "string"}, "actual_text": {"type": "string"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["missing_keys", "undocumented_keys"],
        "properties": {"missing_keys": {"type": "array"}, "undocumented_keys": {"type": "array"}},
    },
})
def env_diff_template(template_text: str, actual_text: str) -> dict[str, Any]:
    def keys_only(txt: str) -> set[str]:
        ks = set()
        for ln in txt.splitlines():
            clean = ln.strip()
            if clean and not clean.startswith("#") and "=" in clean:
                ks.add(clean.split("=", 1)[0].strip())
        return ks

    tmpl = keys_only(template_text)
    actual = keys_only(actual_text)
    return {
        "missing_keys": sorted(tmpl - actual),
        "undocumented_keys": sorted(actual - tmpl),
    }


@capability_tool({
    "tool_id": "devops.ops.backup_retention_gfs",
    "name": "GFS Backup Retention & Storage Planner",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "capacity_cost",
    "description": "Compute retained snapshot counts and estimated backup storage under Grandfather-Father-Son retention rules.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["GFS backup rotation strategy"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["snapshot_gb", "daily_keep", "weekly_keep", "monthly_keep"],
        "properties": {
            "snapshot_gb": {"type": "number", "exclusiveMinimum": 0},
            "daily_keep": {"type": "integer", "minimum": 1},
            "weekly_keep": {"type": "integer", "minimum": 0},
            "monthly_keep": {"type": "integer", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["total_snapshots", "estimated_gb"],
        "properties": {"total_snapshots": {"type": "integer"}, "estimated_gb": {"type": "number"}},
    },
})
def backup_retention_gfs(
    snapshot_gb: float, daily_keep: int, weekly_keep: int, monthly_keep: int
) -> dict[str, Any]:
    total = daily_keep + weekly_keep + monthly_keep
    return {"total_snapshots": total, "estimated_gb": round(total * snapshot_gb, 2)}
