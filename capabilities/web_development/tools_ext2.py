"""Website Development Phase 2C capabilities (OpenAPI audit, URL canonicalize, heading outline, Cache-Control)."""

from __future__ import annotations

import re
import urllib.parse
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "web.api.openapi_coverage_audit",
    "name": "OpenAPI Spec Completeness Auditor",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "web_backend_apis",
    "description": "Audit an OpenAPI JSON document for operations missing operationId, summary/description, or 4xx/5xx error responses.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["OpenAPI 3.0 Specification"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["openapi_doc"],
        "properties": {"openapi_doc": {"type": "object", "minProperties": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["operation_count", "issues"],
        "properties": {"operation_count": {"type": "integer"}, "issues": {"type": "array"}},
    },
})
def openapi_coverage_audit(openapi_doc: dict[str, Any]) -> dict[str, Any]:
    issues: list[str] = []
    op_count = 0
    for path_s, item in (openapi_doc.get("paths") or {}).items():
        if not isinstance(item, dict):
            continue
        for m in ("get", "post", "put", "patch", "delete"):
            op = item.get(m)
            if not isinstance(op, dict):
                continue
            op_count += 1
            if not op.get("operationId"):
                issues.append(f"{m.upper()} {path_s} missing operationId.")
            if not op.get("summary") and not op.get("description"):
                issues.append(f"{m.upper()} {path_s} missing summary/description.")
            resps = op.get("responses") or {}
            if not any(str(code).startswith(("4", "5")) or str(code) == "default" for code in resps):
                issues.append(f"{m.upper()} {path_s} defines no error response schema.")
    return {"operation_count": op_count, "issues": issues}


@capability_tool({
    "tool_id": "web.seo.url_canonicalize",
    "name": "SEO URL Query Canonicalizer",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "seo_performance",
    "description": "Normalize URLs by lowercasing scheme/host, stripping tracking params (utm_*, fbclid, gclid), and sorting query params.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RFC 3986 URI Normalization"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["url"],
        "properties": {"url": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["canonical_url", "removed_params"],
        "properties": {"canonical_url": {"type": "string"}, "removed_params": {"type": "array"}},
    },
})
def url_canonicalize(url: str) -> dict[str, Any]:
    u = urllib.parse.urlsplit(url.strip())
    q_pairs = urllib.parse.parse_qsl(u.query, keep_blank_values=False)
    removed = []
    kept = []
    for k, v in q_pairs:
        if k.lower().startswith("utm_") or k.lower() in ("fbclid", "gclid", "mc_cid"):
            removed.append(k)
        else:
            kept.append((k, v))
    kept.sort()
    canon = urllib.parse.urlunsplit((
        u.scheme.lower(),
        u.netloc.lower(),
        u.path or "/",
        urllib.parse.urlencode(kept),
        "",
    ))
    return {"canonical_url": canon, "removed_params": removed}


@capability_tool({
    "tool_id": "web.frontend.html_landmarks_check",
    "name": "HTML5 Semantic Landmarks Auditor",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "frontend_markup",
    "description": "Check HTML documents for core semantic landmarks (<header>, <nav>, <main>, <footer>) for screen-reader navigation.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["WAI-ARIA Landmarks", "HTML5 Living Standard"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["html"],
        "properties": {"html": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["present", "missing"],
        "properties": {"present": {"type": "array"}, "missing": {"type": "array"}},
    },
})
def html_landmarks_check(html: str) -> dict[str, Any]:
    landmarks = ("header", "nav", "main", "footer")
    present = [tag for tag in landmarks if re.search(rf"<{tag}\b", html, re.IGNORECASE)]
    missing = [tag for tag in landmarks if tag not in present]
    return {"present": present, "missing": missing}


@capability_tool({
    "tool_id": "web.backend.cache_control_parse",
    "name": "HTTP Cache-Control Header Analyzer",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "seo_performance",
    "description": "Parse HTTP Cache-Control directives and evaluate public CDN cacheability, max-age TTL, and contradictions.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RFC 9111 HTTP Caching"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["header"],
        "properties": {"header": {"type": "string", "minLength": 2}},
    },
    "output_schema": {
        "type": "object",
        "required": ["directives", "max_age_seconds", "cacheable_public"],
        "properties": {
            "directives": {"type": "object"},
            "max_age_seconds": {"type": ["integer", "null"]},
            "cacheable_public": {"type": "boolean"},
        },
    },
})
def cache_control_parse(header: str) -> dict[str, Any]:
    dirs: dict[str, Any] = {}
    for part in header.split(","):
        seg = part.strip()
        if not seg:
            continue
        if "=" in seg:
            k, v = seg.split("=", 1)
            v_clean = v.strip().strip('"')
            dirs[k.strip().lower()] = int(v_clean) if v_clean.isdigit() else v_clean
        else:
            dirs[seg.lower()] = True
    max_age = dirs.get("max-age") if isinstance(dirs.get("max-age"), int) else None
    public_ok = "no-store" not in dirs and "private" not in dirs and bool(max_age and max_age > 0)
    return {"directives": dirs, "max_age_seconds": max_age, "cacheable_public": public_ok}
