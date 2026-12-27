"""Phase 6 expanded verified capabilities for Website Development."""

from __future__ import annotations

import hashlib
import hmac
import json
from html import escape
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "web.frontend.css_grid_track_calc",
    "name": "Responsive CSS Grid Column Width & Gutter Calculator",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "css_tokens",
    "description": "Compute exact per-column rendered pixel widths inside a CSS Grid given container width, columns, and gap px.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["CSS Grid Layout Module Level 2 Fr Track Math"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["container_px", "columns", "gap_px"],
        "properties": {
            "container_px": {"type": "number", "minimum": 100},
            "columns": {"type": "integer", "minimum": 1, "maximum": 24},
            "gap_px": {"type": "number", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["column_width_px", "total_gap_px", "css_rule"],
        "properties": {"column_width_px": {"type": "number"}, "total_gap_px": {"type": "number"}, "css_rule": {"type": "string"}},
    },
})
def css_grid_track_calc(container_px: float, columns: int, gap_px: float) -> dict[str, Any]:
    """Calculate exact equal-track CSS Grid column pixel widths."""
    tot_gap = max(0, columns - 1) * gap_px
    col_w = (container_px - tot_gap) / columns
    if col_w <= 0:
        raise ValueError("Total gaps exceed container width.")
    return {
        "column_width_px": round(col_w, 2),
        "total_gap_px": round(tot_gap, 2),
        "css_rule": f"display: grid; grid-template-columns: repeat({columns}, minmax(0, 1fr)); gap: {gap_px}px;",
    }


@capability_tool({
    "tool_id": "web.backend.webhook_replay_verify",
    "name": "Timestamped Webhook Replay & HMAC Signature Verifier",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "api_security",
    "description": "Verify Stripe-style t=timestamp,v1=sig headers for HMAC-SHA256 authenticity and replay tolerance window.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Timestamped Signed Webhook Anti-Replay Scheme"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["payload", "secret", "timestamp_sec", "now_epoch", "tolerance_sec"],
        "properties": {
            "payload": {"type": "string"},
            "secret": {"type": "string", "minLength": 4},
            "timestamp_sec": {"type": "integer", "minimum": 0},
            "now_epoch": {"type": "integer", "minimum": 0},
            "tolerance_sec": {"type": "integer", "minimum": 1},
            "signature_hex": {"type": "string"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["signature_hex", "fresh", "verified"],
        "properties": {"signature_hex": {"type": "string"}, "fresh": {"type": "boolean"}, "verified": {"type": "boolean"}},
    },
})
def webhook_replay_verify(
    payload: str,
    secret: str,
    timestamp_sec: int,
    now_epoch: int,
    tolerance_sec: int,
    signature_hex: str | None = None,
) -> dict[str, Any]:
    """Sign and replay-verify timestamped webhook HTTP payloads."""
    signed_msg = f"{timestamp_sec}.{payload}".encode("utf-8")
    expected = hmac.new(secret.encode("utf-8"), signed_msg, hashlib.sha256).hexdigest()
    fresh = abs(now_epoch - timestamp_sec) <= tolerance_sec
    sig_ok = hmac.compare_digest(expected, signature_hex.lower()) if signature_hex is not None else True
    return {"signature_hex": expected, "fresh": fresh, "verified": fresh and sig_ok}


@capability_tool({
    "tool_id": "web.seo.breadcrumb_jsonld_build",
    "name": "Schema.org BreadcrumbList JSON-LD Markup Builder",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "performance_seo",
    "description": "Generate valid schema.org BreadcrumbList JSON-LD structured data script markup from ordered navigation crumbs.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Schema.org BreadcrumbList Structured Data"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["crumbs"],
        "properties": {
            "crumbs": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["name", "url"]}}
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["jsonld", "script_tag"],
        "properties": {"jsonld": {"type": "object"}, "script_tag": {"type": "string"}},
    },
})
def breadcrumb_jsonld_build(crumbs: list[dict[str, str]]) -> dict[str, Any]:
    """Emit structured BreadcrumbList JSON-LD for search engines."""
    data = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": idx, "name": c["name"], "item": c["url"]}
            for idx, c in enumerate(crumbs, start=1)
        ],
    }
    tag = f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>'
    return {"jsonld": data, "script_tag": tag}


@capability_tool({
    "tool_id": "web.perf.lcp_ttfb_budget_audit",
    "name": "Core Web Vitals LCP Phase Breakdown & Budget Auditor",
    "version": "1.0.0",
    "category": "web_development",
    "subcategory": "performance_seo",
    "description": "Sum TTFB, resource load delay, resource load duration, and render delay into LCP ms against the 2500ms Core Web Vitals bar.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Google Core Web Vitals LCP Subpart Diagnostics"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["ttfb_ms", "load_delay_ms", "load_duration_ms", "render_delay_ms"],
        "properties": {
            "ttfb_ms": {"type": "number", "minimum": 0},
            "load_delay_ms": {"type": "number", "minimum": 0},
            "load_duration_ms": {"type": "number", "minimum": 0},
            "render_delay_ms": {"type": "number", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["lcp_ms", "rating", "bottleneck_phase"],
        "properties": {"lcp_ms": {"type": "number"}, "rating": {"type": "string"}, "bottleneck_phase": {"type": "string"}},
    },
})
def lcp_ttfb_budget_audit(
    ttfb_ms: float, load_delay_ms: float, load_duration_ms: float, render_delay_ms: float
) -> dict[str, Any]:
    """Diagnose Core Web Vitals Largest Contentful Paint subparts."""
    parts = {
        "ttfb": ttfb_ms,
        "load_delay": load_delay_ms,
        "load_duration": load_duration_ms,
        "render_delay": render_delay_ms,
    }
    lcp = sum(parts.values())
    rating = "good" if lcp <= 2500.0 else ("needs_improvement" if lcp <= 4000.0 else "poor")
    bottleneck = max(parts.items(), key=lambda kv: kv[1])[0]
    return {"lcp_ms": round(lcp, 1), "rating": rating, "bottleneck_phase": bottleneck}
