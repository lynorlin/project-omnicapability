"""Phase 9 expanded verified capabilities for Graphics & UI/UX Design."""

from __future__ import annotations

import colorsys
import math
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "design.color_accessibility.wcag_ui_component_3to1",
    "name": "WCAG 2.2 SC 1.4.11 Non-Text UI Control Contrast Auditor",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "color_accessibility",
    "description": "Compute exact WCAG relative-luminance contrast ratio between UI border/icon fill hex and background against 3.0:1.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["WCAG 2.2 SC 1.4.11 Non-Text Contrast (3:1)"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["control_hex", "surface_hex"],
        "properties": {"control_hex": {"type": "string", "minLength": 7}, "surface_hex": {"type": "string", "minLength": 7}},
    },
    "output_schema": {
        "type": "object",
        "required": ["contrast_ratio", "passes_non_text_3_to_1"],
        "properties": {"contrast_ratio": {"type": "number"}, "passes_non_text_3_to_1": {"type": "boolean"}},
    },
})
def wcag_ui_component_3to1(control_hex: str, surface_hex: str) -> dict[str, Any]:
    """Check UI component non-text contrast against 3:1 accessibility threshold."""
    def _lum(hx: str) -> float:
        s = hx.strip().lstrip("#")
        if len(s) != 6:
            raise ValueError(f"Expected 6-digit hex: {hx!r}")
        rgb = [int(s[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
        lin = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb]
        return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]

    l1, l2 = _lum(control_hex), _lum(surface_hex)
    hi, lo = max(l1, l2), min(l1, l2)
    ratio = (hi + 0.05) / (lo + 0.05)
    return {"contrast_ratio": round(ratio, 2), "passes_non_text_3_to_1": ratio >= 3.0}


@capability_tool({
    "tool_id": "design.vector_layout.spacing_8pt_grid_snap",
    "name": "4pt/8pt Design System Spatial Grid Drift & Snapper",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "vector_layout",
    "description": "Snap pixel spacing tokens cleanly onto base grid multiples (e.g. 4px or 8px) and report off-grid anomalies.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["8-Point Material / Editorial Spatial Grid Snapping"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["spacings_px"],
        "properties": {"spacings_px": {"type": "array", "minItems": 1, "items": {"type": "number", "minimum": 0}}, "base_px": {"type": "number", "minimum": 2}},
    },
    "output_schema": {
        "type": "object",
        "required": ["snapped_px", "off_grid_count"],
        "properties": {"snapped_px": {"type": "array"}, "off_grid_count": {"type": "integer"}},
    },
})
def spacing_8pt_grid_snap(spacings_px: list[float], base_px: float = 8.0) -> dict[str, Any]:
    """Align pixel spacing values cleanly onto modular base grid increments."""
    snapped = [round(round(x / base_px) * base_px, 2) for x in spacings_px]
    off = sum(1 for a, b in zip(spacings_px, snapped) if abs(a - b) > 1e-6)
    return {"snapped_px": snapped, "off_grid_count": off}


@capability_tool({
    "tool_id": "design.image_processing.image_aspect_bucket_classify",
    "name": "Canvas Orientation & Nearest Canonical Ratio Classifier",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "image_processing",
    "description": "Classify width x height dimensions into landscape/portrait/square orientation and nearest canonical aspect ratio.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Responsive Media Aspect Bucket Matching"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["width_px", "height_px"],
        "properties": {"width_px": {"type": "integer", "minimum": 1}, "height_px": {"type": "integer", "minimum": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["orientation", "nearest_ratio", "exact_ratio"],
        "properties": {"orientation": {"type": "string"}, "nearest_ratio": {"type": "string"}, "exact_ratio": {"type": "number"}},
    },
})
def image_aspect_bucket_classify(width_px: int, height_px: int) -> dict[str, Any]:
    """Match media canvas dimensions to canonical aspect ratio buckets."""
    ar = width_px / height_px
    orient = "square" if abs(width_px - height_px) <= 1 else ("landscape" if width_px > height_px else "portrait")
    refs = {"16:9": 16 / 9, "3:2": 1.5, "4:3": 4 / 3, "1:1": 1.0, "3:4": 0.75, "9:16": 9 / 16}
    nearest = min(refs.items(), key=lambda kv: abs(kv[1] - ar))[0]
    return {"orientation": orient, "nearest_ratio": nearest, "exact_ratio": round(ar, 4)}


@capability_tool({
    "tool_id": "design.vector_layout.svg_path_count_complexity",
    "name": "SVG DOM Element & Path Primitive Weight Auditor",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "vector_layout",
    "description": "Inspect SVG markup via lxml counting total XML elements, <path> shapes, and flagging inline bloat.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SVG Inline DOM Node Weight Audit"],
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
        "required": ["element_count", "path_count", "lightweight"],
        "properties": {"element_count": {"type": "integer"}, "path_count": {"type": "integer"}, "lightweight": {"type": "boolean"}},
    },
})
def svg_path_count_complexity(svg_text: str) -> dict[str, Any]:
    """Count total SVG XML elements and vector paths cleanly."""
    from lxml import etree

    parser = etree.XMLParser(resolve_entities=False, no_network=True)
    root = etree.fromstring(svg_text.encode("utf-8"), parser=parser)
    els = len(list(root.iter()))
    paths = len(root.xpath(".//*[local-name()='path']"))
    return {"element_count": els, "path_count": paths, "lightweight": els <= 150}


@capability_tool({
    "tool_id": "design.color_accessibility.color_hex_rgb_hsl_batch",
    "name": "Design System Token Map CSS Custom-Property Exporter",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "color_accessibility",
    "description": "Convert named HEX color design tokens cleanly into CSS :root custom properties (--name) with RGB channels.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["W3C Design Tokens to CSS :root Custom Properties"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["tokens"],
        "properties": {"tokens": {"type": "object"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["css_block", "token_count"],
        "properties": {"css_block": {"type": "string"}, "token_count": {"type": "integer"}},
    },
})
def color_hex_rgb_hsl_batch(tokens: dict[str, str]) -> dict[str, Any]:
    """Compile HEX design token dict into clean CSS :root variable declarations."""
    if not tokens:
        raise ValueError("tokens map must not be empty.")
    lines = [":root {"]
    for k, hx in sorted(tokens.items()):
        s = hx.strip().lstrip("#")
        if len(s) != 6:
            raise ValueError(f"Invalid hex token {k}: {hx!r}")
        r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
        lines.append(f"  --{k}: #{s.upper()};")
        lines.append(f"  --{k}-rgb: {r}, {g}, {b};")
    lines.append("}")
    return {"css_block": "\n".join(lines), "token_count": len(tokens)}
