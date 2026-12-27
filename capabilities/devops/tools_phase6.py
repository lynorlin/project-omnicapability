"""Phase 6 expanded verified capabilities for Cloud & DevOps."""

from __future__ import annotations

import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "devops.containers.registry_tag_parse",
    "name": "OCI Container Image Reference & Digest Pin Auditor",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "containers_k8s",
    "description": "Parse OCI image references (registry/repo:tag@sha256:...) and verify immutable digest pinning.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["OCI Image Distribution Reference Grammar"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["image_ref"],
        "properties": {"image_ref": {"type": "string", "minLength": 2}},
    },
    "output_schema": {
        "type": "object",
        "required": ["repository", "tag", "digest_pinned", "uses_latest"],
        "properties": {
            "repository": {"type": "string"},
            "tag": {"type": ["string", "null"]},
            "digest_pinned": {"type": "boolean"},
            "uses_latest": {"type": "boolean"},
        },
    },
})
def registry_tag_parse(image_ref: str) -> dict[str, Any]:
    """Inspect OCI container image ref components and digest pinning."""
    s = image_ref.strip()
    digest = None
    if "@" in s:
        s, digest = s.split("@", 1)
    tag = None
    last_slash = s.rfind("/")
    colon_idx = s.rfind(":")
    if colon_idx > last_slash:
        tag = s[colon_idx + 1 :]
        repo = s[:colon_idx]
    else:
        repo = s
    uses_latest = (tag is None and digest is None) or tag == "latest"
    return {
        "repository": repo,
        "tag": tag,
        "digest_pinned": bool(digest and digest.startswith("sha256:")),
        "uses_latest": uses_latest,
    }


@capability_tool({
    "tool_id": "devops.cicd.stage_critical_duration",
    "name": "CI/CD Stage Graph Duration & Bottleneck Calculator",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "cicd_iac",
    "description": "Compute total CI pipeline wall-clock duration and critical stage sequence across parallel stage dependencies.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["CI/CD Pipeline Critical Path Timing"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["stages"],
        "properties": {"stages": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["id", "minutes"]}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["total_wall_minutes", "bottleneck_stage"],
        "properties": {"total_wall_minutes": {"type": "number"}, "bottleneck_stage": {"type": "string"}},
    },
})
def stage_critical_duration(stages: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute CI pipeline earliest-finish wall time across dependencies."""
    by_id = {str(s["id"]): s for s in stages}
    finish: dict[str, float] = {}

    def _ef(sid: str, visiting: set[str]) -> float:
        if sid in finish:
            return finish[sid]
        if sid in visiting:
            raise ValueError(f"Cycle detected at stage '{sid}'.")
        visiting.add(sid)
        deps = by_id[sid].get("needs", [])
        start = max((_ef(str(d), visiting) for d in deps), default=0.0)
        visiting.remove(sid)
        finish[sid] = start + float(by_id[sid]["minutes"])
        return finish[sid]

    for sid in by_id:
        _ef(sid, set())
    top_sid, top_fin = max(finish.items(), key=lambda kv: kv[1])
    return {"total_wall_minutes": round(top_fin, 2), "bottleneck_stage": top_sid}


@capability_tool({
    "tool_id": "devops.sre.error_budget_freeze_gate",
    "name": "SRE Error-Budget Remaining Deployment Freeze Gate",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "observability_ops",
    "description": "Compare bad request count against monthly error budget allowance to decide release freeze vs allow.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Google SRE Error Budget Policy Release Gating"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["total_requests", "failed_requests", "slo_pct"],
        "properties": {
            "total_requests": {"type": "integer", "minimum": 1},
            "failed_requests": {"type": "integer", "minimum": 0},
            "slo_pct": {"type": "number", "minimum": 90.0, "maximum": 99.999},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["budget_remaining_pct", "freeze_deploys"],
        "properties": {"budget_remaining_pct": {"type": "number"}, "freeze_deploys": {"type": "boolean"}},
    },
})
def error_budget_freeze_gate(total_requests: int, failed_requests: int, slo_pct: float) -> dict[str, Any]:
    """Check if SLO error budget exhaustion triggers a deploy freeze."""
    allowed_failures = total_requests * (1.0 - slo_pct / 100.0)
    rem_pct = ((allowed_failures - failed_requests) / max(1e-9, allowed_failures)) * 100.0
    return {"budget_remaining_pct": round(rem_pct, 2), "freeze_deploys": rem_pct <= 0.0}


@capability_tool({
    "tool_id": "devops.iac.terraform_backend_lint",
    "name": "Terraform State Backend Encryption & Locking Linter",
    "version": "1.0.0",
    "category": "devops",
    "subcategory": "cicd_iac",
    "description": "Audit Terraform HCL backend configuration text for remote encryption flag and state locking mechanism.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Terraform Remote State Security Checklist"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["hcl_text"],
        "properties": {"hcl_text": {"type": "string", "minLength": 10}},
    },
    "output_schema": {
        "type": "object",
        "required": ["encrypted", "state_locking", "compliant"],
        "properties": {"encrypted": {"type": "boolean"}, "state_locking": {"type": "boolean"}, "compliant": {"type": "boolean"}},
    },
})
def terraform_backend_lint(hcl_text: str) -> dict[str, Any]:
    """Check Terraform backend block for encryption and lock support."""
    enc = bool(re.search(r"encrypt\s*=\s*true", hcl_text, re.IGNORECASE))
    lock = bool(re.search(r"(dynamodb_table|use_lockfile|lock_address)\s*=", hcl_text, re.IGNORECASE))
    return {"encrypted": enc, "state_locking": lock, "compliant": enc and lock}
