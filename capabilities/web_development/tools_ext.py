"""Website Development Phase 2 capabilities (CSS specificity, robots.txt, token-bucket rate limit, cookies)."""

from __future__ import annotations

import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "web.frontend.css_specificity",
    "name": "CSS Selector Specificity Calculator",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "frontend_markup",
    "description": "Compute W3C CSS Selectors Level 4 specificity tuples (id, class/attr/pseudo-class, type/pseudo-element) and rank selectors.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["W3C Selectors Level 4 Specificity"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["selectors"],
        "properties": {"selectors": {"type": "array", "items": {"type": "string", "minLength": 1}, "minItems": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["results", "highest_selector"],
        "properties": {"results": {"type": "array"}, "highest_selector": {"type": "string"}},
    },
})
def css_specificity(selectors: list[str]) -> dict[str, Any]:
    results = []
    for sel in selectors:
        ids = len(re.findall(r"#[A-Za-z_-][A-Za-z0-9_-]*", sel))
        cleaned = re.sub(r"#[A-Za-z_-][A-Za-z0-9_-]*", " ", sel)
        attrs = len(re.findall(r"\[[^\]]+\]", cleaned))
        cleaned = re.sub(r"\[[^\]]+\]", " ", cleaned)
        pseudo_els = len(re.findall(r"::[A-Za-z-]+", cleaned))
        cleaned = re.sub(r"::[A-Za-z-]+", " ", cleaned)
        classes = len(re.findall(r"\.[A-Za-z_-][A-Za-z0-9_-]*", cleaned))
        pseudo_cls = len(re.findall(r":[A-Za-z-]+", cleaned))
        cleaned = re.sub(r"(\.[A-Za-z_-][A-Za-z0-9_-]*|:[A-Za-z-]+)", " ", cleaned)
        types = len(re.findall(r"\b[A-Za-z][A-Za-z0-9-]*\b", cleaned))
        tup = [ids, classes + attrs + pseudo_cls, types + pseudo_els]
        results.append({"selector": sel, "specificity": tup})
    ranked = sorted(results, key=lambda r: tuple(r["specificity"]), reverse=True)
    return {"results": ranked, "highest_selector": ranked[0]["selector"]}


@capability_tool({
    "tool_id": "web.seo.robots_txt_audit",
    "name": "robots.txt Directive Parser & Path Tester",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "seo_performance",
    "description": "Parse robots.txt User-agent, Allow, Disallow, and Sitemap rules and evaluate whether a URL path is crawlable.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RFC 9309 Robots Exclusion Protocol"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["robots_txt", "test_path"],
        "properties": {
            "robots_txt": {"type": "string"},
            "test_path": {"type": "string"},
            "user_agent": {"type": "string"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["allowed", "sitemaps"],
        "properties": {"allowed": {"type": "boolean"}, "sitemaps": {"type": "array"}},
    },
})
def robots_txt_audit(robots_txt: str, test_path: str, user_agent: str = "*") -> dict[str, Any]:
    sitemaps: list[str] = []
    active = False
    matched_rules: list[tuple[int, bool]] = []
    for raw in robots_txt.splitlines():
        ln = raw.split("#", 1)[0].strip()
        if not ln or ":" not in ln:
            continue
        k, v = [p.strip() for p in ln.split(":", 1)]
        kl = k.lower()
        if kl == "sitemap":
            sitemaps.append(v)
        elif kl == "user-agent":
            active = (v == "*" or v.lower() == user_agent.lower())
        elif active and kl in ("allow", "disallow") and v:
            if test_path.startswith(v):
                matched_rules.append((len(v), kl == "allow"))
    if not matched_rules:
        allowed = True
    else:
        matched_rules.sort(key=lambda x: (-x[0], not x[1]))
        allowed = matched_rules[0][1]
    return {"allowed": allowed, "sitemaps": sitemaps}


@capability_tool({
    "tool_id": "web.api.rate_limit_simulate",
    "name": "Token-Bucket API Rate Limiter Simulator",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "web_backend_apis",
    "description": "Simulate a token-bucket rate limiter over request timestamps in seconds, reporting allowed vs HTTP 429 throttled counts.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Token bucket rate-limiting algorithm"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["capacity", "refill_per_sec", "timestamps_sec"],
        "properties": {
            "capacity": {"type": "number", "exclusiveMinimum": 0},
            "refill_per_sec": {"type": "number", "exclusiveMinimum": 0},
            "timestamps_sec": {"type": "array", "items": {"type": "number", "minimum": 0}, "minItems": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["allowed_count", "throttled_count", "decisions"],
        "properties": {
            "allowed_count": {"type": "integer"},
            "throttled_count": {"type": "integer"},
            "decisions": {"type": "array"},
        },
    },
})
def rate_limit_simulate(capacity: float, refill_per_sec: float, timestamps_sec: list[float]) -> dict[str, Any]:
    tokens = float(capacity)
    last_t = float(timestamps_sec[0])
    decisions: list[bool] = []
    for ts in sorted(timestamps_sec):
        tokens = min(capacity, tokens + max(0.0, ts - last_t) * refill_per_sec)
        last_t = ts
        if tokens >= 1.0:
            tokens -= 1.0
            decisions.append(True)
        else:
            decisions.append(False)
    allowed = sum(1 for d in decisions if d)
    return {"allowed_count": allowed, "throttled_count": len(decisions) - allowed, "decisions": decisions}


@capability_tool({
    "tool_id": "web.backend.cookie_security_audit",
    "name": "Set-Cookie Security Header Auditor",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "web_backend_apis",
    "description": "Audit HTTP Set-Cookie header strings for missing Secure, HttpOnly, and SameSite attributes.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RFC 6265bis HTTP State Management"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["set_cookie_header"],
        "properties": {"set_cookie_header": {"type": "string", "minLength": 3}},
    },
    "output_schema": {
        "type": "object",
        "required": ["warnings", "hardened"],
        "properties": {"warnings": {"type": "array"}, "hardened": {"type": "boolean"}},
    },
})
def cookie_security_audit(set_cookie_header: str) -> dict[str, Any]:
    attrs = [p.strip().lower() for p in set_cookie_header.split(";")[1:]]
    warnings: list[str] = []
    if "secure" not in attrs:
        warnings.append("Missing Secure attribute.")
    if "httponly" not in attrs:
        warnings.append("Missing HttpOnly attribute.")
    if not any(a.startswith("samesite=") for a in attrs):
        warnings.append("Missing SameSite attribute (Lax or Strict recommended).")
    elif "samesite=none" in attrs and "secure" not in attrs:
        warnings.append("SameSite=None requires Secure.")
    return {"warnings": warnings, "hardened": len(warnings) == 0}
