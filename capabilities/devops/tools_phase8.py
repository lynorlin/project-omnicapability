"""Phase 8 expanded verified capabilities for Cloud & DevOps."""

from __future__ import annotations

import yaml
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "devops.containers_iac.k8s_network_policy_egress_lint",
    "name": "Kubernetes NetworkPolicy Ingress/Egress CIDR Policy Linter",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "containers_iac",
    "description": "Audit Kubernetes NetworkPolicy YAML manifests for policyTypes completeness and unrestricted 0.0.0.0/0 egress rules.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Kubernetes NetworkPolicy Zero-Trust Baseline"],
    "dependencies": ["pyyaml"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["manifest_yaml"],
        "properties": {"manifest_yaml": {"type": "string", "minLength": 15}},
    },
    "output_schema": {
        "type": "object",
        "required": ["issues", "restricted_secure"],
        "properties": {"issues": {"type": "array"}, "restricted_secure": {"type": "boolean"}},
    },
})
def k8s_network_policy_egress_lint(manifest_yaml: str) -> dict[str, Any]:
    """Audit Kubernetes NetworkPolicy YAML structure and broad CIDR allowlists."""
    doc = yaml.safe_load(manifest_yaml)
    if not isinstance(doc, dict) or doc.get("kind") != "NetworkPolicy":
        raise ValueError("Expected YAML with kind: NetworkPolicy.")
    spec = doc.get("spec") or {}
    pt = spec.get("policyTypes") or []
    issues: list[str] = []
    if "Egress" not in pt:
        issues.append("policyTypes omits Egress")
    if "0.0.0.0/0" in manifest_yaml:
        issues.append("Broad 0.0.0.0/0 CIDR detected in NetworkPolicy")
    return {"issues": issues, "restricted_secure": len(issues) == 0}


@capability_tool({
    "tool_id": "devops.cicd_observability.dora_metrics_tier_classify",
    "name": "DORA Four-Key Engineering Delivery Performance Classifier",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "cicd_observability",
    "description": "Classify deployment frequency/day, lead time hours, change-failure-rate %, and MTTR hours into DORA maturity tiers.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Accelerate / Google DORA Engineering Delivery Tiers"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["deploys_per_day", "lead_time_hours", "change_failure_pct", "mttr_hours"],
        "properties": {
            "deploys_per_day": {"type": "number", "minimum": 0},
            "lead_time_hours": {"type": "number", "minimum": 0.01},
            "change_failure_pct": {"type": "number", "minimum": 0, "maximum": 100},
            "mttr_hours": {"type": "number", "minimum": 0.01},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["overall_tier", "dimension_tiers"],
        "properties": {"overall_tier": {"type": "string"}, "dimension_tiers": {"type": "object"}},
    },
})
def dora_metrics_tier_classify(
    deploys_per_day: float, lead_time_hours: float, change_failure_pct: float, mttr_hours: float
) -> dict[str, Any]:
    """Score engineering CI/CD operational telemetry onto DORA tiers."""
    df = "elite" if deploys_per_day >= 1 else ("high" if deploys_per_day >= 1 / 7 else "medium")
    lt = "elite" if lead_time_hours <= 24 else ("high" if lead_time_hours <= 168 else "medium")
    cfr = "elite" if change_failure_pct <= 5 else ("high" if change_failure_pct <= 15 else "medium")
    mttr = "elite" if mttr_hours <= 1 else ("high" if mttr_hours <= 24 else "medium")
    tiers = {"deploy_freq": df, "lead_time": lt, "change_failure": cfr, "mttr": mttr}
    vals = list(tiers.values())
    overall = "elite" if all(t == "elite" for t in vals) else ("high" if "medium" not in vals else "medium")
    return {"overall_tier": overall, "dimension_tiers": tiers}


@capability_tool({
    "tool_id": "devops.capacity_cost.cloud_rightsizing_cpu_mem",
    "name": "Workload P95 CPU & Memory Right-Sizing Slack Calculator",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "capacity_cost",
    "description": "Compare requested CPU cores & GiB RAM against P95 observed consumption plus 25% headroom recommending right-sized requests.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Kubernetes VPA P95 Resource Right-Sizing"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["requested_cpu", "p95_cpu", "requested_mem_gib", "p95_mem_gib"],
        "properties": {
            "requested_cpu": {"type": "number", "minimum": 0.05},
            "p95_cpu": {"type": "number", "minimum": 0.01},
            "requested_mem_gib": {"type": "number", "minimum": 0.05},
            "p95_mem_gib": {"type": "number", "minimum": 0.01},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["recommended_cpu", "recommended_mem_gib", "cpu_savings_pct"],
        "properties": {"recommended_cpu": {"type": "number"}, "recommended_mem_gib": {"type": "number"}, "cpu_savings_pct": {"type": "number"}},
    },
})
def cloud_rightsizing_cpu_mem(
    requested_cpu: float, p95_cpu: float, requested_mem_gib: float, p95_mem_gib: float
) -> dict[str, Any]:
    """Recommend right-sized pod CPU and memory requests with 25% margin."""
    rec_cpu = round(p95_cpu * 1.25, 3)
    rec_mem = round(p95_mem_gib * 1.25, 3)
    sav = ((requested_cpu - rec_cpu) / requested_cpu) * 100.0
    return {"recommended_cpu": rec_cpu, "recommended_mem_gib": rec_mem, "cpu_savings_pct": round(sav, 2)}


@capability_tool({
    "tool_id": "devops.cicd_observability.prometheus_alert_expr_lint",
    "name": "Prometheus Alerting Rule Runbook & Severity Contract Linter",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "cicd_observability",
    "description": "Audit Prometheus alert rule definitions for expr presence, non-zero 'for' soak duration, severity label, and summary annotation.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Awesome Prometheus Alerts Rule Hygiene"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["rules"],
        "properties": {"rules": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["alert"]}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["violations", "clean"],
        "properties": {"violations": {"type": "array"}, "clean": {"type": "boolean"}},
    },
})
def prometheus_alert_expr_lint(rules: list[dict[str, Any]]) -> dict[str, Any]:
    """Validate Prometheus alerting rule metadata completeness."""
    viols = []
    for r in rules:
        name = str(r["alert"])
        if not r.get("expr"):
            viols.append({"alert": name, "issue": "missing expr"})
        if not r.get("for"):
            viols.append({"alert": name, "issue": "missing soak duration 'for'"})
        if not (r.get("labels") or {}).get("severity"):
            viols.append({"alert": name, "issue": "missing labels.severity"})
        if not (r.get("annotations") or {}).get("summary"):
            viols.append({"alert": name, "issue": "missing annotations.summary"})
    return {"violations": viols, "clean": len(viols) == 0}
