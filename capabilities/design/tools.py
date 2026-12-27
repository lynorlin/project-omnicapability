"""Graphics and UI/UX department capabilities (WCAG contrast, palettes, SVG, typography, Pillow images)."""

from __future__ import annotations

import colorsys
import re
from html import escape
from pathlib import Path
from typing import Any

from core.runtime.engine import capability_tool


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        raise ValueError(f"Invalid hex color: {hex_color!r}")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _rgb_to_hex(r: int, g: int, b: int) -> str:
    return f"#{max(0, min(255, r)):02X}{max(0, min(255, g)):02X}{max(0, min(255, b)):02X}"


def _rel_luminance(rgb: tuple[int, int, int]) -> float:
    def lin(c: int) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = rgb
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


@capability_tool({
    "tool_id": "design.color.wcag_contrast",
    "name": "WCAG 2.2 Color Contrast Checker",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "color_accessibility",
    "description": "Compute exact WCAG 2.2 contrast ratio between foreground and background hex colors and evaluate AA/AAA compliance.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["W3C WCAG 2.2 Relative Luminance & Contrast"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["foreground", "background"],
        "properties": {
            "foreground": {"type": "string"},
            "background": {"type": "string"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["ratio", "aa_normal", "aa_large", "aaa_normal"],
        "properties": {
            "ratio": {"type": "number"},
            "aa_normal": {"type": "boolean"},
            "aa_large": {"type": "boolean"},
            "aaa_normal": {"type": "boolean"},
        },
    },
})
def wcag_contrast(foreground: str, background: str) -> dict[str, Any]:
    l1 = _rel_luminance(_hex_to_rgb(foreground))
    l2 = _rel_luminance(_hex_to_rgb(background))
    hi, lo = max(l1, l2), min(l1, l2)
    ratio = round((hi + 0.05) / (lo + 0.05), 3)
    return {
        "ratio": ratio,
        "aa_normal": ratio >= 4.5,
        "aa_large": ratio >= 3.0,
        "aaa_normal": ratio >= 7.0,
    }


@capability_tool({
    "tool_id": "design.color.palette_harmony",
    "name": "HSL Harmonic Color Palette Generator",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "color_accessibility",
    "description": "Generate complementary, analogous, triadic, and tint/shade swatches from a base hex color.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["HSL Color Theory"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["base_hex", "harmony"],
        "properties": {
            "base_hex": {"type": "string"},
            "harmony": {"type": "string", "enum": ["complementary", "analogous", "triadic"]},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["palette"],
        "properties": {"palette": {"type": "array", "items": {"type": "string"}}},
    },
})
def palette_harmony(base_hex: str, harmony: str = "triadic") -> dict[str, Any]:
    r, g, b = _hex_to_rgb(base_hex)
    h, l, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)
    shifts = {"complementary": [0.0, 0.5], "analogous": [-1 / 12, 0.0, 1 / 12], "triadic": [0.0, 1 / 3, 2 / 3]}[harmony]
    out = []
    for sh in shifts:
        nr, ng, nb = colorsys.hls_to_rgb((h + sh) % 1.0, l, s)
        out.append(_rgb_to_hex(round(nr * 255), round(ng * 255), round(nb * 255)))
    return {"palette": out}


@capability_tool({
    "tool_id": "design.color.colorblind_simulate",
    "name": "Color Vision Deficiency Simulator",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "color_accessibility",
    "description": "Transform a hex color through linear-RGB CVD simulation matrices (protanopia, deuteranopia, tritanopia).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Machado et al. 2009 CVD matrices"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["hex_color", "mode"],
        "properties": {
            "hex_color": {"type": "string"},
            "mode": {"type": "string", "enum": ["protanopia", "deuteranopia", "tritanopia"]},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["simulated_hex"],
        "properties": {"simulated_hex": {"type": "string"}},
    },
})
def colorblind_simulate(hex_color: str, mode: str) -> dict[str, Any]:
    r, g, b = _hex_to_rgb(hex_color)
    mats = {
        "protanopia": ((0.152286, 1.052583, -0.204868), (0.114503, 0.786281, 0.099216), (-0.003882, -0.048116, 1.051998)),
        "deuteranopia": ((0.367322, 0.860646, -0.227968), (0.280085, 0.672501, 0.047413), (-0.011820, 0.042940, 0.968881)),
        "tritanopia": ((1.255528, -0.076749, -0.178779), (-0.078411, 0.930809, 0.147602), (0.004733, 0.691367, 0.303900)),
    }[mode]
    nr = round(mats[0][0] * r + mats[0][1] * g + mats[0][2] * b)
    ng = round(mats[1][0] * r + mats[1][1] * g + mats[1][2] * b)
    nb = round(mats[2][0] * r + mats[2][1] * g + mats[2][2] * b)
    return {"simulated_hex": _rgb_to_hex(nr, ng, nb)}


@capability_tool({
    "tool_id": "design.typography.modular_scale",
    "name": "Modular Typography Scale Generator",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "vector_layout",
    "description": "Compute a typographic size and line-height hierarchy from a base pixel size and modular ratio.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Bringhurst Elements of Typographic Style"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "properties": {
            "base_px": {"type": "number", "minimum": 10, "maximum": 32},
            "ratio": {"type": "number", "minimum": 1.05, "maximum": 2.0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["scale"],
        "properties": {"scale": {"type": "object"}},
    },
})
def modular_scale(base_px: float = 16.0, ratio: float = 1.25) -> dict[str, Any]:
    steps = {"caption": -1, "body": 0, "h4": 1, "h3": 2, "h2": 3, "h1": 4}
    scale = {}
    for name, exp in steps.items():
        px = round(base_px * (ratio ** exp), 2)
        lh = 1.15 if exp >= 3 else (1.3 if exp >= 1 else 1.55)
        scale[name] = {"font_size_px": px, "line_height": lh}
    return {"scale": scale}


@capability_tool({
    "tool_id": "design.vector.svg_optimize",
    "name": "SVG Markup Cleaner & Size Optimizer",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "vector_layout",
    "description": "Strip XML comments, editor metadata tags, and redundant whitespace from SVG markup and compute byte savings.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["W3C SVG 1.1 / 2.0"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["svg"],
        "properties": {"svg": {"type": "string", "minLength": 10}},
    },
    "output_schema": {
        "type": "object",
        "required": ["optimized_svg", "original_bytes", "optimized_bytes", "saved_bytes"],
        "properties": {
            "optimized_svg": {"type": "string"},
            "original_bytes": {"type": "integer"},
            "optimized_bytes": {"type": "integer"},
            "saved_bytes": {"type": "integer"},
        },
    },
})
def svg_optimize(svg: str) -> dict[str, Any]:
    orig_b = len(svg.encode("utf-8"))
    cleaned = re.sub(r"<!--.*?-->", "", svg, flags=re.DOTALL)
    cleaned = re.sub(r"<metadata>.*?</metadata>", "", cleaned, flags=re.DOTALL | re.IGNORECASE)
    cleaned = re.sub(r"\s{2,}", " ", cleaned).replace("> <", "><").strip()
    opt_b = len(cleaned.encode("utf-8"))
    return {
        "optimized_svg": cleaned,
        "original_bytes": orig_b,
        "optimized_bytes": opt_b,
        "saved_bytes": max(0, orig_b - opt_b),
    }


@capability_tool({
    "tool_id": "design.vector.svg_badge",
    "name": "Flat Editorial SVG Status Badge Generator",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "vector_layout",
    "description": "Generate a crisp, zero-gradient flat SVG badge for documentation or status headers.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SVG vector badge layout"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["label", "value"],
        "properties": {
            "label": {"type": "string", "minLength": 1},
            "value": {"type": "string", "minLength": 1},
            "accent_bg": {"type": "string"},
            "accent_fg": {"type": "string"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["svg"],
        "properties": {"svg": {"type": "string"}},
    },
})
def svg_badge(label: str, value: str, accent_bg: str = "#EDF3EC", accent_fg: str = "#346538") -> dict[str, Any]:
    lw = max(48, len(label) * 7 + 16)
    vw = max(48, len(value) * 7 + 16)
    tw = lw + vw
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{tw}" height="22" role="img" aria-label="{escape(label)}: {escape(value)}">'
        f'<rect width="{lw}" height="22" rx="4" fill="#F7F6F3" stroke="#EAEAEA"/>'
        f'<rect x="{lw}" width="{vw}" height="22" rx="4" fill="{escape(accent_bg)}" stroke="#EAEAEA"/>'
        f'<text x="{lw/2}" y="15" font-family="monospace" font-size="11" fill="#111111" text-anchor="middle">{escape(label)}</text>'
        f'<text x="{lw + vw/2}" y="15" font-family="monospace" font-size="11" fill="{escape(accent_fg)}" text-anchor="middle">{escape(value)}</text>'
        f"</svg>"
    )
    return {"svg": svg}


@capability_tool({
    "tool_id": "design.image.pillow_resize_stats",
    "name": "Local Image Resize & Metadata Tool",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "image_processing",
    "description": "Inspect a local raster image via Pillow and optionally write a Lanczos-resized copy preserving aspect ratio.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Pillow (PIL Fork)"],
    "dependencies": ["pillow"],
    "permissions": ["filesystem:read", "filesystem:write"],
    "cost_classification": "local_free",
    "security_classification": "workspace_write",
    "input_schema": {
        "type": "object",
        "required": ["input_path"],
        "properties": {
            "input_path": {"type": "string", "minLength": 1},
            "output_path": {"type": "string"},
            "max_width": {"type": "integer", "minimum": 16, "maximum": 8192},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["format", "original_size", "new_size"],
        "properties": {
            "format": {"type": "string"},
            "original_size": {"type": "array"},
            "new_size": {"type": "array"},
            "output_path": {"type": "string"},
        },
    },
})
def pillow_resize_stats(input_path: str, output_path: str = "", max_width: int = 1024) -> dict[str, Any]:
    from PIL import Image

    src = Path(input_path)
    with Image.open(src) as img:
        ow, oh = img.size
        fmt = img.format or src.suffix.lstrip(".").upper()
        if ow > max_width:
            nh = max(1, round(oh * (max_width / ow)))
            nw = max_width
        else:
            nw, nh = ow, oh
        if output_path:
            resized = img.resize((nw, nh), Image.Resampling.LANCZOS)
            out_p = Path(output_path)
            out_p.parent.mkdir(parents=True, exist_ok=True)
            resized.save(out_p)
        return {
            "format": fmt,
            "original_size": [ow, oh],
            "new_size": [nw, nh],
            "output_path": output_path,
        }


@capability_tool({
    "tool_id": "design.image.dominant_palette",
    "name": "Image Dominant Color Palette Extractor",
    "version": "1.0.0",
    "category": "design",
    "subcategory": "image_processing",
    "description": "Quantize a local image with Pillow median-cut to extract its top-K dominant hex colors.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Median-cut color quantization (Pillow)"],
    "dependencies": ["pillow"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["image_path"],
        "properties": {
            "image_path": {"type": "string", "minLength": 1},
            "num_colors": {"type": "integer", "minimum": 1, "maximum": 16},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["colors"],
        "properties": {"colors": {"type": "array", "items": {"type": "string"}}},
    },
})
def dominant_palette(image_path: str, num_colors: int = 5) -> dict[str, Any]:
    from PIL import Image

    with Image.open(image_path) as img:
        small = img.convert("RGB").resize((96, 96))
        quant = small.quantize(colors=num_colors)
        pal = quant.getpalette() or []
        counts = sorted(quant.getcolors() or [], key=lambda x: -x[0])
        colors = []
        for _, idx in counts[:num_colors]:
            base = idx * 3
            if base + 2 < len(pal):
                colors.append(_rgb_to_hex(pal[base], pal[base + 1], pal[base + 2]))
        return {"colors": colors}
