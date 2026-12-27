"""Phase 11 expanded verified capabilities for Website Development."""

from __future__ import annotations

import json
import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "web.frontend_markup.csp_inline_script_audit",
    "name": "HTML Inline Script & Event Handler Nonce Migration Linter",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "frontend_markup",
    "description": "Detect inline <script> blocks without src/nonce attributes and inline DOM on*= event attributes in HTML.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["W3C Content Security Policy Level 3 Strict Nonce Hygiene"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["html"],
        "properties": {"html": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["inline_scripts_missing_nonce", "inline_event_handlers", "strict_csp_ready"],
        "properties": {"inline_scripts_missing_nonce": {"type": "integer"}, "inline_event_handlers": {"type": "integer"}, "strict_csp_ready": {"type": "boolean"}},
    },
})
def csp_inline_script_audit(html: str) -> dict[str, Any]:
    """Scan HTML for CSP script-src unsafe-inline blockers."""
    if not html.strip():
        raise ValueError("html must not be blank.")
    scripts = re.findall(r"<script\b([^>]*)>", html, flags=re.IGNORECASE)
    missing_nonce = sum(1 for attrs in scripts if "src=" not in attrs.lower() and "nonce=" not in attrs.lower())
    events = len(re.findall(r"\bon[a-z]+\s*=", html, flags=re.IGNORECASE))
    return {
        "inline_scripts_missing_nonce": missing_nonce,
        "inline_event_handlers": events,
        "strict_csp_ready": (missing_nonce == 0 and events == 0),
    }


@capability_tool({
    "tool_id": "web.web_backend_apis.cors_vary_origin_cache_check",
    "name": "CORS Allow-Origin Dynamic Vary Header CDN Cache Poisoning Audit",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "web_backend_apis",
    "description": "Verify HTTP responses returning dynamic Access-Control-Allow-Origin also emit Vary: Origin to prevent CDN poisoning.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Fetch Standard CORS Vary Header Caching Requirement"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["headers"],
        "properties": {"headers": {"type": "object", "minProperties": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["safe", "issue"],
        "properties": {"safe": {"type": "boolean"}, "issue": {"type": "string"}},
    },
})
def cors_vary_origin_cache_check(headers: dict[str, str]) -> dict[str, Any]:
    """Audit CORS response headers for missing Vary: Origin on non-wildcard responses."""
    norm = {str(k).lower(): str(v).strip() for k, v in headers.items()}
    acao = norm.get("access-control-allow-origin", "")
    vary = [v.strip().lower() for v in norm.get("vary", "").split(",") if v.strip()]
    if acao and acao != "*" and "origin" not in vary:
        return {"safe": False, "issue": "Specific Access-Control-Allow-Origin returned without Vary: Origin"}
    if norm.get("access-control-allow-credentials", "").lower() == "true" and acao == "*":
        return {"safe": False, "issue": "Wildcard Access-Control-Allow-Origin combined with credentials"}
    return {"safe": True, "issue": ""}


@capability_tool({
    "tool_id": "web.seo_performance.jsonld_faqpage_schema_build",
    "name": "Schema.org FAQPage JSON-LD Rich Snippet Markup Generator",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "seo_performance",
    "description": "Compile validated question/answer pairs into Google Search compliant Schema.org FAQPage JSON-LD.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Schema.org FAQPage Structured Data Specification"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["faqs"],
        "properties": {"faqs": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["question", "answer"]}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["jsonld", "script_tag", "item_count"],
        "properties": {"jsonld": {"type": "object"}, "script_tag": {"type": "string"}, "item_count": {"type": "integer"}},
    },
})
def jsonld_faqpage_schema_build(faqs: list[dict[str, str]]) -> dict[str, Any]:
    """Generate Schema.org FAQPage JSON-LD object and script block."""
    if not faqs:
        raise ValueError("faqs must not be empty.")
    entities = []
    for item in faqs:
        q, a = str(item["question"]).strip(), str(item["answer"]).strip()
        if not q or not a:
            raise ValueError("Each FAQ must have non-empty question and answer.")
        entities.append({"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}})
    doc = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": entities}
    tag = '<script type="application/ld+json">\n' + json.dumps(doc, indent=2) + "\n</script>"
    return {"jsonld": doc, "script_tag": tag, "item_count": len(entities)}


@capability_tool({
    "tool_id": "web.web_backend_apis.webhook_exponential_retry_plan",
    "name": "HTTP Webhook Exponential Retry Schedule & Retry-After Respecter",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "web_backend_apis",
    "description": "Compute retry delays after 429/503 responses honoring HTTP Retry-After seconds or capped exponential backoff.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RFC 9110 Retry-After HTTP Header Semantics"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["status_code", "attempt", "base_seconds", "max_seconds"],
        "properties": {
            "status_code": {"type": "integer", "minimum": 100, "maximum": 599},
            "attempt": {"type": "integer", "minimum": 0},
            "base_seconds": {"type": "number", "exclusiveMinimum": 0},
            "max_seconds": {"type": "number", "exclusiveMinimum": 0},
            "retry_after_header": {"type": "number", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["should_retry", "wait_seconds"],
        "properties": {"should_retry": {"type": "boolean"}, "wait_seconds": {"type": "number"}},
    },
})
def webhook_exponential_retry_plan(
    status_code: int,
    attempt: int,
    base_seconds: float,
    max_seconds: float,
    retry_after_header: float | None = None,
) -> dict[str, Any]:
    """Decide HTTP webhook retry eligibility and delay honoring Retry-After."""
    retryable = status_code in (408, 425, 429) or status_code >= 500
    if not retryable:
        return {"should_retry": False, "wait_seconds": 0.0}
    exp = min(max_seconds, base_seconds * (2 ** attempt))
    wait = max(exp, float(retry_after_header)) if retry_after_header is not None else exp
    return {"should_retry": True, "wait_seconds": round(wait, 2)}


@capability_tool({
    "tool_id": "web.frontend_markup.table_scope_headers_lint",
    "name": "HTML Accessible Data Table <th> Scope Attribute Auditor",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "frontend_markup",
    "description": "Audit HTML <table> markup for <th> header cells missing scope attributes (WCAG 1.3.1 Info and Relationships).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["WCAG 2.2 SC 1.3.1 Accessible Tables H63"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["html"],
        "properties": {"html": {"type": "string", "minLength": 10}},
    },
    "output_schema": {
        "type": "object",
        "required": ["th_count", "missing_scope_count", "compliant"],
        "properties": {"th_count": {"type": "integer"}, "missing_scope_count": {"type": "integer"}, "compliant": {"type": "boolean"}},
    },
})
def table_scope_headers_lint(html: str) -> dict[str, Any]:
    """Verify HTML table header cells define explicit scope attributes."""
    if "<table" not in html.lower():
        raise ValueError("html must contain a <table> element.")
    ths = re.findall(r"<th\b([^>]*)>", html, flags=re.IGNORECASE)
    missing = sum(1 for attrs in ths if not re.search(r"\bscope\s*=", attrs, flags=re.IGNORECASE))
    return {"th_count": len(ths), "missing_scope_count": missing, "compliant": len(ths) > 0 and missing == 0}
