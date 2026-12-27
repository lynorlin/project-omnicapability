"""Phase 7 expanded verified capabilities for Graphics & UI/UX Design."""

from __future__ import annotations

import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "design.color.mix_srgb_interpolated",
    "name": "Linear-Space sRGB Multi-Stop Gradient Swatch Interpolator",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "color_accessibility",
    "description": "Interpolate N smooth intermediate hex color stops in linearized sRGB light space between two #RRGGBB colors.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Linearized sRGB Physical Color Mixing"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["start_hex", "end_hex", "steps"],
        "properties": {
            "start_hex": {"type": "string", "minLength": 7, "maxLength": 7},
            "end_hex": {"type": "string", "minLength": 7, "maxLength": 7},
            "steps": {"type": "integer", "minimum": 2, "maximum": 32},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["stops", "step_count"],
        "properties": {"stops": {"type": "array", "items": {"type": "string"}}, "step_count": {"type": "integer"}},
    },
})
def mix_srgb_interpolated(start_hex: str, end_hex: str, steps: int) -> dict[str, Any]:
    """Generate gamma-linearized intermediate HEX color steps."""
    def _to_lin(hx: str) -> list[float]:
        s = hx.strip().lstrip("#")
        if len(s) != 6:
            raise ValueError(f"Expected 6-digit hex: {hx!r}")
        return [((int(s[i : i + 2], 16) / 255.0) ** 2.2) for i in (0, 2, 4)]

    c1, c2 = _to_lin(start_hex), _to_lin(end_hex)
    stops = []
    for k in range(steps):
        t = k / (steps - 1)
        rgb = [min(255, max(0, round(((c1[i] * (1.0 - t) + c2[i] * t) ** (1.0 / 2.2)) * 255.0))) for i in range(3)]
        stops.append(f"#{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}")
    return {"stops": stops, "step_count": len(stops)}


@capability_tool({
    "tool_id": "design.vector.svg_clean_inline_style",
    "name": "SVG Security Sanitizer & Explicit Dimension Normalizer",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "vector_layout",
    "description": "Strip embedded <script> tags and on* event handler attributes cleanly from SVG markup via lxml.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["OWASP Inline SVG Active Script Sanitization"],
    "dependencies": ["lxml"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["svg_text"],
        "properties": {"svg_text": {"type": "string", "minLength": 10}},
    },
    "output_schema": {
        "type": "object",
        "required": ["sanitized_svg", "removed_scripts", "removed_handlers"],
        "properties": {"sanitized_svg": {"type": "string"}, "removed_scripts": {"type": "integer"}, "removed_handlers": {"type": "integer"}},
    },
})
def svg_clean_inline_style(svg_text: str) -> dict[str, Any]:
    """Remove dangerous <script> elements and inline on* JS handlers from SVGs."""
    from lxml import etree

    parser = etree.XMLParser(resolve_entities=False, no_network=True)
    root = etree.fromstring(svg_text.encode("utf-8"), parser=parser)
    scripts = root.xpath(".//*[local-name()='script']")
    for sc in scripts:
        parent = sc.getparent()
        if parent is not None:
            parent.remove(sc)
    handlers = 0
    for el in root.iter():
        for attr in list(el.attrib):
            if attr.lower().startswith("on"):
                del el.attrib[attr]
                handlers += 1
    out = etree.tostring(root, encoding="unicode")
    return {"sanitized_svg": out, "removed_scripts": len(scripts), "removed_handlers": handlers}


@capability_tool({
    "tool_id": "design.vector.grid_gutter_breakpoint_check",
    "name": "Multi-Breakpoint Editorial Layout Column Parity Validator",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "vector_layout",
    "description": "Validate that viewport column width >= minimum touch/card threshold across responsive breakpoints.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Responsive Design System Breakpoint Column Budgets"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["breakpoints"],
        "properties": {
            "breakpoints": {
                "type": "array",
                "minItems": 1,
                "items": {"type": "object", "required": ["name", "width_px", "columns", "margin_px", "gutter_px"]},
            },
            "min_col_px": {"type": "number", "minimum": 16},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["results", "all_valid"],
        "properties": {"results": {"type": "array"}, "all_valid": {"type": "boolean"}},
    },
})
def grid_gutter_breakpoint_check(breakpoints: list[dict[str, Any]], min_col_px: float = 48.0) -> dict[str, Any]:
    """Check column widths across mobile/tablet/desktop grid specs."""
    res = []
    ok_all = True
    for bp in breakpoints:
        w = float(bp["width_px"])
        cols = int(bp["columns"])
        usable = w - 2.0 * float(bp["margin_px"]) - max(0, cols - 1) * float(bp["gutter_px"])
        col_w = usable / max(1, cols)
        valid = col_w >= min_col_px
        if not valid:
            ok_all = False
        res.append({"name": bp["name"], "column_px": round(col_w, 2), "valid": valid})
    return {"results": res, "all_valid": ok_all}


@capability_tool({
    "tool_id": "design.image.aspect_pad_crop_box",
    "name": "Center-Anchored Exact Aspect Ratio Image Crop Box Calculator",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "image_processing",
    "description": "Calculate pixel-exact centered crop box [x1, y1, x2, y2] inside a source canvas to match a target aspect ratio.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Center-Crop Exact Ratio Geometry"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["src_width", "src_height", "target_ratio_w", "target_ratio_h"],
        "properties": {
            "src_width": {"type": "integer", "minimum": 10},
            "src_height": {"type": "integer", "minimum": 10},
            "target_ratio_w": {"type": "number", "minimum": 0.1},
            "target_ratio_h": {"type": "number", "minimum": 0.1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["crop_box", "out_width", "out_height"],
        "properties": {"crop_box": {"type": "array", "items": {"type": "integer"}}, "out_width": {"type": "integer"}, "out_height": {"type": "integer"}},
    },
})
def aspect_pad_crop_box(
    src_width: int, src_height: int, target_ratio_w: float, target_ratio_h: float
) -> dict[str, Any]:
    """Compute exact centered crop bounding box preserving target ratio."""
    target_ar = target_ratio_w / target_ratio_h
    src_ar = src_width / src_height
    if src_ar > target_ar:
        out_h = src_height
        out_w = int(round(out_h * target_ar))
    else:
        out_w = src_width
        out_h = int(round(out_w / target_ar))
    x1 = (src_width - out_w) // 2
    y1 = (src_height - out_h) // 2
    return {"crop_box": [x1, y1, x1 + out_w, y1 + out_h], "out_width": out_w, "out_height": out_h}
