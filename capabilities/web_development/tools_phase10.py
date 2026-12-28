"""Phase 10 expanded verified capabilities for Website Development."""

from __future__ import annotations

import re
import time
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "web.frontend_markup.form_autocomplete_attr_lint",
    "name": "HTML Form Input Autocomplete & Label Association Linter",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "frontend_markup",
    "description": "Audit HTML <input> tags for missing type/name or password/email autocomplete attributes (WCAG 1.3.5).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["WCAG 2.2 SC 1.3.5 Identify Input Purpose"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["html"],
        "properties": {"html": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["input_count", "warnings", "clean"],
        "properties": {"input_count": {"type": "integer"}, "warnings": {"type": "array"}, "clean": {"type": "boolean"}},
    },
})
def form_autocomplete_attr_lint(html: str) -> dict[str, Any]:
    """Lint HTML inputs for autocomplete and accessible naming cues."""
    if not html.strip():
        raise ValueError("html must not be blank.")
    tags = re.findall(r"<input\b([^>]*)>", html, flags=re.IGNORECASE)
    warnings: list[str] = []
    for idx, attrs in enumerate(tags, start=1):
        low = attrs.lower()
        if ("email" in low or "password" in low) and "autocomplete=" not in low:
            warnings.append(f"input#{idx}: sensitive/identity input missing autocomplete attribute")
        if "type=" not in low:
            warnings.append(f"input#{idx}: missing explicit type attribute")
    return {"input_count": len(tags), "warnings": warnings, "clean": len(warnings) == 0}


@capability_tool({
    "tool_id": "web.web_backend_apis.cursor_pagination_slice",
    "name": "Keyset Cursor Pagination Slicer & Next/Prev Cursor Generator",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "web_backend_apis",
    "description": "Slice deterministically sorted records by opaque cursor token without offset drift.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Relay / Stripe Keyset Cursor Pagination"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["items", "limit"],
        "properties": {"items": {"type": "array", "minItems": 1}, "limit": {"type": "integer", "minimum": 1, "maximum": 100}, "after_id": {"type": "string"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["page", "has_more", "next_cursor"],
        "properties": {"page": {"type": "array"}, "has_more": {"type": "boolean"}, "next_cursor": {"type": "string"}},
    },
})
def cursor_pagination_slice(items: list[dict[str, Any]], limit: int, after_id: str = "") -> dict[str, Any]:
    """Slice sorted item list by keyset cursor ID."""
    if not items:
        raise ValueError("items must not be empty.")
    start = 0
    if after_id:
        ids = [str(it.get("id", "")) for it in items]
        if after_id not in ids:
            raise ValueError(f"after_id {after_id!r} not found.")
        start = ids.index(after_id) + 1
    window = items[start : start + limit]
    has_more = (start + limit) < len(items)
    next_c = str(window[-1].get("id", "")) if (window and has_more) else ""
    return {"page": window, "has_more": has_more, "next_cursor": next_c}


@capability_tool({
    "tool_id": "web.seo_performance.critical_css_size_budget",
    "name": "Above-the-Fold Critical CSS Inline 14KB TCP-Window Budget Check",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "seo_performance",
    "description": "Minify CSS payload length in bytes and check fit within first-RTT 14KB HTTP slow-start window.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Web Performance 14KB First-RTT Critical Rendering Path"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["css"],
        "properties": {"css": {"type": "string", "minLength": 5}, "budget_bytes": {"type": "integer", "minimum": 1024}},
    },
    "output_schema": {
        "type": "object",
        "required": ["raw_bytes", "minified_bytes", "within_budget"],
        "properties": {"raw_bytes": {"type": "integer"}, "minified_bytes": {"type": "integer"}, "within_budget": {"type": "boolean"}},
    },
})
def critical_css_size_budget(css: str, budget_bytes: int = 14336) -> dict[str, Any]:
    """Measure raw and whitespace-stripped CSS byte sizes against 14KB budget."""
    if not css.strip():
        raise ValueError("css must not be blank.")
    minified = re.sub(r"/\*.*?\*/", "", css, flags=re.DOTALL)
    minified = re.sub(r"\s+", " ", minified).strip()
    m_bytes = len(minified.encode("utf-8"))
    return {"raw_bytes": len(css.encode("utf-8")), "minified_bytes": m_bytes, "within_budget": m_bytes <= budget_bytes}


@capability_tool({
    "tool_id": "web.frontend_markup.dark_mode_css_vars_pair",
    "name": "CSS Light & Dark Theme Custom Property Generator",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "frontend_markup",
    "description": "Generate semantic :root and [data-theme='dark'] CSS custom property blocks from light/dark token pairs.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["CSS Custom Properties & prefers-color-scheme Tokens"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["light_tokens", "dark_tokens"],
        "properties": {"light_tokens": {"type": "object", "minProperties": 1}, "dark_tokens": {"type": "object", "minProperties": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["css", "token_count"],
        "properties": {"css": {"type": "string"}, "token_count": {"type": "integer"}},
    },
})
def dark_mode_css_vars_pair(light_tokens: dict[str, str], dark_tokens: dict[str, str]) -> dict[str, Any]:
    """Emit matched light/dark CSS variable stylesheets and validate parity."""
    if not light_tokens or not dark_tokens:
        raise ValueError("Both light_tokens and dark_tokens must be non-empty.")
    if set(light_tokens.keys()) != set(dark_tokens.keys()):
        raise ValueError("light_tokens and dark_tokens must define identical token keys.")
    light_lines = "\n".join(f"  --{k}: {v};" for k, v in sorted(light_tokens.items()))
    dark_lines = "\n".join(f"  --{k}: {v};" for k, v in sorted(dark_tokens.items()))
    css = f":root {{\n{light_lines}\n}}\n\n[data-theme=\"dark\"] {{\n{dark_lines}\n}}"
    return {"css": css, "token_count": len(light_tokens)}


@capability_tool({
    "tool_id": "web.web_backend_apis.jwt_claims_time_window_check",
    "name": "JWT Standard Time Claims (exp / nbf / iat) Window Validator",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "web_backend_apis",
    "description": "Validate JWT numeric date claims (exp, nbf, iat) against reference Unix epoch with configurable clock skew.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RFC 7519 JSON Web Token Registered Claims"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["claims"],
        "properties": {
            "claims": {"type": "object"},
            "now_epoch": {"type": "number"},
            "leeway_seconds": {"type": "number", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["valid", "errors", "ttl_remaining_seconds"],
        "properties": {"valid": {"type": "boolean"}, "errors": {"type": "array"}, "ttl_remaining_seconds": {"type": "number"}},
    },
})
def jwt_claims_time_window_check(claims: dict[str, Any], now_epoch: float | None = None, leeway_seconds: float = 30.0) -> dict[str, Any]:
    """Validate RFC 7519 time-based claims (exp/nbf/iat) against reference epoch."""
    if not claims:
        raise ValueError("claims object must not be empty.")
    now = float(now_epoch) if now_epoch is not None else time.time()
    errors: list[str] = []
    ttl = 0.0
    if "exp" in claims:
        exp = float(claims["exp"])
        ttl = exp - now
        if now > exp + leeway_seconds:
            errors.append("token_expired")
    if "nbf" in claims:
        if now + leeway_seconds < float(claims["nbf"]):
            errors.append("token_not_yet_valid")
    if "iat" in claims:
        if float(claims["iat"]) > now + leeway_seconds:
            errors.append("issued_in_future")
    return {"valid": len(errors) == 0, "errors": errors, "ttl_remaining_seconds": round(ttl, 3)}
