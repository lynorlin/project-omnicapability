"""Phase 4 expanded verified capabilities for Graphics & UI/UX Design."""

from __future__ import annotations

from html import escape
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "design.typography.fluid_clamp_css",
    "name": "Responsive CSS clamp() Fluid Typography Generator",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "layout_typography",
    "description": "Calculate linear viewport interpolation parameters to emit exact CSS font-size: clamp(min, preferred, max).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Utopia Fluid Type Scale Interpolation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["min_px", "max_px", "min_vw_px", "max_vw_px"],
        "properties": {
            "min_px": {"type": "number", "minimum": 8},
            "max_px": {"type": "number", "minimum": 10},
            "min_vw_px": {"type": "number", "minimum": 240},
            "max_vw_px": {"type": "number", "minimum": 480},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["css_clamp", "slope_vw", "intercept_rem"],
        "properties": {"css_clamp": {"type": "string"}, "slope_vw": {"type": "number"}, "intercept_rem": {"type": "number"}},
    },
})
def fluid_clamp_css(min_px: float, max_px: float, min_vw_px: float, max_vw_px: float) -> dict[str, Any]:
    """Generate viewport-interpolated CSS clamp() font sizing."""
    if max_vw_px <= min_vw_px or max_px < min_px:
        raise ValueError("Require max_vw_px > min_vw_px and max_px >= min_px.")
    slope = (max_px - min_px) / (max_vw_px - min_vw_px)
    intercept_px = min_px - slope * min_vw_px
    slope_vw = round(slope * 100.0, 4)
    intercept_rem = round(intercept_px / 16.0, 4)
    min_rem = round(min_px / 16.0, 4)
    max_rem = round(max_px / 16.0, 4)
    css = f"clamp({min_rem}rem, {intercept_rem}rem + {slope_vw}vw, {max_rem}rem)"
    return {"css_clamp": css, "slope_vw": slope_vw, "intercept_rem": intercept_rem}


@capability_tool({
    "tool_id": "design.color.tint_shade_ramp",
    "name": "50-900 Brand Color Tonal Scale Generator",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "color_palette",
    "description": "Synthesize a 10-step (50..900) HEX tint and shade ramp anchored around a brand primary HEX color.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Design System Tonal Color Ramps"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["base_hex"],
        "properties": {"base_hex": {"type": "string", "minLength": 6}},
    },
    "output_schema": {
        "type": "object",
        "required": ["scale", "step_count"],
        "properties": {"scale": {"type": "object"}, "step_count": {"type": "integer"}},
    },
})
def tint_shade_ramp(base_hex: str) -> dict[str, Any]:
    """Interpolate clean tint/shade stops from a single base HEX."""
    s = base_hex.strip().lstrip("#")
    if len(s) != 6:
        raise ValueError("Expected 6-digit hex color.")
    r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)

    def _mix(target: tuple[int, int, int], w: float) -> str:
        nr = round(r * (1.0 - w) + target[0] * w)
        ng = round(g * (1.0 - w) + target[1] * w)
        nb = round(b * (1.0 - w) + target[2] * w)
        return f"#{nr:02X}{ng:02X}{nb:02X}"

    stops = [
        ("50", (255, 255, 255), 0.92),
        ("100", (255, 255, 255), 0.80),
        ("200", (255, 255, 255), 0.62),
        ("300", (255, 255, 255), 0.42),
        ("400", (255, 255, 255), 0.20),
        ("500", (r, g, b), 0.0),
        ("600", (17, 17, 17), 0.16),
        ("700", (17, 17, 17), 0.34),
        ("800", (17, 17, 17), 0.52),
        ("900", (17, 17, 17), 0.70),
    ]
    scale = {lbl: _mix(tgt, w) for lbl, tgt, w in stops}
    return {"scale": scale, "step_count": len(scale)}


@capability_tool({
    "tool_id": "design.svg.sparkline_path",
    "name": "Inline SVG Sparkline Vector Generator",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "vector_svg",
    "description": "Normalize a numeric time-series into a crisp inline <svg> polyline sparkline scaled cleanly inside viewBox.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Tufte Inline Micro-Sparkline SVG Geometry"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["values"],
        "properties": {
            "values": {"type": "array", "minItems": 2, "items": {"type": "number"}},
            "width": {"type": "integer", "minimum": 40},
            "height": {"type": "integer", "minimum": 16},
            "stroke_hex": {"type": "string"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["svg", "points_attribute"],
        "properties": {"svg": {"type": "string"}, "points_attribute": {"type": "string"}},
    },
})
def sparkline_path(
    values: list[float], width: int = 160, height: int = 40, stroke_hex: str = "#1F4E5F"
) -> dict[str, Any]:
    """Generate a compact vector SVG sparkline for dashboards."""
    lo, hi = min(values), max(values)
    span = (hi - lo) or 1.0
    pad = 4.0
    coords: list[str] = []
    for idx, v in enumerate(values):
        x = pad + (idx / (len(values) - 1)) * (width - 2 * pad)
        y = (height - pad) - ((v - lo) / span) * (height - 2 * pad)
        coords.append(f"{x:.1f},{y:.1f}")
    pts = " ".join(coords)
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">'
        f'<polyline fill="none" stroke="{escape(stroke_hex)}" stroke-width="2" points="{pts}"/></svg>'
    )
    return {"svg": svg, "points_attribute": pts}
