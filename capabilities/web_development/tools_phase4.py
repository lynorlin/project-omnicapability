"""Phase 4 expanded verified capabilities for Website Development."""

from __future__ import annotations

from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "web.security.csrf_samesite_audit",
    "name": "Session Cookie SameSite & CSRF Token Posture Auditor",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "api_security",
    "description": "Audit session cookie flags (SameSite, HttpOnly, Secure) and CSRF synchronizer token flags against OWASP rules.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["OWASP Cross-Site Request Forgery Prevention Cheat Sheet"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["samesite", "http_only", "secure", "csrf_token_verified"],
        "properties": {
            "samesite": {"type": "string", "enum": ["Strict", "Lax", "None", "Unset"]},
            "http_only": {"type": "boolean"},
            "secure": {"type": "boolean"},
            "csrf_token_verified": {"type": "boolean"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["issues", "csrf_protected"],
        "properties": {"issues": {"type": "array", "items": {"type": "string"}}, "csrf_protected": {"type": "boolean"}},
    },
})
def csrf_samesite_audit(
    samesite: str, http_only: bool, secure: bool, csrf_token_verified: bool
) -> dict[str, Any]:
    """Audit browser cookie flags and CSRF protection posture."""
    issues: list[str] = []
    if not http_only:
        issues.append("Session cookie missing HttpOnly flag.")
    if not secure:
        issues.append("Session cookie missing Secure flag.")
    if samesite == "None" and not csrf_token_verified:
        issues.append("SameSite=None requires verified CSRF token on state-changing requests.")
    if samesite == "Unset":
        issues.append("SameSite policy should explicitly be Strict or Lax.")
    return {"issues": issues, "csrf_protected": len(issues) == 0}


@capability_tool({
    "tool_id": "web.frontend.responsive_srcset_build",
    "name": "Responsive HTML Image srcset & sizes Markup Builder",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "performance_seo",
    "description": "Generate responsive <img srcset='...' sizes='...'> HTML markup cleanly from width breakpoints.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["HTML Living Standard Responsive Images"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["base_path", "widths", "alt_text"],
        "properties": {
            "base_path": {"type": "string", "minLength": 1},
            "widths": {"type": "array", "minItems": 2, "items": {"type": "integer", "minimum": 100}},
            "alt_text": {"type": "string", "minLength": 1},
            "ext": {"type": "string"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["srcset", "img_tag"],
        "properties": {"srcset": {"type": "string"}, "img_tag": {"type": "string"}},
    },
})
def responsive_srcset_build(base_path: str, widths: list[int], alt_text: str, ext: str = "webp") -> dict[str, Any]:
    """Generate clean responsive image srcset HTML attribute."""
    from html import escape

    ordered = sorted(widths)
    clean_base = base_path.rstrip("/")
    entries = [f"{clean_base}-{w}.{ext} {w}w" for w in ordered]
    srcset = ", ".join(entries)
    img_tag = f'<img src="{escape(clean_base)}-{ordered[-1]}.{escape(ext)}" srcset="{escape(srcset)}" sizes="(max-width: 768px) 100vw, 50vw" alt="{escape(alt_text)}" loading="lazy">'
    return {"srcset": srcset, "img_tag": img_tag}


@capability_tool({
    "tool_id": "web.seo.open_graph_validate",
    "name": "HTML OpenGraph & Social Meta Tag Auditor",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "performance_seo",
    "description": "Extract and validate OpenGraph meta tags (og:title, og:description, og:image, og:type) from HTML via lxml.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["OpenGraph Protocol Specification"],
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
        "required": ["found_tags", "missing_required", "valid"],
        "properties": {"found_tags": {"type": "object"}, "missing_required": {"type": "array"}, "valid": {"type": "boolean"}},
    },
})
def open_graph_validate(html: str) -> dict[str, Any]:
    """Audit OpenGraph social sharing metadata tags."""
    from lxml import html as lxml_html

    doc = lxml_html.fromstring(html)
    found: dict[str, str] = {}
    for el in doc.xpath("//meta[@property]"):
        prop = el.attrib.get("property", "")
        if prop.startswith("og:"):
            found[prop] = el.attrib.get("content", "")
    req = ["og:title", "og:description", "og:image", "og:type"]
    missing = [r for r in req if not found.get(r, "").strip()]
    return {"found_tags": found, "missing_required": missing, "valid": len(missing) == 0}
