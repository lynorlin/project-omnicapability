"""Phase 6 expanded verified capabilities for Graphics & UI/UX Design."""

from __future__ import annotations

from html import escape
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "design.color.relative_luminance_sort",
    "name": "WCAG Relative Luminance Palette Ramp Sorter",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "color_palette",
    "description": "Sort arbitrary HEX color swatches from lightest to darkest by WCAG 2.2 linearized relative luminance Y.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["WCAG 2.2 Relative Luminance Definition"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["hex_colors"],
        "properties": {"hex_colors": {"type": "array", "minItems": 2, "items": {"type": "string"}}},
    },
    "output_schema": {
        "type": "object",
        "required": ["sorted_light_to_dark", "luminance_values"],
        "properties": {"sorted_light_to_dark": {"type": "array"}, "luminance_values": {"type": "array"}},
    },
})
def relative_luminance_sort(hex_colors: list[str]) -> dict[str, Any]:
    """Order HEX swatches cleanly by perceptual relative luminance."""
    def _lum(hx: str) -> float:
        s = hx.strip().lstrip("#")
        if len(s) != 6:
            raise ValueError(f"Expected 6-digit hex color: {hx!r}")
        rgb = [int(s[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
        lin = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb]
        return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]

    items = sorted(((_lum(h), h.upper()) for h in hex_colors), key=lambda x: x[0], reverse=True)
    return {
        "sorted_light_to_dark": [h for _l, h in items],
        "luminance_values": [round(l, 5) for l, _h in items],
    }


@capability_tool({
    "tool_id": "design.typography.line_length_cpl",
    "name": "Editorial Prose Measure (Characters-Per-Line) Ergonomics Checker",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "layout_typography",
    "description": "Estimate characters per line from column pixel width and body font size against the 45-75 CPL readability band.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Bringhurst Elements of Typographic Style 45-75 CPL Rule"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["container_px", "font_size_px"],
        "properties": {"container_px": {"type": "number", "minimum": 120}, "font_size_px": {"type": "number", "minimum": 10}},
    },
    "output_schema": {
        "type": "object",
        "required": ["estimated_cpl", "optimal_measure", "verdict"],
        "properties": {"estimated_cpl": {"type": "number"}, "optimal_measure": {"type": "boolean"}, "verdict": {"type": "string"}},
    },
})
def line_length_cpl(container_px: float, font_size_px: float) -> dict[str, Any]:
    """Check editorial line measure width against optimal 45-75 CPL bounds."""
    avg_char_w = font_size_px * 0.48
    cpl = container_px / avg_char_w
    verdict = "optimal" if 45.0 <= cpl <= 75.0 else ("too_narrow" if cpl < 45.0 else "too_wide")
    return {"estimated_cpl": round(cpl, 1), "optimal_measure": verdict == "optimal", "verdict": verdict}


@capability_tool({
    "tool_id": "design.svg.badge_shield_build",
    "name": "Editorial Flat SVG Status Shield Renderer",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "vector_svg",
    "description": "Generate a crisp inline flat two-panel SVG status badge without external badge services.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Local Self-Contained SVG Badge Composition"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["label", "status"],
        "properties": {
            "label": {"type": "string", "minLength": 1},
            "status": {"type": "string", "minLength": 1},
            "accent_hex": {"type": "string"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["svg", "total_width"],
        "properties": {"svg": {"type": "string"}, "total_width": {"type": "integer"}},
    },
})
def badge_shield_build(label: str, status: str, accent_hex: str = "#346538") -> dict[str, Any]:
    """Render clean local inline SVG status shield."""
    lw = max(44, len(label) * 7 + 16)
    sw = max(44, len(status) * 7 + 16)
    tot = lw + sw
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{tot}" height="20" role="img">'
        f'<rect width="{lw}" height="20" fill="#222220" rx="3"/>'
        f'<rect x="{lw}" width="{sw}" height="20" fill="{escape(accent_hex)}" rx="3"/>'
        f'<text x="{lw/2}" y="14" fill="#FFFFFF" font-family="sans-serif" font-size="11" text-anchor="middle">{escape(label)}</text>'
        f'<text x="{lw + sw/2}" y="14" fill="#FFFFFF" font-family="sans-serif" font-size="11" text-anchor="middle">{escape(status)}</text>'
        "</svg>"
    )
    return {"svg": svg, "total_width": tot}


@capability_tool({
    "tool_id": "design.image.channel_stats_pillow",
    "name": "Image RGB Per-Channel Brightness & Spread Analyzer",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "image_processing",
    "description": "Compute RGB channel means, standard deviations, and dynamic extrema via Pillow ImageStat.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Pillow ImageStat Quantitative Color Inspection"],
    "dependencies": ["pillow"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["image_path"],
        "properties": {"image_path": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["channel_means", "channel_stddev", "extrema"],
        "properties": {"channel_means": {"type": "array"}, "channel_stddev": {"type": "array"}, "extrema": {"type": "array"}},
    },
})
def channel_stats_pillow(image_path: str) -> dict[str, Any]:
    """Extract RGB statistical moments cleanly via Pillow ImageStat."""
    from PIL import Image, ImageStat

    with Image.open(image_path) as im:
        st = ImageStat.Stat(im.convert("RGB"))
        return {
            "channel_means": [round(m, 2) for m in st.mean],
            "channel_stddev": [round(s, 2) for s in st.stddev],
            "extrema": [[int(a), int(b)] for a, b in st.extrema],
        }
