"""Phase 8 expanded verified capabilities for Graphics & UI/UX Design."""

from __future__ import annotations

import colorsys
import math
import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "design.color_accessibility.hsv_hsl_color_convert",
    "name": "sRGB HEX to HSL & HSV Exact Design Token Converter",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "color_accessibility",
    "description": "Convert #RRGGBB colors into CSS HSL (deg, %, %) and HSV/HSB (deg, %, %) values cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["CSS Color Level 4 sRGB-to-HSL/HSV Conversion"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["hex_color"],
        "properties": {"hex_color": {"type": "string", "minLength": 7, "maxLength": 7}},
    },
    "output_schema": {
        "type": "object",
        "required": ["hsl", "hsv", "css_hsl"],
        "properties": {"hsl": {"type": "array"}, "hsv": {"type": "array"}, "css_hsl": {"type": "string"}},
    },
})
def hsv_hsl_color_convert(hex_color: str) -> dict[str, Any]:
    """Translate hex color token cleanly to HSL and HSV representations."""
    s = hex_color.strip().lstrip("#")
    if len(s) != 6:
        raise ValueError(f"Expected 6-digit hex: {hex_color!r}")
    r, g, b = [int(s[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
    h_l, l, s_l = colorsys.rgb_to_hls(r, g, b)
    h_v, s_v, v = colorsys.rgb_to_hsv(r, g, b)
    hsl = [round(h_l * 360.0, 1), round(s_l * 100.0, 1), round(l * 100.0, 1)]
    hsv = [round(h_v * 360.0, 1), round(s_v * 100.0, 1), round(v * 100.0, 1)]
    return {"hsl": hsl, "hsv": hsv, "css_hsl": f"hsl({hsl[0]}deg {hsl[1]}% {hsl[2]}%)"}


@capability_tool({
    "tool_id": "design.vector_layout.svg_path_bbox_estimate",
    "name": "SVG Path M/L Coordinate Tight Bounding-Box Estimator",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "vector_layout",
    "description": "Parse absolute SVG path M/L coordinate pairs to compute [min_x, min_y, max_x, max_y] viewBox bounds.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["W3C SVG 2 Path Data Bounding Geometry"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["path_d"],
        "properties": {"path_d": {"type": "string", "minLength": 4}},
    },
    "output_schema": {
        "type": "object",
        "required": ["bbox", "suggested_viewbox"],
        "properties": {"bbox": {"type": "array"}, "suggested_viewbox": {"type": "string"}},
    },
})
def svg_path_bbox_estimate(path_d: str) -> dict[str, Any]:
    """Compute bounding box from SVG path coordinate sequence."""
    nums = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", path_d)]
    if len(nums) < 4 or len(nums) % 2 != 0:
        raise ValueError("Path data must contain even >= 4 x,y numeric coordinates.")
    xs = nums[0::2]
    ys = nums[1::2]
    mn_x, mx_x = min(xs), max(xs)
    mn_y, mx_y = min(ys), max(ys)
    return {
        "bbox": [mn_x, mn_y, mx_x, mx_y],
        "suggested_viewbox": f"{mn_x} {mn_y} {max(1.0, mx_x - mn_x)} {max(1.0, mx_y - mn_y)}",
    }


@capability_tool({
    "tool_id": "design.image_processing.image_histogram_entropy_pil",
    "name": "Pillow Luminance Shannon Entropy & Dynamic Contrast Meter",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "image_processing",
    "description": "Compute 8-bit grayscale Shannon entropy (0-8 bits/pixel) via Pillow to assess tonal richness vs flat compression.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Pillow Histogram Information Content Metric"],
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
        "required": ["luminance_entropy_bits", "unique_levels"],
        "properties": {"luminance_entropy_bits": {"type": "number"}, "unique_levels": {"type": "integer"}},
    },
})
def image_histogram_entropy_pil(image_path: str) -> dict[str, Any]:
    """Calculate grayscale histogram entropy cleanly via Pillow."""
    from PIL import Image

    with Image.open(image_path) as im:
        hist = im.convert("L").histogram()
    tot = sum(hist)
    ent = -sum((c / tot) * math.log2(c / tot) for c in hist if c > 0)
    return {"luminance_entropy_bits": round(ent, 4), "unique_levels": sum(1 for c in hist if c > 0)}


@capability_tool({
    "tool_id": "design.color_accessibility.wcag_focus_indicator_area",
    "name": "WCAG 2.2 Focus Appearance 2px Perimeter Area Verifier",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "color_accessibility",
    "description": "Verify UI focus outline stroke thickness and area satisfy WCAG 2.2 SC 2.4.13 minimum >= 2px perimeter pixel area.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["WCAG 2.2 SC 2.4.13 Focus Appearance Perimeter Area Rule"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["width_px", "height_px", "outline_thickness_px"],
        "properties": {
            "width_px": {"type": "number", "minimum": 16},
            "height_px": {"type": "number", "minimum": 16},
            "outline_thickness_px": {"type": "number", "minimum": 0.5},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["focus_area_px2", "required_min_area_px2", "compliant"],
        "properties": {"focus_area_px2": {"type": "number"}, "required_min_area_px2": {"type": "number"}, "compliant": {"type": "boolean"}},
    },
})
def wcag_focus_indicator_area(
    width_px: float, height_px: float, outline_thickness_px: float
) -> dict[str, Any]:
    """Check focus indicator stroke pixel area against WCAG 2.2 2px perimeter rule."""
    perim = 2.0 * (width_px + height_px)
    min_area = 2.0 * perim
    actual = ((width_px + 2 * outline_thickness_px) * (height_px + 2 * outline_thickness_px)) - (width_px * height_px)
    return {
        "focus_area_px2": round(actual, 2),
        "required_min_area_px2": round(min_area, 2),
        "compliant": actual >= min_area and outline_thickness_px >= 2.0,
    }
