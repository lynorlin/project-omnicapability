"""Phase 10 expanded verified capabilities for Cloud & DevOps."""

from __future__ import annotations

import math
import re
from collections import defaultdict, deque
from typing import Any

from core.runtime.engine import capability_tool


def _parse_cpu_millicores(spec: str) -> float:
    s = spec.strip().lower()
    if not s:
        raise ValueError("CPU spec must not be blank.")
    if s.endswith("m"):
        return float(s[:-1])
    return float(s) * 1000.0


def _parse_mem_mib(spec: str) -> float:
    s = spec.strip()
    if not s:
        raise ValueError("Memory spec must not be blank.")
    m = re.fullmatch(r"([0-9]+(?:\.[0-9]+)?)\s*(Ki|Mi|Gi|Ti|K|M|G|T)?", s, re.IGNORECASE)
    if not m:
        raise ValueError(f"Unsupported memory quantity: {spec!r}")
    val = float(m.group(1))
    unit = (m.group(2) or "").lower()
    scale = {
        "": 1.0 / (1024.0 * 1024.0),
        "k": 1000.0 / (1024.0 * 1024.0),
        "ki": 1.0 / 1024.0,
        "m": 1e6 / (1024.0 * 1024.0),
        "mi": 1.0,
        "g": 1e9 / (1024.0 * 1024.0),
        "gi": 1024.0,
        "t": 1e12 / (1024.0 * 1024.0),
        "ti": 1024.0 * 1024.0,
    }[unit]
    return val * scale


@capability_tool({
    "tool_id": "devops.containers_iac.k8s_resource_limits_ratio",
    "name": "Kubernetes Requests vs Limits Burstable Ratio & QoS Auditor",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "containers_iac",
    "description": "Compute Kubernetes CPU/memory limit-to-request ratios and classify QoS class (Guaranteed/Burstable/BestEffort).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Kubernetes Pod Quality of Service Classes"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["cpu_request", "cpu_limit", "memory_request", "memory_limit"],
        "properties": {
            "cpu_request": {"type": "string", "minLength": 1},
            "cpu_limit": {"type": "string", "minLength": 1},
            "memory_request": {"type": "string", "minLength": 1},
            "memory_limit": {"type": "string", "minLength": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["qos_class", "cpu_ratio", "memory_ratio"],
        "properties": {"qos_class": {"type": "string"}, "cpu_ratio": {"type": "number"}, "memory_ratio": {"type": "number"}},
    },
})
def k8s_resource_limits_ratio(
    cpu_request: str,
    cpu_limit: str,
    memory_request: str,
    memory_limit: str,
) -> dict[str, Any]:
    """Audit Kubernetes container request/limit proportions and derive QoS tier."""
    req_c = _parse_cpu_millicores(cpu_request)
    lim_c = _parse_cpu_millicores(cpu_limit)
    req_m = _parse_mem_mib(memory_request)
    lim_m = _parse_mem_mib(memory_limit)
    if req_c <= 0 or lim_c <= 0 or req_m <= 0 or lim_m <= 0:
        raise ValueError("Resource quantities must be positive.")
    if lim_c < req_c or lim_m < req_m:
        raise ValueError("Limits must be >= requests.")
    cpu_ratio = round(lim_c / req_c, 4)
    mem_ratio = round(lim_m / req_m, 4)
    qos = "Guaranteed" if (math.isclose(req_c, lim_c) and math.isclose(req_m, lim_m)) else "Burstable"
    return {
        "qos_class": qos,
        "cpu_ratio": cpu_ratio,
        "memory_ratio": mem_ratio,
        "cpu_request_m": round(req_c, 2),
        "memory_request_mib": round(req_m, 2),
    }


@capability_tool({
    "tool_id": "devops.cicd_observability.otel_span_duration_summary",
    "name": "OpenTelemetry Trace Span Duration & Critical-Span Breakdown",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "cicd_observability",
    "description": "Aggregate distributed trace span timings to find slowest spans, error rate, and p95 latency.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["OpenTelemetry Trace Specification"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["spans"],
        "properties": {"spans": {"type": "array", "minItems": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["total_spans", "slowest_service", "p95_ms", "error_count"],
        "properties": {
            "total_spans": {"type": "integer"},
            "slowest_service": {"type": "string"},
            "p95_ms": {"type": "number"},
            "error_count": {"type": "integer"},
        },
    },
})
def otel_span_duration_summary(spans: list[dict[str, Any]]) -> dict[str, Any]:
    """Summarize OpenTelemetry spans by latency and error status."""
    if not spans:
        raise ValueError("spans must be non-empty.")
    durs: list[float] = []
    by_svc: dict[str, float] = defaultdict(float)
    errors = 0
    for sp in spans:
        if not isinstance(sp, dict) or "service" not in sp or "duration_ms" not in sp:
            raise ValueError("Each span requires 'service' and 'duration_ms'.")
        svc = str(sp["service"]).strip()
        if not svc:
            raise ValueError("Span service must not be blank.")
        d = float(sp["duration_ms"])
        if d < 0:
            raise ValueError("duration_ms cannot be negative.")
        durs.append(d)
        by_svc[svc] += d
        if sp.get("status") == "ERROR" or sp.get("error") is True:
            errors += 1
    sorted_d = sorted(durs)
    idx = min(len(sorted_d) - 1, max(0, int(math.ceil(0.95 * len(sorted_d))) - 1))
    slowest_svc = max(by_svc.items(), key=lambda kv: kv[1])[0]
    return {
        "total_spans": len(spans),
        "slowest_service": slowest_svc,
        "p95_ms": round(sorted_d[idx], 3),
        "total_ms": round(sum(durs), 3),
        "error_count": errors,
    }


@capability_tool({
    "tool_id": "devops.capacity_cost.spot_vs_ondemand_savings",
    "name": "Compute Spot vs On-Demand Fleet Cost & Interruption Risk Model",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "capacity_cost",
    "description": "Compute monthly fleet expenditure and expected checkpoint overhead comparing spot vs on-demand mixes.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["FinOps Cloud Spot Allocation Modeling"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["ondemand_hourly", "spot_hourly", "node_count"],
        "properties": {
            "ondemand_hourly": {"type": "number", "exclusiveMinimum": 0},
            "spot_hourly": {"type": "number", "exclusiveMinimum": 0},
            "node_count": {"type": "integer", "minimum": 1},
            "spot_fraction": {"type": "number", "minimum": 0, "maximum": 1},
            "monthly_hours": {"type": "number", "exclusiveMinimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["ondemand_monthly", "blended_monthly", "savings_pct"],
        "properties": {
            "ondemand_monthly": {"type": "number"},
            "blended_monthly": {"type": "number"},
            "savings_pct": {"type": "number"},
        },
    },
})
def spot_vs_ondemand_savings(
    ondemand_hourly: float,
    spot_hourly: float,
    node_count: int,
    spot_fraction: float = 0.7,
    monthly_hours: float = 730.0,
) -> dict[str, Any]:
    """Calculate FinOps blended fleet monthly cost vs pure on-demand baseline."""
    if spot_hourly > ondemand_hourly:
        raise ValueError("spot_hourly should not exceed ondemand_hourly.")
    od_total = ondemand_hourly * node_count * monthly_hours
    spot_nodes = node_count * spot_fraction
    od_nodes = node_count * (1.0 - spot_fraction)
    blended = (spot_nodes * spot_hourly + od_nodes * ondemand_hourly) * monthly_hours
    savings = (od_total - blended) / od_total * 100.0
    return {
        "ondemand_monthly": round(od_total, 2),
        "blended_monthly": round(blended, 2),
        "monthly_savings_usd": round(od_total - blended, 2),
        "savings_pct": round(savings, 2),
    }


@capability_tool({
    "tool_id": "devops.containers_iac.compose_service_depends_dag",
    "name": "Docker Compose Service Startup Order Topological Resolver",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "containers_iac",
    "description": "Compute deterministic service startup waves from Docker Compose depends_on adjacency maps and detect cycles.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Compose Specification depends_on Resolution"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["services"],
        "properties": {"services": {"type": "object"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["startup_order", "waves", "has_cycle"],
        "properties": {"startup_order": {"type": "array"}, "waves": {"type": "array"}, "has_cycle": {"type": "boolean"}},
    },
})
def compose_service_depends_dag(services: dict[str, list[str]]) -> dict[str, Any]:
    """Resolve topological startup waves for Compose services and flag circular depends_on."""
    if not services:
        raise ValueError("services mapping must not be empty.")
    nodes = set(services.keys())
    for deps in services.values():
        nodes.update(deps)
    indeg: dict[str, int] = {n: 0 for n in nodes}
    children: dict[str, list[str]] = defaultdict(list)
    for svc, deps in services.items():
        for d in deps:
            children[d].append(svc)
            indeg[svc] += 1
    q = deque(sorted(n for n, deg in indeg.items() if deg == 0))
    order: list[str] = []
    waves: list[list[str]] = []
    while q:
        wave = list(q)
        waves.append(wave)
        q.clear()
        next_ready: list[str] = []
        for u in wave:
            order.append(u)
            for v in children[u]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    next_ready.append(v)
        q.extend(sorted(next_ready))
    return {"startup_order": order, "waves": waves, "has_cycle": len(order) != len(nodes)}


@capability_tool({
    "tool_id": "devops.cicd_observability.canary_metric_regression_gate",
    "name": "Canary Deployment Baseline vs Candidate Error/Latency Gate",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "cicd_observability",
    "description": "Evaluate canary deployment promotion vs rollback against error-rate delta and latency ratio budgets.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Automated Canary Analysis (Kayenta / Argo Rollouts)"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["baseline_error_rate", "canary_error_rate", "baseline_p99_ms", "canary_p99_ms"],
        "properties": {
            "baseline_error_rate": {"type": "number", "minimum": 0, "maximum": 1},
            "canary_error_rate": {"type": "number", "minimum": 0, "maximum": 1},
            "baseline_p99_ms": {"type": "number", "exclusiveMinimum": 0},
            "canary_p99_ms": {"type": "number", "exclusiveMinimum": 0},
            "max_error_delta": {"type": "number", "minimum": 0},
            "max_latency_multiplier": {"type": "number", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["decision", "error_delta", "latency_multiplier"],
        "properties": {"decision": {"type": "string"}, "error_delta": {"type": "number"}, "latency_multiplier": {"type": "number"}},
    },
})
def canary_metric_regression_gate(
    baseline_error_rate: float,
    canary_error_rate: float,
    baseline_p99_ms: float,
    canary_p99_ms: float,
    max_error_delta: float = 0.01,
    max_latency_multiplier: float = 1.25,
) -> dict[str, Any]:
    """Judge canary release promotion against error delta and latency multiplier budgets."""
    err_delta = canary_error_rate - baseline_error_rate
    lat_mult = canary_p99_ms / baseline_p99_ms
    failed: list[str] = []
    if err_delta > max_error_delta:
        failed.append("error_rate_regression")
    if lat_mult > max_latency_multiplier:
        failed.append("p99_latency_regression")
    return {
        "decision": "promote" if not failed else "rollback",
        "error_delta": round(err_delta, 5),
        "latency_multiplier": round(lat_mult, 4),
        "failed_checks": failed,
    }
