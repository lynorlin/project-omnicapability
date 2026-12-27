"""Phase 5 expanded verified capabilities for Website Development."""

from __future__ import annotations

from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "web.frontend.aria_live_audit",
    "name": "HTML Dynamic Status & ARIA Live-Region Auditor",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "frontend_a11y",
    "description": "Inspect HTML alert/status widgets via lxml for aria-live ('polite'|'assertive') and role='status'|'alert'.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["WAI-ARIA Live Regions Specification"],
    "dependencies": ["lxml"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["html"],
        "properties": {"html": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["live_region_count", "valid_regions"],
        "properties": {"live_region_count": {"type": "integer"}, "valid_regions": {"type": "boolean"}},
    },
})
def aria_live_audit(html: str) -> dict[str, Any]:
    """Verify live status/toast containers expose proper aria-live attributes."""
    from lxml import html as lxml_html

    doc = lxml_html.fromstring(html)
    els = doc.xpath("//*[@aria-live] | //*[@role='alert'] | //*[@role='status']")
    valid_vals = {"polite", "assertive", "off"}
    ok = len(els) > 0 and all(
        el.attrib.get("aria-live", "polite") in valid_vals for el in els
    )
    return {"live_region_count": len(els), "valid_regions": ok}


@capability_tool({
    "tool_id": "web.seo.canonical_link_audit",
    "name": "HTML <link rel='canonical'> Uniqueness & HTTPS Auditor",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "performance_seo",
    "description": "Verify HTML <head> defines exactly one absolute HTTPS rel='canonical' URL via lxml.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RFC 6596 Canonical Link Relation"],
    "dependencies": ["lxml"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["html"],
        "properties": {"html": {"type": "string", "minLength": 10}},
    },
    "output_schema": {
        "type": "object",
        "required": ["canonical_urls", "valid"],
        "properties": {"canonical_urls": {"type": "array", "items": {"type": "string"}}, "valid": {"type": "boolean"}},
    },
})
def canonical_link_audit(html: str) -> dict[str, Any]:
    """Audit canonical link uniqueness and HTTPS scheme."""
    from lxml import html as lxml_html

    doc = lxml_html.fromstring(html)
    urls = [el.attrib.get("href", "").strip() for el in doc.xpath("//link[@rel='canonical']")]
    valid = len(urls) == 1 and urls[0].startswith("https://")
    return {"canonical_urls": urls, "valid": valid}


@capability_tool({
    "tool_id": "web.backend.rate_header_rfc_build",
    "name": "IETF Draft RateLimit HTTP Headers Builder",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "api_security",
    "description": "Construct standard RateLimit-Limit, RateLimit-Remaining, RateLimit-Reset, and Retry-After HTTP headers cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["IETF RateLimit Header Fields Draft"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["limit", "used", "reset_seconds"],
        "properties": {
            "limit": {"type": "integer", "minimum": 1},
            "used": {"type": "integer", "minimum": 0},
            "reset_seconds": {"type": "integer", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["headers", "throttled"],
        "properties": {"headers": {"type": "object"}, "throttled": {"type": "boolean"}},
    },
})
def rate_header_rfc_build(limit: int, used: int, reset_seconds: int) -> dict[str, Any]:
    """Build standard API rate-limiting response headers."""
    rem = max(0, limit - used)
    throttled = used >= limit
    hdrs = {
        "RateLimit-Limit": str(limit),
        "RateLimit-Remaining": str(rem),
        "RateLimit-Reset": str(reset_seconds),
    }
    if throttled:
        hdrs["Retry-After"] = str(max(1, reset_seconds))
    return {"headers": hdrs, "throttled": throttled}
