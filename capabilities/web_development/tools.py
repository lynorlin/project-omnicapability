"""Website Development department capabilities (HTML a11y, CSS tokens, JWT/CORS, SEO, GraphQL)."""

from __future__ import annotations

import base64
import json
import re
from html import escape
from html.parser import HTMLParser
from typing import Any

from core.runtime.engine import capability_tool


class _A11yHTMLParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.has_lang = False
        self.headings: list[int] = []
        self.missing_alt = 0
        self.inputs_without_id: list[str] = []
        self.label_fors: set[str] = set()
        self.input_ids: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        if tag == "html" and attr_map.get("lang"):
            self.has_lang = True
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.headings.append(int(tag[1]))
        if tag == "img" and "alt" not in attr_map:
            self.missing_alt += 1
        if tag == "label" and attr_map.get("for"):
            self.label_fors.add(str(attr_map["for"]))
        if tag == "input" and attr_map.get("type") not in ("hidden", "submit", "button"):
            if attr_map.get("id"):
                self.input_ids.add(str(attr_map["id"]))
            elif "aria-label" not in attr_map:
                self.inputs_without_id.append(str(attr_map.get("name", "unnamed")))


@capability_tool({
    "tool_id": "web.frontend.html_a11y_audit",
    "name": "HTML Accessibility (WCAG) Auditor",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "frontend_markup",
    "description": "Audit HTML markup for missing html[lang], missing img[alt], unlabelled inputs, and skipped heading hierarchy.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["W3C WCAG 2.2"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["html"],
        "properties": {"html": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["issues", "passed"],
        "properties": {"issues": {"type": "array"}, "passed": {"type": "boolean"}},
    },
})
def html_a11y_audit(html: str) -> dict[str, Any]:
    parser = _A11yHTMLParser()
    parser.feed(html)
    issues: list[str] = []
    if not parser.has_lang:
        issues.append("Missing lang attribute on <html> element.")
    if parser.missing_alt > 0:
        issues.append(f"{parser.missing_alt} <img> element(s) missing alt attribute.")
    for inp in parser.inputs_without_id:
        issues.append(f"Input '{inp}' lacks id/for label or aria-label.")
    for iid in sorted(parser.input_ids - parser.label_fors):
        issues.append(f"Input id='{iid}' has no matching <label for='{iid}'>.")
    for i in range(1, len(parser.headings)):
        if parser.headings[i] - parser.headings[i - 1] > 1:
            issues.append(f"Heading level skipped from h{parser.headings[i-1]} to h{parser.headings[i]}.")
    return {"issues": issues, "passed": len(issues) == 0}


@capability_tool({
    "tool_id": "web.frontend.css_token_compile",
    "name": "Design Token to CSS Variable Compiler",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "frontend_markup",
    "description": "Compile a nested design token dictionary into clean :root CSS custom properties.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["W3C Design Tokens Format"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["tokens"],
        "properties": {"tokens": {"type": "object", "minProperties": 1}, "prefix": {"type": "string"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["css", "variable_count"],
        "properties": {"css": {"type": "string"}, "variable_count": {"type": "integer"}},
    },
})
def css_token_compile(tokens: dict[str, Any], prefix: str = "omni") -> dict[str, Any]:
    lines: list[str] = []

    def walk(obj: dict[str, Any], trail: list[str]) -> None:
        for k, v in obj.items():
            key_slug = re.sub(r"[^a-zA-Z0-9-]+", "-", str(k).lower()).strip("-")
            if isinstance(v, dict) and "value" not in v:
                walk(v, trail + [key_slug])
            else:
                val = v["value"] if isinstance(v, dict) and "value" in v else v
                name = "-".join([prefix] + trail + [key_slug])
                lines.append(f"  --{name}: {val};")

    walk(tokens, [])
    css = ":root {\n" + "\n".join(lines) + "\n}"
    return {"css": css, "variable_count": len(lines)}


@capability_tool({
    "tool_id": "web.backend.jwt_inspect",
    "name": "JWT Structural & Security Inspector",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "web_backend_apis",
    "description": "Decode a JWT token's header and payload locally without verifying signatures, flagging alg=none or missing exp claims.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RFC 7519 JWT"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["token"],
        "properties": {"token": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["header", "payload", "warnings"],
        "properties": {"header": {"type": "object"}, "payload": {"type": "object"}, "warnings": {"type": "array"}},
    },
})
def jwt_inspect(token: str) -> dict[str, Any]:
    parts = token.strip().split(".")
    if len(parts) != 3:
        raise ValueError("Invalid JWT format: expected 3 dot-separated segments.")

    def b64json(seg: str) -> dict[str, Any]:
        padded = seg + "=" * ((4 - len(seg) % 4) % 4)
        return json.loads(base64.urlsafe_b64decode(padded.encode("ascii")).decode("utf-8"))

    header = b64json(parts[0])
    payload = b64json(parts[1])
    warnings: list[str] = []
    if str(header.get("alg", "")).lower() == "none":
        warnings.append("Critical: JWT uses 'alg': 'none'.")
    if "exp" not in payload:
        warnings.append("JWT payload has no 'exp' expiration claim.")
    return {"header": header, "payload": payload, "warnings": warnings}


@capability_tool({
    "tool_id": "web.backend.cors_policy_audit",
    "name": "CORS Configuration Security Auditor",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "web_backend_apis",
    "description": "Audit CORS allow_origins and allow_credentials policies for wildcard+credential or insecure HTTP risks.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Fetch Standard CORS"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["allow_origins", "allow_credentials"],
        "properties": {
            "allow_origins": {"type": "array", "items": {"type": "string"}},
            "allow_credentials": {"type": "boolean"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["risks", "secure"],
        "properties": {"risks": {"type": "array"}, "secure": {"type": "boolean"}},
    },
})
def cors_policy_audit(allow_origins: list[str], allow_credentials: bool) -> dict[str, Any]:
    risks: list[str] = []
    if "*" in allow_origins and allow_credentials:
        risks.append("Wildcard origin '*' combined with allow_credentials=True violates CORS safety.")
    elif "*" in allow_origins:
        risks.append("Wildcard origin '*' exposes endpoints to any third-party site.")
    for orig in allow_origins:
        if orig.startswith("http://") and "localhost" not in orig and "127.0.0.1" not in orig:
            risks.append(f"Non-local plain HTTP origin allowed: {orig}")
    return {"risks": risks, "secure": len(risks) == 0}


@capability_tool({
    "tool_id": "web.seo.json_ld_generate",
    "name": "Schema.org JSON-LD Structured Data Generator",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "seo_performance",
    "description": "Generate valid Schema.org JSON-LD metadata blocks for SoftwareApplication, Article, or Organization.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Schema.org JSON-LD"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["schema_type", "name", "url"],
        "properties": {
            "schema_type": {"type": "string", "enum": ["SoftwareApplication", "Article", "Organization"]},
            "name": {"type": "string"},
            "url": {"type": "string"},
            "description": {"type": "string"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["json_ld", "script_tag"],
        "properties": {"json_ld": {"type": "object"}, "script_tag": {"type": "string"}},
    },
})
def json_ld_generate(schema_type: str, name: str, url: str, description: str = "") -> dict[str, Any]:
    doc: dict[str, Any] = {
        "@context": "https://schema.org",
        "@type": schema_type,
        "name": name,
        "url": url,
    }
    if description:
        doc["description"] = description
    tag = f'<script type="application/ld+json">\n{json.dumps(doc, indent=2)}\n</script>'
    return {"json_ld": doc, "script_tag": tag}


@capability_tool({
    "tool_id": "web.seo.sitemap_xml_generate",
    "name": "XML Sitemap Generator",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "seo_performance",
    "description": "Generate an XML sitemap conforming to sitemaps.org protocol from a list of URL entries.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["sitemaps.org protocol 0.9"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["urls"],
        "properties": {
            "urls": {"type": "array", "items": {"type": "string"}, "minItems": 1},
            "changefreq": {"type": "string"},
            "priority": {"type": "number", "minimum": 0.0, "maximum": 1.0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["xml", "url_count"],
        "properties": {"xml": {"type": "string"}, "url_count": {"type": "integer"}},
    },
})
def sitemap_xml_generate(urls: list[str], changefreq: str = "weekly", priority: float = 0.8) -> dict[str, Any]:
    entries = []
    for u in urls:
        entries.append(
            f"  <url>\n    <loc>{escape(u)}</loc>\n    <changefreq>{escape(changefreq)}</changefreq>\n    <priority>{priority:.1f}</priority>\n  </url>"
        )
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(entries) + "\n</urlset>"
    return {"xml": xml, "url_count": len(urls)}


@capability_tool({
    "tool_id": "web.seo.meta_audit",
    "name": "HTML Head SEO Metadata Auditor",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "seo_performance",
    "description": "Check title length, meta description presence/length, canonical link, and viewport meta tag in HTML.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Web SEO technical checklist"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["html"],
        "properties": {"html": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["title", "warnings", "score"],
        "properties": {"title": {"type": "string"}, "warnings": {"type": "array"}, "score": {"type": "integer"}},
    },
})
def meta_audit(html: str) -> dict[str, Any]:
    title_m = re.search(r"<title>(.*?)</title>", html, re.IGNORECASE | re.DOTALL)
    title = title_m.group(1).strip() if title_m else ""
    warnings: list[str] = []
    if not title:
        warnings.append("Missing <title> tag.")
    elif len(title) > 65:
        warnings.append("Title exceeds 65 characters.")
    if not re.search(r'<meta[^>]+name=["\']description["\']', html, re.IGNORECASE):
        warnings.append("Missing meta description tag.")
    if not re.search(r'<meta[^>]+name=["\']viewport["\']', html, re.IGNORECASE):
        warnings.append("Missing responsive viewport meta tag.")
    if not re.search(r'<link[^>]+rel=["\']canonical["\']', html, re.IGNORECASE):
        warnings.append("Missing canonical link tag.")
    score = max(0, 100 - len(warnings) * 20)
    return {"title": title, "warnings": warnings, "score": score}


@capability_tool({
    "tool_id": "web.api.graphql_sdl_inspect",
    "name": "GraphQL SDL Schema Inspector",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "web_backend_apis",
    "description": "Parse GraphQL Schema Definition Language (SDL) text to extract types, queries, mutations, and enums.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["GraphQL Specification"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["sdl"],
        "properties": {"sdl": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["types", "enums", "queries", "mutations"],
        "properties": {
            "types": {"type": "array"},
            "enums": {"type": "array"},
            "queries": {"type": "array"},
            "mutations": {"type": "array"},
        },
    },
})
def graphql_sdl_inspect(sdl: str) -> dict[str, Any]:
    types = re.findall(r"\btype\s+([A-Za-z_][A-Za-z0-9_]*)", sdl)
    enums = re.findall(r"\benum\s+([A-Za-z_][A-Za-z0-9_]*)", sdl)

    def extract_fields(block_name: str) -> list[str]:
        m = re.search(rf"\btype\s+{block_name}\s*\{{(.*?)\}}", sdl, re.DOTALL)
        if not m:
            return []
        fields = []
        for line in m.group(1).splitlines():
            clean = line.strip()
            if clean and not clean.startswith("#"):
                fname = re.match(r"([A-Za-z_][A-Za-z0-9_]*)", clean)
                if fname:
                    fields.append(fname.group(1))
        return fields

    return {
        "types": types,
        "enums": enums,
        "queries": extract_fields("Query"),
        "mutations": extract_fields("Mutation"),
    }
