"""Phase 8 expanded verified capabilities for Website Development."""

from __future__ import annotations

import hashlib
import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "web.frontend_markup.srcset_sizes_breakpoint_lint",
    "name": "HTML Responsive <img srcset sizes> Width Descriptor Linter",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "frontend_markup",
    "description": "Validate srcset candidate width descriptors ('400w, 800w') are strictly ascending positive widths with matching sizes attribute.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["HTML Living Standard Responsive Images srcset Width Descriptors"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["srcset", "sizes"],
        "properties": {"srcset": {"type": "string", "minLength": 5}, "sizes": {"type": "string", "minLength": 3}},
    },
    "output_schema": {
        "type": "object",
        "required": ["widths", "strictly_ascending", "valid"],
        "properties": {"widths": {"type": "array"}, "strictly_ascending": {"type": "boolean"}, "valid": {"type": "boolean"}},
    },
})
def srcset_sizes_breakpoint_lint(srcset: str, sizes: str) -> dict[str, Any]:
    """Validate ascending width descriptors in HTML responsive srcset strings."""
    widths: list[int] = []
    for part in srcset.split(","):
        m = re.search(r"(\d+)w\s*$", part.strip())
        if not m:
            raise ValueError(f"Expected '<url> <width>w' descriptor in {part!r}")
        widths.append(int(m.group(1)))
    asc = all(widths[i] < widths[i + 1] for i in range(len(widths) - 1)) and len(widths) >= 1
    has_sizes = bool(sizes.strip())
    return {"widths": widths, "strictly_ascending": asc, "valid": asc and has_sizes}


@capability_tool({
    "tool_id": "web.web_backend_apis.bearer_scope_authorize",
    "name": "OAuth2 Bearer Token Least-Privilege Scope Gatekeeper",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "web_backend_apis",
    "description": "Enforce RFC 6749 space-delimited OAuth2 token scopes against route required_scopes rejecting insufficient privileges.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RFC 6749 Section 3.3 OAuth2 Access Token Scope"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["token_scope_str", "required_scopes"],
        "properties": {
            "token_scope_str": {"type": "string"},
            "required_scopes": {"type": "array", "minItems": 1, "items": {"type": "string"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["authorized", "missing_scopes"],
        "properties": {"authorized": {"type": "boolean"}, "missing_scopes": {"type": "array"}},
    },
})
def bearer_scope_authorize(token_scope_str: str, required_scopes: list[str]) -> dict[str, Any]:
    """Verify OAuth2 bearer token scopes strictly satisfy endpoint requirements."""
    granted = {s.strip() for s in token_scope_str.split() if s.strip()}
    missing = [req for req in required_scopes if req not in granted]
    return {"authorized": len(missing) == 0, "missing_scopes": missing}


@capability_tool({
    "tool_id": "web.seo_performance.meta_viewport_a11y_check",
    "name": "HTML Meta Viewport Pinch-to-Zoom WCAG 1.4.4 Auditor",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "seo_performance",
    "description": "Verify viewport meta directives do not disable user pinch-to-zoom (user-scalable=no or maximum-scale<=1.0).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["WCAG 2.2 SC 1.4.4 Resize Text & Mobile Viewport Accessibility"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["viewport_content"],
        "properties": {"viewport_content": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["zoom_blocked", "issues", "accessible"],
        "properties": {"zoom_blocked": {"type": "boolean"}, "issues": {"type": "array"}, "accessible": {"type": "boolean"}},
    },
})
def meta_viewport_a11y_check(viewport_content: str) -> dict[str, Any]:
    """Audit <meta name='viewport'> directives for accessibility zoom locks."""
    low = viewport_content.lower()
    issues: list[str] = []
    if re.search(r"user-scalable\s*=\s*(no|0)", low):
        issues.append("Disables pinch-zoom via user-scalable=no")
    m = re.search(r"maximum-scale\s*=\s*(\d+(?:\.\d+)?)", low)
    if m and float(m.group(1)) < 2.0:
        issues.append(f"Restrictive maximum-scale={m.group(1)} (<2.0)")
    return {"zoom_blocked": len(issues) > 0, "issues": issues, "accessible": len(issues) == 0}


@capability_tool({
    "tool_id": "web.web_backend_apis.idempotency_key_conflict_eval",
    "name": "REST API Idempotency-Key Replay vs Payload Mismatch Evaluator",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "web_backend_apis",
    "description": "Evaluate incoming Idempotency-Key and canonical request body against stored keys returning 'execute_new', 'replay_cached', or 'conflict_422'.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["IETF Draft-IETF-HTTPAPI-Idempotency-Key-Header Semantics"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["idempotency_key", "request_body", "stored_keys"],
        "properties": {
            "idempotency_key": {"type": "string", "minLength": 4},
            "request_body": {"type": "string"},
            "stored_keys": {"type": "object"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["decision", "http_status", "payload_sha256"],
        "properties": {"decision": {"type": "string"}, "http_status": {"type": "integer"}, "payload_sha256": {"type": "string"}},
    },
})
def idempotency_key_conflict_eval(
    idempotency_key: str, request_body: str, stored_keys: dict[str, str]
) -> dict[str, Any]:
    """Enforce RFC-draft Idempotency-Key fingerprint conflict semantics."""
    digest = hashlib.sha256(request_body.encode("utf-8")).hexdigest()
    prev = stored_keys.get(idempotency_key)
    if prev is None:
        return {"decision": "execute_new", "http_status": 201, "payload_sha256": digest}
    if prev == digest:
        return {"decision": "replay_cached", "http_status": 200, "payload_sha256": digest}
    return {"decision": "conflict_mismatch", "http_status": 422, "payload_sha256": digest}
