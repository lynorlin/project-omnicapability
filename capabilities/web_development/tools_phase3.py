"""Phase 3 expanded verified capabilities for Website Development."""

from __future__ import annotations

import base64
import hashlib
import hmac
import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "web.frontend.css_contrast_token_audit",
    "name": "CSS Custom Property Foreground-Background Contrast Audit",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "css_tokens",
    "description": "Extract HEX custom properties (--bg, --fg, --accent) from CSS text and verify paired contrast meets WCAG AA.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["WCAG 2.2 AA 4.5:1 Contrast Auditing"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["css_text", "pairs"],
        "properties": {
            "css_text": {"type": "string", "minLength": 5},
            "pairs": {"type": "array", "minItems": 1, "items": {"type": "array", "minItems": 2, "maxItems": 2}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["results", "all_aa_pass"],
        "properties": {"results": {"type": "array"}, "all_aa_pass": {"type": "boolean"}},
    },
})
def css_contrast_token_audit(css_text: str, pairs: list[list[str]]) -> dict[str, Any]:
    """Check WCAG AA contrast across CSS variable hex definitions."""
    vars_map = {
        m.group(1): m.group(2)
        for m in re.finditer(r"(--[A-Za-z0-9\-_]+)\s*:\s*(#[0-9A-Fa-f]{6})\b", css_text)
    }

    def _lum(hx: str) -> float:
        s = hx.lstrip("#")
        vals = [int(s[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
        lin = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in vals]
        return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]

    results = []
    for fg_var, bg_var in pairs:
        if fg_var not in vars_map or bg_var not in vars_map:
            raise ValueError(f"Undefined CSS hex token in pair {(fg_var, bg_var)}.")
        l1, l2 = _lum(vars_map[fg_var]), _lum(vars_map[bg_var])
        ratio = round((max(l1, l2) + 0.05) / (min(l1, l2) + 0.05), 2)
        results.append({"fg": fg_var, "bg": bg_var, "ratio": ratio, "aa_pass": ratio >= 4.5})
    return {"results": results, "all_aa_pass": all(r["aa_pass"] for r in results)}


@capability_tool({
    "tool_id": "web.backend.openapi_breaking_diff",
    "name": "OpenAPI Schema Breaking-Change Diff Detector",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "api_security",
    "description": "Compare baseline and candidate OpenAPI specification paths/methods to flag removed endpoints or deleted operations.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["API Contract Backward Compatibility Diff"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["old_spec", "new_spec"],
        "properties": {"old_spec": {"type": "object"}, "new_spec": {"type": "object"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["breaking_changes", "added_operations", "backward_compatible"],
        "properties": {"breaking_changes": {"type": "array"}, "added_operations": {"type": "array"}, "backward_compatible": {"type": "boolean"}},
    },
})
def openapi_breaking_diff(old_spec: dict[str, Any], new_spec: dict[str, Any]) -> dict[str, Any]:
    """Detect removed endpoints/HTTP methods across OpenAPI contract revisions."""
    methods = {"get", "post", "put", "patch", "delete", "options", "head"}

    def _ops(doc: dict[str, Any]) -> set[str]:
        out: set[str] = set()
        for path, item in doc.get("paths", {}).items():
            if isinstance(item, dict):
                for m in item.keys():
                    if m.lower() in methods:
                        out.add(f"{m.upper()} {path}")
        return out

    old_ops = _ops(old_spec)
    new_ops = _ops(new_spec)
    removed = sorted(old_ops - new_ops)
    added = sorted(new_ops - old_ops)
    return {"breaking_changes": removed, "added_operations": added, "backward_compatible": len(removed) == 0}


@capability_tool({
    "tool_id": "web.security.cors_preflight_eval",
    "name": "CORS Preflight Origin & Credentials Simulator",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "api_security",
    "description": "Evaluate whether a CORS policy permits an incoming Origin + HTTP method safely without wildcard+credentials bugs.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Fetch Standard CORS Preflight Rules"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["request_origin", "request_method", "allowed_origins", "allowed_methods"],
        "properties": {
            "request_origin": {"type": "string", "minLength": 1},
            "request_method": {"type": "string", "minLength": 3},
            "allowed_origins": {"type": "array", "items": {"type": "string"}},
            "allowed_methods": {"type": "array", "items": {"type": "string"}},
            "allow_credentials": {"type": "boolean"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["allowed", "spec_violation", "reason"],
        "properties": {"allowed": {"type": "boolean"}, "spec_violation": {"type": "boolean"}, "reason": {"type": "string"}},
    },
})
def cors_preflight_eval(
    request_origin: str,
    request_method: str,
    allowed_origins: list[str],
    allowed_methods: list[str],
    allow_credentials: bool = False,
) -> dict[str, Any]:
    """Validate CORS origin/method preflight acceptance and wildcard credential hazards."""
    if allow_credentials and "*" in allowed_origins:
        return {"allowed": False, "spec_violation": True, "reason": "Wildcard origin '*' forbidden when allow_credentials=True."}
    orig_ok = "*" in allowed_origins or request_origin in allowed_origins
    meth_ok = request_method.upper() in {m.upper() for m in allowed_methods}
    return {
        "allowed": orig_ok and meth_ok,
        "spec_violation": False,
        "reason": "permitted" if (orig_ok and meth_ok) else "origin_or_method_rejected",
    }


@capability_tool({
    "tool_id": "web.perf.asset_bundle_budget",
    "name": "Frontend JS/CSS/Media Asset Budget Checker",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "performance_seo",
    "description": "Audit frontend asset sizes in KB by type (js, css, image, font) against strict web performance budgets.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Web Vitals Initial Load Asset Budgets"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["assets", "max_total_kb"],
        "properties": {
            "assets": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["name", "kb"]}},
            "max_total_kb": {"type": "number", "minimum": 10},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["total_kb", "within_budget", "over_budget_by_kb"],
        "properties": {"total_kb": {"type": "number"}, "within_budget": {"type": "boolean"}, "over_budget_by_kb": {"type": "number"}},
    },
})
def asset_bundle_budget(assets: list[dict[str, Any]], max_total_kb: float) -> dict[str, Any]:
    """Sum frontend asset weights and verify total budget compliance."""
    tot = sum(float(a["kb"]) for a in assets)
    return {
        "total_kb": round(tot, 2),
        "within_budget": tot <= max_total_kb,
        "over_budget_by_kb": round(max(0.0, tot - max_total_kb), 2),
    }


@capability_tool({
    "tool_id": "web.seo.hreflang_matrix_audit",
    "name": "Multilingual Hreflang Reciprocity Validator",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "performance_seo",
    "description": "Check URL-to-hreflang link mappings for x-default fallback and reciprocal bi-directional confirmations.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Google Search Internationalization Hreflang Spec"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["page_clusters"],
        "properties": {"page_clusters": {"type": "object", "minProperties": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["has_x_default", "broken_reciprocals", "valid"],
        "properties": {"has_x_default": {"type": "boolean"}, "broken_reciprocals": {"type": "array"}, "valid": {"type": "boolean"}},
    },
})
def hreflang_matrix_audit(page_clusters: dict[str, dict[str, str]]) -> dict[str, Any]:
    """Audit multilingual hreflang pages for reciprocal return links."""
    broken: list[str] = []
    has_xdef = all("x-default" in m for m in page_clusters.values()) if page_clusters else False
    for page_url, alternates in page_clusters.items():
        for lang, target_url in alternates.items():
            if target_url in page_clusters and page_url not in page_clusters[target_url].values():
                broken.append(f"{page_url} -> ({lang}) {target_url} missing return tag")
    return {"has_x_default": has_xdef, "broken_reciprocals": broken, "valid": has_xdef and len(broken) == 0}


@capability_tool({
    "tool_id": "web.api.pagination_cursor_codec",
    "name": "HMAC-Signed Keyset Pagination Cursor Codec",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "api_security",
    "description": "Encode or verify an opaque base64url + HMAC-SHA256 keyset pagination cursor cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Opaque Signed Cursor Pagination Pattern"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["action", "secret"],
        "properties": {
            "action": {"type": "string", "enum": ["encode", "decode"]},
            "secret": {"type": "string", "minLength": 4},
            "payload": {"type": "string"},
            "cursor": {"type": "string"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["cursor", "payload", "verified"],
        "properties": {"cursor": {"type": "string"}, "payload": {"type": "string"}, "verified": {"type": "boolean"}},
    },
})
def pagination_cursor_codec(
    action: str, secret: str, payload: str = "", cursor: str = ""
) -> dict[str, Any]:
    """Encode/verify tamper-evident opaque API pagination cursors."""
    if action == "encode":
        b64 = base64.urlsafe_b64encode(payload.encode("utf-8")).decode("ascii").rstrip("=")
        sig = hmac.new(secret.encode("utf-8"), b64.encode("ascii"), hashlib.sha256).hexdigest()[:16]
        return {"cursor": f"{b64}.{sig}", "payload": payload, "verified": True}
    if "." not in cursor:
        return {"cursor": cursor, "payload": "", "verified": False}
    b64, sig = cursor.split(".", 1)
    expected = hmac.new(secret.encode("utf-8"), b64.encode("ascii"), hashlib.sha256).hexdigest()[:16]
    if not hmac.compare_digest(sig, expected):
        return {"cursor": cursor, "payload": "", "verified": False}
    pad = "=" * (-len(b64) % 4)
    decoded = base64.urlsafe_b64decode(b64 + pad).decode("utf-8")
    return {"cursor": cursor, "payload": decoded, "verified": True}
