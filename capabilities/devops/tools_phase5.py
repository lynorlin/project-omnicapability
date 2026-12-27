"""Phase 5 expanded verified capabilities for Cloud & DevOps."""

from __future__ import annotations

import math
import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "devops.k8s.probe_timing_budget",
    "name": "Kubernetes Liveness/Startup Probe Timing Auditor",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "containers_k8s",
    "description": "Verify Kubernetes probe failure tolerances exceed worst-case application boot time without premature restarts.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Kubernetes Configure Liveness & Startup Probes"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["app_boot_seconds", "initial_delay_s", "period_s", "failure_threshold"],
        "properties": {
            "app_boot_seconds": {"type": "number", "minimum": 0.1},
            "initial_delay_s": {"type": "number", "minimum": 0},
            "period_s": {"type": "number", "minimum": 1},
            "failure_threshold": {"type": "integer", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["max_grace_seconds", "safe_margin_seconds", "boot_safe"],
        "properties": {"max_grace_seconds": {"type": "number"}, "safe_margin_seconds": {"type": "number"}, "boot_safe": {"type": "boolean"}},
    },
})
def probe_timing_budget(
    app_boot_seconds: float, initial_delay_s: float, period_s: float, failure_threshold: int
) -> dict[str, Any]:
    """Calculate total Kubernetes container restart grace budget."""
    grace = initial_delay_s + (period_s * failure_threshold)
    margin = grace - app_boot_seconds
    return {"max_grace_seconds": round(grace, 2), "safe_margin_seconds": round(margin, 2), "boot_safe": margin >= 5.0}


@capability_tool({
    "tool_id": "devops.logs.latency_p50_p95_p99",
    "name": "Service Request Tail-Latency & SLA Percentile Aggregator",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "observability_ops",
    "description": "Compute P50, P95, P99 latencies and SLA breach percentage over raw HTTP/RPC duration samples in milliseconds.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SRE Tail-Latency Percentile Summarization"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["latencies_ms"],
        "properties": {
            "latencies_ms": {"type": "array", "minItems": 2, "items": {"type": "number", "minimum": 0}},
            "sla_ms": {"type": "number", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["p50_ms", "p95_ms", "p99_ms", "sla_breach_pct"],
        "properties": {"p50_ms": {"type": "number"}, "p95_ms": {"type": "number"}, "p99_ms": {"type": "number"}, "sla_breach_pct": {"type": "number"}},
    },
})
def latency_p50_p95_p99(latencies_ms: list[float], sla_ms: float = 500.0) -> dict[str, Any]:
    """Compute tail percentiles and SLA violation rate cleanly."""
    s = sorted(float(x) for x in latencies_ms)
    n = len(s)

    def _pct(q: float) -> float:
        return s[min(n - 1, math.floor(q * (n - 1)))]

    breaches = sum(1 for x in s if x > sla_ms)
    return {
        "p50_ms": round(_pct(0.50), 2),
        "p95_ms": round(_pct(0.95), 2),
        "p99_ms": round(_pct(0.99), 2),
        "sla_breach_pct": round((breaches / n) * 100.0, 2),
    }


@capability_tool({
    "tool_id": "devops.iac.env_secret_separation",
    "name": "Deployment Manifest Plaintext Secret-Ref Auditor",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "cicd_iac",
    "description": "Inspect container env dictionary entries to flag plaintext credential values that lack secretKeyRef or ${VAR} references.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Kubernetes / Compose Secret Separation Hygiene"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["env_entries"],
        "properties": {"env_entries": {"type": "object"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["plaintext_sensitive_keys", "compliant"],
        "properties": {"plaintext_sensitive_keys": {"type": "array", "items": {"type": "string"}}, "compliant": {"type": "boolean"}},
    },
})
def env_secret_separation(env_entries: dict[str, str]) -> dict[str, Any]:
    """Detect hardcoded secret values in container deployment manifests."""
    if not env_entries:
        raise ValueError("env_entries must not be empty.")
    flagged = []
    for k, v in env_entries.items():
        if re.search(r"(SECRET|TOKEN|PASSWORD|API_KEY|PRIVATE)", k, re.IGNORECASE):
            val = str(v).strip()
            if val and not (val.startswith("${") or val.startswith("secretKeyRef:") or val.startswith("vault:")):
                flagged.append(k)
    return {"plaintext_sensitive_keys": sorted(flagged), "compliant": len(flagged) == 0}
