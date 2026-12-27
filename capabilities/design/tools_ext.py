"""Graphics and UI/UX Phase 2 capabilities (OKLCH conversion, grid layout, OpenCV edges, luma histogram, Tailwind)."""

from __future__ import annotations

import math
from typing import Any

import numpy as np
from PIL import Image

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "design.color.hex_oklch_convert",
    "name": "sRGB Hex to Perceptual OKLCH Converter",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "color_accessibility",
    "description": "Convert an sRGB hex color to perceptual OKLab and OKLCH (Lightness, Chroma, Hue degrees) coordinates.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Bjorn Ottosson 2020 OKLab Color Space"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["hex_color"],
        "properties": {"hex_color": {"type": "string"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["oklch", "css_string"],
        "properties": {"oklch": {"type": "object"}, "css_string": {"type": "string"}},
    },
})
def hex_oklch_convert(hex_color: str) -> dict[str, Any]:
    h = hex_color.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        raise ValueError(f"Invalid hex color: {hex_color!r}")

    def lin(c: int) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = lin(int(h[0:2], 16)), lin(int(h[2:4], 16)), lin(int(h[4:6], 16))
    l_ = math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b)
    m_ = math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b)
    s_ = math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b)

    L = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    a = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    b_val = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_

    C = math.hypot(a, b_val)
    H = (math.degrees(math.atan2(b_val, a)) + 360.0) % 360.0 if C > 1e-6 else 0.0
    Lr, Cr, Hr = round(L, 4), round(C, 4), round(H, 2)
    return {"oklch": {"L": Lr, "C": Cr, "H": Hr}, "css_string": f"oklch({Lr} {Cr} {Hr})"}


@capability_tool({
    "tool_id": "design.layout.grid_columns_calc",
    "name": "Responsive Editorial Grid Geometry Calculator",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "vector_layout",
    "description": "Calculate exact column width, content width, and multi-span widths for an N-column responsive layout grid.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Swiss typographic grid systems"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["container_px", "columns", "gutter_px", "margin_px"],
        "properties": {
            "container_px": {"type": "number", "exclusiveMinimum": 0},
            "columns": {"type": "integer", "minimum": 1, "maximum": 24},
            "gutter_px": {"type": "number", "minimum": 0},
            "margin_px": {"type": "number", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["inner_width_px", "column_width_px", "span_widths"],
        "properties": {
            "inner_width_px": {"type": "number"},
            "column_width_px": {"type": "number"},
            "span_widths": {"type": "object"},
        },
    },
})
def grid_columns_calc(container_px: float, columns: int, gutter_px: float, margin_px: float) -> dict[str, Any]:
    inner = container_px - 2.0 * margin_px
    col_w = (inner - (columns - 1) * gutter_px) / columns
    if col_w <= 0:
        raise ValueError("Margins and gutters exceed container width.")
    spans = {str(s): round(s * col_w + (s - 1) * gutter_px, 2) for s in (1, 2, 3, 4, 6, columns) if s <= columns}
    return {"inner_width_px": round(inner, 2), "column_width_px": round(col_w, 3), "span_widths": spans}


@capability_tool({
    "tool_id": "design.image.opencv_edge_stats",
    "name": "OpenCV Image Sharpness & Edge Density Analyzer",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "image_processing",
    "description": "Measure image focus sharpness (Laplacian variance) and Canny edge pixel density using OpenCV.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["OpenCV Laplacian focus & Canny edge detection"],
    "dependencies": ["opencv-python"],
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
        "required": ["width", "height", "laplacian_variance", "edge_density_pct"],
        "properties": {
            "width": {"type": "integer"},
            "height": {"type": "integer"},
            "laplacian_variance": {"type": "number"},
            "edge_density_pct": {"type": "number"},
        },
    },
})
def opencv_edge_stats(image_path: str) -> dict[str, Any]:
    import cv2

    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(f"Could not read image: {image_path}")
    h, w = img.shape[:2]
    lap_var = float(cv2.Laplacian(img, cv2.CV_64F).var())
    edges = cv2.Canny(img, 100, 200)
    edge_pct = (float(np.count_nonzero(edges)) / float(w * h)) * 100.0
    return {
        "width": int(w),
        "height": int(h),
        "laplacian_variance": round(lap_var, 3),
        "edge_density_pct": round(edge_pct, 3),
    }


@capability_tool({
    "tool_id": "design.image.histogram_luma",
    "name": "Image Luminance Histogram & Exposure Analyzer",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "image_processing",
    "description": "Compute mean luminance, shadow clipping (<10), and highlight clipping (>245) percentages via Pillow and NumPy.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Digital imaging tonal luminance histogram"],
    "dependencies": ["pillow", "numpy"],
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
        "required": ["mean_luma", "shadow_clip_pct", "highlight_clip_pct"],
        "properties": {
            "mean_luma": {"type": "number"},
            "shadow_clip_pct": {"type": "number"},
            "highlight_clip_pct": {"type": "number"},
        },
    },
})
def histogram_luma(image_path: str) -> dict[str, Any]:
    with Image.open(image_path) as img:
        gray = np.asarray(img.convert("L"), dtype=np.uint8)
    total = float(gray.size)
    return {
        "mean_luma": round(float(np.mean(gray)), 2),
        "shadow_clip_pct": round((float(np.sum(gray < 10)) / total) * 100.0, 3),
        "highlight_clip_pct": round((float(np.sum(gray > 245)) / total) * 100.0, 3),
    }


@capability_tool({
    "tool_id": "design.tokens.w3c_to_tailwind",
    "name": "W3C Design Tokens to Tailwind v4 @theme Compiler",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "vector_layout",
    "description": "Compile W3C Design Token JSON ($value/$type) into a Tailwind CSS v4 @theme block.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["W3C Design Tokens & Tailwind CSS v4 @theme"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["tokens"],
        "properties": {"tokens": {"type": "object", "minProperties": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["theme_css", "token_count"],
        "properties": {"theme_css": {"type": "string"}, "token_count": {"type": "integer"}},
    },
})
def w3c_to_tailwind(tokens: dict[str, Any]) -> dict[str, Any]:
    lines: list[str] = []

    def walk(node: dict[str, Any], path: list[str]) -> None:
        for k, v in node.items():
            if isinstance(v, dict) and ("$value" in v or "value" in v):
                val = v.get("$value", v.get("value"))
                lines.append(f"  --{'-'.join(path + [k])}: {val};")
            elif isinstance(v, dict):
                walk(v, path + [k])

    walk(tokens, [])
    return {"theme_css": "@theme {\n" + "\n".join(lines) + "\n}", "token_count": len(lines)}
