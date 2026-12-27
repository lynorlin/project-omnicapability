"""Cloud and DevOps Phase 2 capabilities (Nginx, Terraform vars, K8s capacity sizing, JSONL logs, YAML policy)."""

from __future__ import annotations

import json
import math
import re
from collections import Counter
from typing import Any

import yaml

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "devops.networking.nginx_audit",
    "name": "Nginx TLS & Security Header Auditor",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "containers_iac",
    "description": "Audit nginx.conf text for deprecated TLSv1/TLSv1.1 protocols, exposed server_tokens, and missing security headers.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Mozilla Server Side TLS Guidelines"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["nginx_conf"],
        "properties": {"nginx_conf": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["findings", "hardened"],
        "properties": {"findings": {"type": "array"}, "hardened": {"type": "boolean"}},
    },
})
def nginx_audit(nginx_conf: str) -> dict[str, Any]:
    findings: list[str] = []
    if "server_tokens off" not in nginx_conf:
        findings.append("Enable 'server_tokens off;' to hide Nginx version banners.")
    if re.search(r"\bTLSv1(\.0|\.1)?\b", nginx_conf):
        findings.append("Deprecated TLSv1 / TLSv1.1 protocol enabled; restrict to TLSv1.2 and TLSv1.3.")
    if "Strict-Transport-Security" not in nginx_conf:
        findings.append("Missing Strict-Transport-Security (HSTS) response header.")
    if "X-Content-Type-Options" not in nginx_conf:
        findings.append("Missing X-Content-Type-Options nosniff header.")
    return {"findings": findings, "hardened": len(findings) == 0}


@capability_tool({
    "tool_id": "devops.iac.terraform_vars_audit",
    "name": "Terraform Variable & Secret Hygiene Auditor",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "containers_iac",
    "description": "Scan Terraform HCL variable blocks for missing descriptions, unflagged sensitive secrets, and hardcoded defaults.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Terraform HCL Style & Security Guide"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["hcl_text"],
        "properties": {"hcl_text": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["variables", "findings"],
        "properties": {"variables": {"type": "array"}, "findings": {"type": "array"}},
    },
})
def terraform_vars_audit(hcl_text: str) -> dict[str, Any]:
    findings: list[str] = []
    vars_found: list[str] = []
    for m in re.finditer(r'variable\s+"([^"]+)"\s*\{(.*?)\n\}', hcl_text, re.DOTALL):
        vname, body = m.group(1), m.group(2)
        vars_found.append(vname)
        if "description" not in body:
            findings.append(f"Variable '{vname}' lacks a description.")
        if any(k in vname.lower() for k in ("password", "secret", "token", "key")):
            if "sensitive" not in body:
                findings.append(f"Secret-like variable '{vname}' should set sensitive = true.")
            if re.search(r'\bdefault\s*=\s*"[^"]+"', body):
                findings.append(f"Secret-like variable '{vname}' has a hardcoded non-empty default.")
    return {"variables": vars_found, "findings": findings}


@capability_tool({
    "tool_id": "devops.ops.capacity_pod_sizing",
    "name": "Kubernetes Replica & Node Bin-Packing Calculator",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "capacity_cost",
    "description": "Compute required pod replicas for target RPS and minimum cluster nodes given per-node CPU/memory budgets.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Kubernetes capacity planning"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["target_rps", "rps_per_pod", "pod_cpu_cores", "pod_mem_gb", "node_cpu_cores", "node_mem_gb"],
        "properties": {
            "target_rps": {"type": "number", "exclusiveMinimum": 0},
            "rps_per_pod": {"type": "number", "exclusiveMinimum": 0},
            "pod_cpu_cores": {"type": "number", "exclusiveMinimum": 0},
            "pod_mem_gb": {"type": "number", "exclusiveMinimum": 0},
            "node_cpu_cores": {"type": "number", "exclusiveMinimum": 0},
            "node_mem_gb": {"type": "number", "exclusiveMinimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["replicas_needed", "min_nodes_needed", "total_cpu_cores", "total_mem_gb"],
        "properties": {
            "replicas_needed": {"type": "integer"},
            "min_nodes_needed": {"type": "integer"},
            "total_cpu_cores": {"type": "number"},
            "total_mem_gb": {"type": "number"},
        },
    },
})
def capacity_pod_sizing(
    target_rps: float,
    rps_per_pod: float,
    pod_cpu_cores: float,
    pod_mem_gb: float,
    node_cpu_cores: float,
    node_mem_gb: float,
) -> dict[str, Any]:
    replicas = max(2, math.ceil((target_rps * 1.25) / rps_per_pod))  # +25% headroom, min 2 HA
    tot_cpu = replicas * pod_cpu_cores
    tot_mem = replicas * pod_mem_gb
    nodes = max(math.ceil(tot_cpu / node_cpu_cores), math.ceil(tot_mem / node_mem_gb))
    return {
        "replicas_needed": replicas,
        "min_nodes_needed": nodes,
        "total_cpu_cores": round(tot_cpu, 2),
        "total_mem_gb": round(tot_mem, 2),
    }


@capability_tool({
    "tool_id": "devops.logs.structured_json_aggregate",
    "name": "JSONL Service Log Level & Error Aggregator",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "cicd_observability",
    "description": "Parse JSON-lines application logs, aggregate counts by log level and service, and compute error rate percentage.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Structured JSONL log triage"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["jsonl_text"],
        "properties": {"jsonl_text": {"type": "string", "minLength": 2}},
    },
    "output_schema": {
        "type": "object",
        "required": ["total_lines", "by_level", "error_rate_pct"],
        "properties": {"total_lines": {"type": "integer"}, "by_level": {"type": "object"}, "error_rate_pct": {"type": "number"}},
    },
})
def structured_json_aggregate(jsonl_text: str) -> dict[str, Any]:
    levels: Counter[str] = Counter()
    total = 0
    for ln in jsonl_text.splitlines():
        if not ln.strip():
            continue
        obj = json.loads(ln)
        total += 1
        lvl = str(obj.get("level", "unknown")).lower()
        levels[lvl] += 1
    errs = levels.get("error", 0) + levels.get("critical", 0) + levels.get("fatal", 0)
    rate = round((errs / total) * 100.0, 2) if total else 0.0
    return {"total_lines": total, "by_level": dict(levels), "error_rate_pct": rate}


@capability_tool({
    "tool_id": "devops.cicd.yaml_policy_check",
    "name": "Declarative YAML Prohibited-Key Policy Checker",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "cicd_observability",
    "description": "Recursively scan any YAML configuration document against a list of forbidden keys (e.g. hostPID, privileged).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Policy-as-code YAML recursive inspection"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["yaml_text", "forbidden_keys"],
        "properties": {
            "yaml_text": {"type": "string", "minLength": 2},
            "forbidden_keys": {"type": "array", "items": {"type": "string"}, "minItems": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["violations", "passed"],
        "properties": {"violations": {"type": "array"}, "passed": {"type": "boolean"}},
    },
})
def yaml_policy_check(yaml_text: str, forbidden_keys: list[str]) -> dict[str, Any]:
    doc = yaml.safe_load(yaml_text)
    bad = set(forbidden_keys)
    violations: list[str] = []

    def walk(node: Any, path: str) -> None:
        if isinstance(node, dict):
            for k, v in node.items():
                p = f"{path}.{k}" if path else str(k)
                if str(k) in bad:
                    violations.append(p)
                walk(v, p)
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{path}[{i}]")

    walk(doc, "")
    return {"violations": violations, "passed": len(violations) == 0}
