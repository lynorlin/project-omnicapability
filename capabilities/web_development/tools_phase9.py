"""Phase 9 expanded verified capabilities for Website Development."""

from __future__ import annotations

import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "web.frontend_markup.html_heading_outline_lint",
    "name": "HTML Document <h1>..<h6> Outline & Skip-Level Auditor",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "frontend_markup",
    "description": "Audit HTML heading sequence ensuring single <h1> landmark and zero skipped heading levels per WCAG 1.3.1.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["WCAG 2.2 SC 1.3.1 HTML Document Heading Hierarchy"],
    "dependencies": ["lxml"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["html"],
        "properties": {"html": {"type": "string", "minLength": 8}},
    },
    "output_schema": {
        "type": "object",
        "required": ["h1_count", "skipped_jumps", "valid"],
        "properties": {"h1_count": {"type": "integer"}, "skipped_jumps": {"type": "array"}, "valid": {"type": "boolean"}},
    },
})
def html_heading_outline_lint(html: str) -> dict[str, Any]:
    """Check HTML h1-h6 heading outline for missing h1 or skipped steps."""
    from lxml import html as lxml_html

    doc = lxml_html.fromstring(html)
    headings = doc.xpath("//h1 | //h2 | //h3 | //h4 | //h5 | //h6")
    if not headings:
        raise ValueError("No heading elements present in HTML.")
    levels = [int(h.tag[1]) for h in headings]
    skips = [f"h{levels[i-1]}->h{levels[i]}" for i in range(1, len(levels)) if levels[i] > levels[i - 1] + 1]
    h1_cnt = levels.count(1)
    return {"h1_count": h1_cnt, "skipped_jumps": skips, "valid": h1_cnt == 1 and not skips}


@capability_tool({
    "tool_id": "web.web_backend_apis.cache_control_ttl_eval",
    "name": "HTTP Cache-Control CDN vs Browser TTL Policy Evaluator",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "web_backend_apis",
    "description": "Parse RFC 9111 Cache-Control directives reporting browser max-age, shared CDN s-maxage, no-store, and cacheability.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RFC 9111 HTTP Caching Cache-Control Directives"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["header_value"],
        "properties": {"header_value": {"type": "string", "minLength": 4}},
    },
    "output_schema": {
        "type": "object",
        "required": ["cdn_cacheable", "browser_ttl_s", "cdn_ttl_s"],
        "properties": {"cdn_cacheable": {"type": "boolean"}, "browser_ttl_s": {"type": "integer"}, "cdn_ttl_s": {"type": "integer"}},
    },
})
def cache_control_ttl_eval(header_value: str) -> dict[str, Any]:
    """Compute effective browser and shared CDN cache TTL from Cache-Control."""
    low = header_value.lower()
    if "no-store" in low or "private" in low:
        m_age = re.search(r"(?<!s-)max-age\s*=\s*(\d+)", low)
        b_ttl = 0 if "no-store" in low else (int(m_age.group(1)) if m_age else 0)
        return {"cdn_cacheable": False, "browser_ttl_s": b_ttl, "cdn_ttl_s": 0}
    m_age = re.search(r"(?<!s-)max-age\s*=\s*(\d+)", low)
    s_age = re.search(r"s-maxage\s*=\s*(\d+)", low)
    b_ttl = int(m_age.group(1)) if m_age else 0
    c_ttl = int(s_age.group(1)) if s_age else b_ttl
    return {"cdn_cacheable": c_ttl > 0, "browser_ttl_s": b_ttl, "cdn_ttl_s": c_ttl}


@capability_tool({
    "tool_id": "web.seo_performance.jsonld_article_schema_lint",
    "name": "Schema.org Article JSON-LD Rich-Snippet Readiness Auditor",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "seo_performance",
    "description": "Audit Article/BlogPosting JSON-LD dicts verifying required SEO properties (headline, datePublished, author, image).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Google Search Article Structured Data Requirements"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["jsonld"],
        "properties": {"jsonld": {"type": "object"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["missing_properties", "rich_result_eligible"],
        "properties": {"missing_properties": {"type": "array"}, "rich_result_eligible": {"type": "boolean"}},
    },
})
def jsonld_article_schema_lint(jsonld: dict[str, Any]) -> dict[str, Any]:
    """Validate Schema.org Article/NewsArticle JSON-LD required fields."""
    if not jsonld:
        raise ValueError("jsonld payload must not be empty.")
    reqs = ("headline", "datePublished", "author", "image")
    missing = [r for r in reqs if not jsonld.get(r)]
    return {"missing_properties": missing, "rich_result_eligible": len(missing) == 0}


@capability_tool({
    "tool_id": "web.frontend_markup.aria_button_vs_link_lint",
    "name": "HTML Interactive Button vs Link & Clickable Div Accessibility Linter",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "frontend_markup",
    "description": "Flag clickable <div> elements lacking role/tabindex and <a> anchors missing href for keyboard navigation.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["WCAG 2.2 SC 2.1.1 Keyboard Navigation HTML Semantics"],
    "dependencies": ["lxml"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["html"],
        "properties": {"html": {"type": "string", "minLength": 8}},
    },
    "output_schema": {
        "type": "object",
        "required": ["violations", "accessible"],
        "properties": {"violations": {"type": "array"}, "accessible": {"type": "boolean"}},
    },
})
def aria_button_vs_link_lint(html: str) -> dict[str, Any]:
    """Audit interactive anchor/div keyboard accessibility semantics."""
    from lxml import html as lxml_html

    doc = lxml_html.fromstring(html)
    viols: list[str] = []
    for a in doc.xpath("//a"):
        if not a.attrib.get("href"):
            viols.append("<a> missing href attribute")
    for div in doc.xpath("//div[@onclick] | //span[@onclick]"):
        if not (div.attrib.get("role") and "tabindex" in div.attrib):
            viols.append(f"<{div.tag} onclick> missing role and tabindex")
    return {"violations": viols, "accessible": len(viols) == 0}


@capability_tool({
    "tool_id": "web.web_backend_apis.openapi_param_collision_check",
    "name": "OpenAPI Path Template {Param} vs Declared Parameter Auditor",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "web_backend_apis",
    "description": "Verify OpenAPI route path template variables ('/users/{id}') match declared in='path' parameter names cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["OpenAPI 3.1 Path Templating Parameter Contract"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["path_template", "declared_path_params"],
        "properties": {"path_template": {"type": "string", "minLength": 2}, "declared_path_params": {"type": "array", "items": {"type": "string"}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["undeclared_in_template", "unused_declared", "consistent"],
        "properties": {"undeclared_in_template": {"type": "array"}, "unused_declared": {"type": "array"}, "consistent": {"type": "boolean"}},
    },
})
def openapi_param_collision_check(
    path_template: str, declared_path_params: list[str]
) -> dict[str, Any]:
    """Compare OpenAPI {param} template tokens against declared path parameters."""
    tmpl = set(re.findall(r"\{([^}]+)\}", path_template))
    decl = set(declared_path_params)
    if not tmpl and not decl:
        raise ValueError("Route contains neither template params nor declared params.")
    return {
        "undeclared_in_template": sorted(tmpl - decl),
        "unused_declared": sorted(decl - tmpl),
        "consistent": tmpl == decl,
    }
