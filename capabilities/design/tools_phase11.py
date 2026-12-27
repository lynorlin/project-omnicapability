"""Phase 11 expanded verified capabilities for Graphics & UI/UX."""

from __future__ import annotations

import math
from typing import Any

from core.runtime.engine import capability_tool


def _hex_to_rgb01(h: str) -> tuple[float, float, float]:
    s = h.strip().lstrip("#")
    if len(s) != 6:
        raise ValueError(f"Expected #RRGGBB hex color, got {h!r}")
    return (int(s[0:2], 16) / 255.0, int(s[2:4], 16) / 255.0, int(s[4:6], 16) / 255.0)


def _srgb_to_lin(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _lin_to_srgb(c: float) -> float:
    c = max(0.0, min(1.0, c))
    return 12.92 * c if c <= 0.0031308 else 1.055 * (c ** (1.0 / 2.4)) - 0.055


def _rgb_to_lab(h: str) -> tuple[float, float, float]:
    r, g, b = (_srgb_to_lin(v) for v in _hex_to_rgb01(h))
    x = (0.4124564 * r + 0.3575761 * g + 0.1804375 * b) / 0.95047
    y = (0.2126729 * r + 0.7151522 * g + 0.0721750 * b) / 1.00000
    z = (0.0193339 * r + 0.1191920 * g + 0.9503041 * b) / 1.08883

    def f(t: float) -> float:
        return t ** (1.0 / 3.0) if t > 0.008856 else (7.787 * t + 16.0 / 116.0)

    fx, fy, fz = f(x), f(y), f(z)
    return (116.0 * fy - 16.0, 500.0 * (fx - fy), 200.0 * (fy - fz))


@capability_tool({
    "tool_id": "design.color_accessibility.oklch_lightness_ramp_gen",
    "name": "Perceptual Linear-Light Stepped Monochromatic #HEX Color Ramp",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "color_accessibility",
    "description": "Generate N perceptual tint-to-shade #HEX stops smoothly interpolated in linear sRGB space around a brand seed.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Linear Light Color Scale Interpolation"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["seed_hex", "steps"],
        "properties": {"seed_hex": {"type": "string", "minLength": 7, "maxLength": 7}, "steps": {"type": "integer", "minimum": 3, "maximum": 15}},
    },
    "output_schema": {
        "type": "object",
        "required": ["ramp_hex", "step_count"],
        "properties": {"ramp_hex": {"type": "array"}, "step_count": {"type": "integer"}},
    },
})
def oklch_lightness_ramp_gen(seed_hex: str, steps: int = 9) -> dict[str, Any]:
    """Generate an N-step tint-to-shade scale preserving hue in linear RGB."""
    lr, lg, lb = (_srgb_to_lin(v) for v in _hex_to_rgb01(seed_hex))
    ramp: list[str] = []
    mid = (steps - 1) / 2.0
    for i in range(steps):
        if i <= mid:
            t = i / max(1.0, mid)
            r = 0.96 * (1.0 - t) + lr * t
            g = 0.96 * (1.0 - t) + lg * t
            b = 0.96 * (1.0 - t) + lb * t
        else:
            t = (i - mid) / max(1.0, steps - 1 - mid)
            r = lr * (1.0 - t) + 0.04 * t
            g = lg * (1.0 - t) + 0.04 * t
            b = lb * (1.0 - t) + 0.04 * t
        sr, sg, sb = (round(_lin_to_srgb(v) * 255) for v in (r, g, b))
        ramp.append(f"#{sr:02X}{sg:02X}{sb:02X}")
    return {"ramp_hex": ramp, "step_count": len(ramp)}


@capability_tool({
    "tool_id": "design.vector_layout.css_grid_subgrid_span_audit",
    "name": "CSS Grid Card Span Symmetry & Orphan Last-Row Gap Detector",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "vector_layout",
    "description": "Audit total grid items and card column spans against track counts to detect dangling partial rows.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["CSS Grid Bento Layout Symmetry Auditing"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["columns", "item_spans"],
        "properties": {"columns": {"type": "integer", "minimum": 1, "maximum": 24}, "item_spans": {"type": "array", "minItems": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["rows_used", "trailing_empty_cells", "balanced"],
        "properties": {"rows_used": {"type": "integer"}, "trailing_empty_cells": {"type": "integer"}, "balanced": {"type": "boolean"}},
    },
})
def css_grid_subgrid_span_audit(columns: int, item_spans: list[int]) -> dict[str, Any]:
    """Pack spanned grid items row-wise and detect partial trailing gap cells."""
    if not item_spans or any(int(s) < 1 or int(s) > columns for s in item_spans):
        raise ValueError("Each item span must be in [1, columns].")
    rows = 1
    used_in_row = 0
    for s in item_spans:
        span = int(s)
        if used_in_row + span > columns:
            rows += 1
            used_in_row = span
        else:
            used_in_row += span
    trailing = columns - used_in_row if used_in_row > 0 else 0
    return {"rows_used": rows, "trailing_empty_cells": trailing, "balanced": trailing == 0}


@capability_tool({
    "tool_id": "design.image_processing.pillow_png_alpha_border_check",
    "name": "Pillow Transparent PNG Edge-Bleed & Trim Margin Inspector",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "image_processing",
    "description": "Inspect outer 1px border alpha pixels of an image to detect clipped graphics or empty transparent margins.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["UI Icon Export Trim & Alpha Bleed QA"],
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
        "required": ["has_alpha", "edge_opaque_pixels", "clean_transparent_margin"],
        "properties": {"has_alpha": {"type": "boolean"}, "edge_opaque_pixels": {"type": "integer"}, "clean_transparent_margin": {"type": "boolean"}},
    },
})
def pillow_png_alpha_border_check(image_path: str) -> dict[str, Any]:
    """Verify outer 1px border alpha transparency via Pillow."""
    from PIL import Image

    with Image.open(image_path) as im:
        has_alpha = "A" in im.getbands()
        rgba = im.convert("RGBA")
        w, h = rgba.size
        alpha = rgba.getchannel("A")
        edge_opaque = 0
        for x in range(w):
            if alpha.getpixel((x, 0)) > 0:
                edge_opaque += 1
            if h > 1 and alpha.getpixel((x, h - 1)) > 0:
                edge_opaque += 1
        for y in range(1, h - 1):
            if alpha.getpixel((0, y)) > 0:
                edge_opaque += 1
            if w > 1 and alpha.getpixel((w - 1, y)) > 0:
                edge_opaque += 1
    return {"has_alpha": has_alpha, "edge_opaque_pixels": edge_opaque, "clean_transparent_margin": has_alpha and edge_opaque == 0}


@capability_tool({
    "tool_id": "design.color_accessibility.color_delta_e_cie76",
    "name": "Perceptual CIELAB CIE76 Delta-E Color Distance Calculator",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "color_accessibility",
    "description": "Compute D65 sRGB->CIELAB coordinates and Euclidean CIE76 Delta-E perceptual difference between two #HEX colors.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["CIE 1976 (L*, a*, b*) Delta-E* Perceptual Metric"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["hex_a", "hex_b"],
        "properties": {"hex_a": {"type": "string", "minLength": 7, "maxLength": 7}, "hex_b": {"type": "string", "minLength": 7, "maxLength": 7}},
    },
    "output_schema": {
        "type": "object",
        "required": ["delta_e_76", "visually_distinct"],
        "properties": {"delta_e_76": {"type": "number"}, "visually_distinct": {"type": "boolean"}},
    },
})
def color_delta_e_cie76(hex_a: str, hex_b: str) -> dict[str, Any]:
    """Compute perceptual CIE76 Delta-E* distance between two sRGB HEX tokens."""
    la, aa, ba = _rgb_to_lab(hex_a)
    lb, ab, bb = _rgb_to_lab(hex_b)
    de = math.sqrt((la - lb) ** 2 + (aa - ab) ** 2 + (ba - bb) ** 2)
    return {"delta_e_76": round(de, 4), "visually_distinct": de >= 2.3}


@capability_tool({
    "tool_id": "design.vector_layout.typography_line_height_ratio",
    "name": "Editorial Typography Font Size, Line Height & Baseline Rhythm",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "vector_layout",
    "description": "Derive crisp CSS unitless line-height and 4px baseline-aligned px height from font size and measure CPL.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Bringhurst Typographic Vertical Rhythm & CSS Line-Height"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["font_size_px", "measure_cpl"],
        "properties": {"font_size_px": {"type": "number", "minimum": 10, "maximum": 96}, "measure_cpl": {"type": "integer", "minimum": 20, "maximum": 120}},
    },
    "output_schema": {
        "type": "object",
        "required": ["unitless_ratio", "baseline_px"],
        "properties": {"unitless_ratio": {"type": "number"}, "baseline_px": {"type": "integer"}},
    },
})
def typography_line_height_ratio(font_size_px: float, measure_cpl: int) -> dict[str, Any]:
    """Compute editorial CSS line-height snapped to a 4px vertical baseline grid."""
    base_ratio = 1.6 if font_size_px <= 18 else (1.35 if font_size_px <= 32 else 1.15)
    measure_adj = max(-0.08, min(0.12, (measure_cpl - 65) * 0.003))
    target_px = font_size_px * (base_ratio + measure_adj)
    snapped_px = max(12, int(round(target_px / 4.0) * 4))
    return {"unitless_ratio": round(snapped_px / font_size_px, 3), "baseline_px": snapped_px}
