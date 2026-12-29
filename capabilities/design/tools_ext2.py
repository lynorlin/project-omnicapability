"""Phase 3 extended verified capabilities for the Graphics & UI/UX Design department."""

from __future__ import annotations

import math
import re
from pathlib import Path
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "design.charts.matplotlib_render",
    "name": "Editorial Matplotlib PNG/SVG Chart Renderer",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "layout_typography",
    "description": "Render clean editorial bar or line charts to PNG or SVG via Matplotlib using warm minimal styling.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Matplotlib Agg Vector/Raster Renderer"],
    "dependencies": ["matplotlib"],
    "permissions": ["filesystem:write"],
    "cost_classification": "local_free",
    "security_classification": "workspace_write",
    "input_schema": {
        "type": "object",
        "required": ["output_path", "title", "labels", "values"],
        "properties": {
            "output_path": {"type": "string", "minLength": 1},
            "title": {"type": "string", "minLength": 1},
            "labels": {"type": "array", "minItems": 1, "items": {"type": "string"}},
            "values": {"type": "array", "minItems": 1, "items": {"type": "number"}},
            "chart_type": {"type": "string", "enum": ["bar", "barh", "line"]},
            "accent_hex": {"type": "string"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["output_path", "point_count", "bytes_written"],
        "properties": {"output_path": {"type": "string"}, "point_count": {"type": "integer"}, "bytes_written": {"type": "integer"}},
    },
})
def matplotlib_render(
    output_path: str,
    title: str,
    labels: list[str],
    values: list[float],
    chart_type: str = "bar",
    accent_hex: str = "#1F4E5F",
) -> dict[str, Any]:
    """Render clean non-slop editorial charts to disk."""
    if len(labels) != len(values):
        raise ValueError("labels and values must have equal length.")
    import sys

    if "matplotlib.pyplot" not in sys.modules:
        import matplotlib

        matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(9, 4.8), dpi=140)
    fig.patch.set_facecolor("#FBFBFA")
    ax.set_facecolor("#FFFFFF")
    if chart_type == "barh":
        ax.barh(labels, values, color=accent_hex, height=0.62)
        ax.invert_yaxis()
        ax.grid(axis="x", color="#E6E4DF", linewidth=0.7)
    elif chart_type == "line":
        ax.plot(labels, values, color=accent_hex, marker="o", linewidth=2.2)
        ax.grid(axis="y", color="#E6E4DF", linewidth=0.7)
    else:
        ax.bar(labels, values, color=accent_hex, width=0.58)
        ax.grid(axis="y", color="#E6E4DF", linewidth=0.7)
        plt.setp(ax.get_xticklabels(), rotation=25, ha="right")

    ax.set_axisbelow(True)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    for spine in ("left", "bottom"):
        ax.spines[spine].set_color("#D5D2CA")
    ax.set_title(title, fontsize=12, fontweight="bold", color="#1C1B18", pad=12, loc="left")
    fig.tight_layout()
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=140)
    plt.close(fig)
    return {"output_path": str(out), "point_count": len(values), "bytes_written": out.stat().st_size}


@capability_tool({
    "tool_id": "design.assets.social_card_png",
    "name": "Editorial OpenGraph Social & Hero Card Renderer",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "image_processing",
    "description": "Generate a crisp 1200x630 editorial summary PNG card with headline, eyebrow badge, and KPI metric tiles.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["OpenGraph 1200x630 Typography Card Composition"],
    "dependencies": ["pillow"],
    "permissions": ["filesystem:write"],
    "cost_classification": "local_free",
    "security_classification": "workspace_write",
    "input_schema": {
        "type": "object",
        "required": ["output_path", "title", "subtitle"],
        "properties": {
            "output_path": {"type": "string", "minLength": 1},
            "eyebrow": {"type": "string"},
            "title": {"type": "string", "minLength": 1},
            "subtitle": {"type": "string", "minLength": 1},
            "metrics": {"type": "array", "items": {"type": "object"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["output_path", "width", "height", "bytes_written"],
        "properties": {"output_path": {"type": "string"}, "width": {"type": "integer"}, "height": {"type": "integer"}, "bytes_written": {"type": "integer"}},
    },
})
def social_card_png(
    output_path: str,
    title: str,
    subtitle: str,
    eyebrow: str = "OPEN SOURCE INFRASTRUCTURE",
    metrics: list[dict[str, str]] | None = None,
) -> dict[str, Any]:
    """Generate a minimalist editorial 1200x630 OpenGraph card PNG."""
    from PIL import Image, ImageDraw, ImageFont

    w, h = 1200, 630
    img = Image.new("RGB", (w, h), (251, 251, 250))
    draw = ImageDraw.Draw(img)
    draw.rectangle([48, 48, w - 48, h - 48], fill=(255, 255, 255), outline=(228, 226, 220), width=2)
    draw.rectangle([48, 48, w - 48, 56], fill=(31, 78, 95))

    def _font(size: int, bold: bool = False):
        candidates = (
            ["C:/Windows/Fonts/georgiab.ttf", "C:/Windows/Fonts/arialbd.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"]
            if bold
            else ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
        )
        for p in candidates:
            if Path(p).exists():
                return ImageFont.truetype(p, size)
        return ImageFont.load_default()

    f_eye = _font(18, bold=True)
    f_title = _font(48, bold=True)
    f_sub = _font(24)
    f_val = _font(36, bold=True)
    f_lbl = _font(16)

    draw.text((96, 98), eyebrow.upper(), fill=(31, 78, 95), font=f_eye)
    draw.text((96, 146), title[:44], fill=(24, 24, 22), font=f_title)
    draw.text((96, 220), subtitle[:82], fill=(92, 90, 84), font=f_sub)

    tiles = (metrics or [])[:4]
    if tiles:
        card_w = (w - 192 - (len(tiles) - 1) * 20) // len(tiles)
        for i, m in enumerate(tiles):
            x0 = 96 + i * (card_w + 20)
            y0 = 360
            draw.rounded_rectangle([x0, y0, x0 + card_w, y0 + 160], radius=10, fill=(248, 247, 244), outline=(228, 226, 220))
            draw.text((x0 + 24, y0 + 34), str(m.get("value", "")), fill=(24, 24, 22), font=f_val)
            draw.text((x0 + 24, y0 + 96), str(m.get("label", "")), fill=(98, 95, 88), font=f_lbl)

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, format="PNG")
    return {"output_path": str(out), "width": w, "height": h, "bytes_written": out.stat().st_size}


@capability_tool({
    "tool_id": "design.typography.font_metrics_inspect",
    "name": "TTF/OTF Font Table & Glyph Metrics Inspector",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "layout_typography",
    "description": "Inspect OpenType/TrueType font metrics (unitsPerEm, ascender, descender, glyph count, family) using fontTools.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["OpenType Specification / fontTools"],
    "dependencies": ["fonttools"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["font_path"],
        "properties": {"font_path": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["units_per_em", "glyph_count", "ascender", "descender"],
        "properties": {"units_per_em": {"type": "integer"}, "glyph_count": {"type": "integer"}, "ascender": {"type": "integer"}, "descender": {"type": "integer"}},
    },
})
def font_metrics_inspect(font_path: str) -> dict[str, Any]:
    """Read real OpenType font metrics cleanly via fontTools."""
    from fontTools.ttLib import TTFont

    with TTFont(font_path) as tt:
        head = tt["head"]
        hhea = tt["hhea"]
        maxp = tt["maxp"]
        return {
            "units_per_em": int(head.unitsPerEm),
            "glyph_count": int(maxp.numGlyphs),
            "ascender": int(hhea.ascender),
            "descender": int(hhea.descender),
            "line_gap": int(hhea.lineGap),
            "tables": sorted(tt.keys()),
        }


@capability_tool({
    "tool_id": "design.a11y.cvd_contrast_audit",
    "name": "Color-Vision Deficiency Pairwise Contrast Verifier",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "color_palette",
    "description": "Transform foreground/background colors under protanopia/deuteranopia matrices and verify AA readability.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Machado et al. (2009) CVD Simulation + WCAG Contrast"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["fg_hex", "bg_hex"],
        "properties": {"fg_hex": {"type": "string", "minLength": 6}, "bg_hex": {"type": "string", "minLength": 6}},
    },
    "output_schema": {
        "type": "object",
        "required": ["deuteranopia_ratio", "protanopia_ratio", "cvd_safe_aa"],
        "properties": {"deuteranopia_ratio": {"type": "number"}, "protanopia_ratio": {"type": "number"}, "cvd_safe_aa": {"type": "boolean"}},
    },
})
def cvd_contrast_audit(fg_hex: str, bg_hex: str) -> dict[str, Any]:
    """Verify foreground/background legibility under CVD matrices."""
    def _rgb(h: str) -> tuple[float, float, float]:
        s = h.strip().lstrip("#")
        return int(s[0:2], 16) / 255.0, int(s[2:4], 16) / 255.0, int(s[4:6], 16) / 255.0

    def _sim(c: tuple[float, float, float], m: tuple[tuple[float, float, float], ...]) -> tuple[float, float, float]:
        return tuple(max(0.0, min(1.0, m[i][0] * c[0] + m[i][1] * c[1] + m[i][2] * c[2])) for i in range(3))  # type: ignore[return-value]

    def _lum(c: tuple[float, float, float]) -> float:
        lin = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
        return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]

    def _cr(c1: tuple[float, float, float], c2: tuple[float, float, float]) -> float:
        l1, l2 = _lum(c1), _lum(c2)
        return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)

    deut_m = ((0.625, 0.375, 0.0), (0.7, 0.3, 0.0), (0.0, 0.3, 0.7))
    prot_m = ((0.567, 0.433, 0.0), (0.558, 0.442, 0.0), (0.0, 0.242, 0.758))
    fg, bg = _rgb(fg_hex), _rgb(bg_hex)
    d_cr = round(_cr(_sim(fg, deut_m), _sim(bg, deut_m)), 2)
    p_cr = round(_cr(_sim(fg, prot_m), _sim(bg, prot_m)), 2)
    return {"deuteranopia_ratio": d_cr, "protanopia_ratio": p_cr, "cvd_safe_aa": min(d_cr, p_cr) >= 4.5}


@capability_tool({
    "tool_id": "design.layout.aspect_ratio_snap",
    "name": "UI Frame Dimension & Aspect Ratio Snapper",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "layout_typography",
    "description": "Snap candidate width/height dimensions onto standard editorial aspect ratios with grid alignment.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Editorial Grid & Aspect Ratio Systems"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["width", "aspect_ratio"],
        "properties": {
            "width": {"type": "integer", "minimum": 16},
            "aspect_ratio": {"type": "string", "enum": ["16:9", "4:3", "3:2", "1:1", "9:16"]},
            "grid_step": {"type": "integer", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["snapped_width", "snapped_height", "aspect_ratio"],
        "properties": {"snapped_width": {"type": "integer"}, "snapped_height": {"type": "integer"}, "aspect_ratio": {"type": "string"}},
    },
})
def aspect_ratio_snap(width: int, aspect_ratio: str, grid_step: int = 8) -> dict[str, Any]:
    """Compute clean pixel-grid aligned container dimensions."""
    rw, rh = [int(x) for x in aspect_ratio.split(":")]
    sw = max(grid_step, round(width / grid_step) * grid_step)
    raw_h = sw * (rh / rw)
    sh = max(grid_step, round(raw_h / grid_step) * grid_step)
    return {"snapped_width": sw, "snapped_height": sh, "aspect_ratio": aspect_ratio}


@capability_tool({
    "tool_id": "design.tokens.spacing_scale_audit",
    "name": "8pt/4pt Design Spacing Grid Adherence Auditor",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "design_systems",
    "description": "Audit pixel spacing measurements extracted from CSS against a base spacing unit (4px or 8px).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Material / Apple 4pt & 8pt Spatial Grid"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["spacing_values_px"],
        "properties": {
            "spacing_values_px": {"type": "array", "minItems": 1, "items": {"type": "number", "minimum": 0}},
            "base_unit_px": {"type": "integer", "minimum": 2},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["adherence_pct", "off_grid_values", "compliant"],
        "properties": {"adherence_pct": {"type": "number"}, "off_grid_values": {"type": "array", "items": {"type": "number"}}, "compliant": {"type": "boolean"}},
    },
})
def spacing_scale_audit(spacing_values_px: list[float], base_unit_px: int = 4) -> dict[str, Any]:
    """Identify off-grid arbitrary spacing pixels."""
    off = [v for v in spacing_values_px if v % base_unit_px != 0]
    pct = ((len(spacing_values_px) - len(off)) / len(spacing_values_px)) * 100.0
    return {"adherence_pct": round(pct, 2), "off_grid_values": off, "compliant": len(off) == 0}


@capability_tool({
    "tool_id": "design.vector.svg_viewbox_normalize",
    "name": "SVG ViewBox & Coordinate Geometry Inspector",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "vector_svg",
    "description": "Parse SVG root viewBox, width/height, path primitive count, and intrinsic aspect ratio cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["W3C SVG 2 ViewBox Coordinate System"],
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
        "required": ["viewbox", "aspect_ratio", "primitive_count"],
        "properties": {"viewbox": {"type": "array", "items": {"type": "number"}}, "aspect_ratio": {"type": "number"}, "primitive_count": {"type": "integer"}},
    },
})
def svg_viewbox_normalize(svg_text: str) -> dict[str, Any]:
    """Inspect SVG coordinate box and primitive shape counts."""
    from lxml import etree

    root = etree.fromstring(svg_text.encode("utf-8"))
    vb_raw = root.attrib.get("viewBox")
    if not vb_raw:
        raise ValueError("SVG element missing viewBox attribute.")
    vb = [float(x) for x in re.split(r"[\s,]+", vb_raw.strip()) if x]
    if len(vb) != 4 or vb[3] <= 0:
        raise ValueError("Invalid SVG viewBox geometry.")
    prims = len(root.xpath(".//*[local-name()='path' or local-name()='rect' or local-name()='circle' or local-name()='polygon']"))
    return {"viewbox": vb, "aspect_ratio": round(vb[2] / vb[3], 4), "primitive_count": prims}


@capability_tool({
    "tool_id": "design.image.visual_regression_diff",
    "name": "Visual Regression PSNR & Pixel-Diff Comparator",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "image_processing",
    "description": "Compare two UI screenshot images pixel-by-pixel via Pillow + NumPy to measure changed percentage and PSNR dB.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["UI Screenshot Visual Regression Testing"],
    "dependencies": ["pillow", "numpy"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["baseline_path", "candidate_path"],
        "properties": {"baseline_path": {"type": "string", "minLength": 1}, "candidate_path": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["mse", "psnr_db", "changed_pixel_pct", "identical"],
        "properties": {"mse": {"type": "number"}, "psnr_db": {"type": "number"}, "changed_pixel_pct": {"type": "number"}, "identical": {"type": "boolean"}},
    },
})
def visual_regression_diff(baseline_path: str, candidate_path: str) -> dict[str, Any]:
    """Compare two UI images for visual regression shifts."""
    import numpy as np
    from PIL import Image

    with Image.open(baseline_path) as b_im, Image.open(candidate_path) as c_im:
        a = np.asarray(b_im.convert("RGB"), dtype=np.float64)
        b = np.asarray(c_im.convert("RGB").resize(b_im.size, Image.Resampling.BILINEAR), dtype=np.float64)
    diff = np.abs(a - b)
    mse = float(np.mean(diff ** 2))
    psnr = 99.0 if mse < 1e-12 else 20.0 * math.log10(255.0 / math.sqrt(mse))
    changed_pct = float(np.mean(np.max(diff, axis=2) > 4.0) * 100.0)
    return {"mse": round(mse, 4), "psnr_db": round(psnr, 2), "changed_pixel_pct": round(changed_pct, 3), "identical": mse == 0.0}


@capability_tool({
    "tool_id": "design.components.elevation_tokens",
    "name": "Surface Elevation & Layered Shadow Token Generator",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "design_systems",
    "description": "Generate physical Y-offset, blur, spread, and 1px hairline border CSS elevation tokens across surface levels.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Layered Elevation Shadow Systems"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["levels"],
        "properties": {"levels": {"type": "integer", "minimum": 1, "maximum": 8}},
    },
    "output_schema": {
        "type": "object",
        "required": ["tokens"],
        "properties": {"tokens": {"type": "object"}},
    },
})
def elevation_tokens(levels: int) -> dict[str, Any]:
    """Produce calibrated CSS box-shadow tokens for UI surface depth levels."""
    tokens = {}
    for lvl in range(1, levels + 1):
        y = lvl * 2
        blur = lvl * 6
        alpha = round(min(0.14, 0.03 + lvl * 0.015), 3)
        tokens[f"elevation_{lvl}"] = f"0 {y}px {blur}px rgba(17, 17, 17, {alpha}), 0 0 0 1px rgba(17, 17, 17, 0.06)"
    return {"tokens": tokens}
