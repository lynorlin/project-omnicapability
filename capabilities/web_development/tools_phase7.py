"""Phase 7 expanded verified capabilities for Website Development."""

from __future__ import annotations

import re
from html import escape
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "web.frontend.css_clamp_fluid_verify",
    "name": "Fluid CSS clamp(min, vw, max) Viewport Slope Verifier",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "frontend_markup",
    "description": "Compute exact linear CSS clamp(minPx, slope*vw + intercept, maxPx) formula and sample rendered sizes at breakpoints.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["CSS Values & Units Level 4 Fluid Type Scaling"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["min_px", "max_px", "min_vw", "max_vw"],
        "properties": {
            "min_px": {"type": "number", "minimum": 8},
            "max_px": {"type": "number", "minimum": 8},
            "min_vw": {"type": "number", "minimum": 240},
            "max_vw": {"type": "number", "minimum": 320},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["css_clamp", "tablet_768_px"],
        "properties": {"css_clamp": {"type": "string"}, "tablet_768_px": {"type": "number"}},
    },
})
def css_clamp_fluid_verify(min_px: float, max_px: float, min_vw: float, max_vw: float) -> dict[str, Any]:
    """Compute fluid CSS clamp() expression and mid-viewport sample."""
    if max_vw <= min_vw or max_px <= min_px:
        raise ValueError("max_vw must exceed min_vw and max_px must exceed min_px.")
    slope = (max_px - min_px) / (max_vw - min_vw)
    intercept = min_px - slope * min_vw
    vw_coeff = slope * 100.0
    sign = "+" if intercept >= 0 else "-"
    expr = f"clamp({min_px}px, {vw_coeff:.3f}vw {sign} {abs(intercept):.3f}px, {max_px}px)"
    t_val = min(max_px, max(min_px, slope * 768.0 + intercept))
    return {"css_clamp": expr, "tablet_768_px": round(t_val, 2)}


@capability_tool({
    "tool_id": "web.backend.etag_weak_strong_match",
    "name": "HTTP RFC 9110 If-None-Match Weak/Strong ETag Evaluator",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "web_backend_apis",
    "description": "Evaluate HTTP If-None-Match request header against current resource ETag cleanly under RFC 9110 weak comparison.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RFC 9110 Section 13.1.2 If-None-Match Weak Comparison"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["if_none_match", "current_etag"],
        "properties": {"if_none_match": {"type": "string", "minLength": 1}, "current_etag": {"type": "string", "minLength": 3}},
    },
    "output_schema": {
        "type": "object",
        "required": ["matched", "http_status"],
        "properties": {"matched": {"type": "boolean"}, "http_status": {"type": "integer"}},
    },
})
def etag_weak_strong_match(if_none_match: str, current_etag: str) -> dict[str, Any]:
    """Evaluate weak ETag equality returning 304 Not Modified vs 200 OK."""
    def _opaque(tag: str) -> str:
        t = tag.strip()
        if t.startswith("W/"):
            t = t[2:].strip()
        return t

    cand = if_none_match.strip()
    if cand == "*":
        return {"matched": True, "http_status": 304}
    cur_op = _opaque(current_etag)
    tags = [_opaque(part) for part in cand.split(",") if part.strip()]
    hit = cur_op in tags
    return {"matched": hit, "http_status": 304 if hit else 200}


@capability_tool({
    "tool_id": "web.seo.robots_disallow_path_eval",
    "name": "RFC 9309 robots.txt Longest-Match Crawler Path Evaluator",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "seo_performance",
    "description": "Evaluate whether a crawler user-agent is permitted to fetch a target URL path under RFC 9309 longest-match precedence.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RFC 9309 Robots Exclusion Protocol"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["robots_txt", "user_agent", "path"],
        "properties": {
            "robots_txt": {"type": "string", "minLength": 5},
            "user_agent": {"type": "string", "minLength": 1},
            "path": {"type": "string", "minLength": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["allowed", "matched_rule"],
        "properties": {"allowed": {"type": "boolean"}, "matched_rule": {"type": ["string", "null"]}},
    },
})
def robots_disallow_path_eval(robots_txt: str, user_agent: str, path: str) -> dict[str, Any]:
    """Evaluate RFC 9309 Allow/Disallow prefix rules cleanly."""
    groups: dict[str, list[tuple[str, str]]] = {}
    cur_agents: list[str] = []
    for raw in robots_txt.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        k, v = [p.strip() for p in line.split(":", 1)]
        kl = k.lower()
        if kl == "user-agent":
            cur_agents = [v.lower()]
            groups.setdefault(v.lower(), [])
        elif kl in ("allow", "disallow") and cur_agents and v:
            for a in cur_agents:
                groups.setdefault(a, []).append((kl, v))
    rules = groups.get(user_agent.lower()) or groups.get("*") or []
    best_len = -1
    best_allow = True
    best_rule: str | None = None
    for directive, pat in rules:
        if path.startswith(pat):
            if len(pat) > best_len or (len(pat) == best_len and directive == "allow"):
                best_len = len(pat)
                best_allow = directive == "allow"
                best_rule = f"{directive}: {pat}"
    return {"allowed": best_allow, "matched_rule": best_rule}


@capability_tool({
    "tool_id": "web.frontend.svg_icon_sprite_build",
    "name": "Inline SVG <symbol> Icon Sprite Sheet Bundler",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "frontend_markup",
    "description": "Compile named SVG path icons into a single accessible hidden <svg><symbol> sprite sheet for <use href='#id'> reuse.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SVG Symbol Sprite Reuse Performance Pattern"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["icons"],
        "properties": {
            "icons": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["id", "viewbox", "path_d"]}}
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["sprite_svg", "symbol_count"],
        "properties": {"sprite_svg": {"type": "string"}, "symbol_count": {"type": "integer"}},
    },
})
def svg_icon_sprite_build(icons: list[dict[str, str]]) -> dict[str, Any]:
    """Assemble clean reusable SVG <symbol> sprite markup."""
    syms = []
    for ic in icons:
        iid = re.sub(r"[^a-zA-Z0-9_-]", "", ic["id"])
        if not iid:
            raise ValueError("Icon id cannot be empty.")
        vb = escape(ic["viewbox"])
        pd = escape(ic["path_d"])
        syms.append(f'  <symbol id="{iid}" viewBox="{vb}"><path d="{pd}" fill="currentColor"/></symbol>')
    sprite = '<svg xmlns="http://www.w3.org/2000/svg" style="display:none">\n' + "\n".join(syms) + "\n</svg>"
    return {"sprite_svg": sprite, "symbol_count": len(syms)}
