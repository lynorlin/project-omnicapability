"""Phase 5 expanded verified capabilities for Graphics & UI/UX Design."""

from __future__ import annotations

import math
import re
from html import escape
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "design.color.wcag_large_text_matrix",
    "name": "UI Palette Foreground-Background WCAG Matrix Evaluator",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "color_palette",
    "description": "Compute pairwise WCAG contrast ratios across foreground & background HEX palettes returning AAA/AA/Fail grades.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["WCAG 2.2 Contrast Matrix"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["foregrounds", "backgrounds"],
        "properties": {
            "foregrounds": {"type": "array", "minItems": 1, "items": {"type": "string"}},
            "backgrounds": {"type": "array", "minItems": 1, "items": {"type": "string"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["pairs", "passing_aa_count"],
        "properties": {"pairs": {"type": "array"}, "passing_aa_count": {"type": "integer"}},
    },
})
def wcag_large_text_matrix(foregrounds: list[str], backgrounds: list[str]) -> dict[str, Any]:
    """Evaluate all fg x bg palette pairs against WCAG AA/AAA ratios."""
    def _lum(hx: str) -> float:
        s = hx.strip().lstrip("#")
        if len(s) != 6:
            raise ValueError(f"Expected 6-char hex color, got {hx!r}")
        rgb = [int(s[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
        lin = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb]
        return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]

    pairs = []
    aa_ok = 0
    for fg in foregrounds:
        for bg in backgrounds:
            l1, l2 = _lum(fg), _lum(bg)
            ratio = round((max(l1, l2) + 0.05) / (min(l1, l2) + 0.05), 2)
            grade = "AAA" if ratio >= 7.0 else ("AA" if ratio >= 4.5 else ("AA_Large" if ratio >= 3.0 else "Fail"))
            if ratio >= 4.5:
                aa_ok += 1
            pairs.append({"fg": fg, "bg": bg, "ratio": ratio, "grade": grade})
    return {"pairs": pairs, "passing_aa_count": aa_ok}


@capability_tool({
    "tool_id": "design.tokens.css_raw_color_lint",
    "name": "CSS Raw Hardcoded Color vs Design Token Auditor",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "design_systems",
    "description": "Detect hardcoded hex/rgb literals used outside ':root' CSS custom property definitions.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Design Token Adoption Linting"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["css_text"],
        "properties": {"css_text": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["raw_color_count", "raw_literals", "clean"],
        "properties": {"raw_color_count": {"type": "integer"}, "raw_literals": {"type": "array"}, "clean": {"type": "boolean"}},
    },
})
def css_raw_color_lint(css_text: str) -> dict[str, Any]:
    """Flag raw CSS hex literals outside token definitions."""
    stripped = re.sub(r":root\s*\{[^}]*\}", "", css_text, flags=re.DOTALL)
    hits = re.findall(r"#[0-9A-Fa-f]{3,8}\b", stripped)
    return {"raw_color_count": len(hits), "raw_literals": sorted(set(hits)), "clean": len(hits) == 0}


@capability_tool({
    "tool_id": "design.charts.svg_donut_chart",
    "name": "Vector Inline SVG Proportional Donut Chart Renderer",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "vector_svg",
    "description": "Render an inline vector <svg> donut chart from labeled category counts using stroke-dasharray segments.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SVG Circle Stroke-Dasharray Donut Geometry"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["segments"],
        "properties": {
            "segments": {
                "type": "array",
                "minItems": 1,
                "items": {"type": "object", "required": ["label", "value", "color"]},
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["svg", "total_value", "segment_count"],
        "properties": {"svg": {"type": "string"}, "total_value": {"type": "number"}, "segment_count": {"type": "integer"}},
    },
})
def svg_donut_chart(segments: list[dict[str, Any]]) -> dict[str, Any]:
    """Build clean proportional inline SVG donut rings."""
    tot = sum(max(0.0, float(s["value"])) for s in segments)
    if tot <= 0:
        raise ValueError("Total segment values must be strictly positive.")
    r = 40.0
    circ = 2.0 * math.pi * r
    offset = 0.0
    circles = []
    for s in segments:
        val = max(0.0, float(s["value"]))
        arc = (val / tot) * circ
        circles.append(
            f'<circle cx="60" cy="60" r="40" fill="transparent" stroke="{escape(str(s["color"]))}" '
            f'stroke-width="18" stroke-dasharray="{arc:.2f} {circ:.2f}" stroke-dashoffset="{-offset:.2f}" '
            f'transform="rotate(-90 60 60)"><title>{escape(str(s["label"]))}</title></circle>'
        )
        offset += arc
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" width="120" height="120">{"".join(circles)}</svg>'
    return {"svg": svg, "total_value": round(tot, 3), "segment_count": len(segments)}
