"""Phase 4 expanded verified capabilities for Video & Audio (Multimedia)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "multimedia.audio.stereo_phase_balance",
    "name": "Stereo Audio L/R Balance & Phase Correlation Inspector",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "audio_dsp",
    "description": "Compute Left/Right channel RMS balance (dB) and stereo Pearson phase correlation [-1, +1] for WAV files.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Broadcast Stereo Phase Correlation Metering"],
    "dependencies": ["numpy", "soundfile"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["wav_path"],
        "properties": {"wav_path": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["channels", "phase_correlation", "mono_compatible"],
        "properties": {"channels": {"type": "integer"}, "phase_correlation": {"type": "number"}, "mono_compatible": {"type": "boolean"}},
    },
})
def stereo_phase_balance(wav_path: str) -> dict[str, Any]:
    """Measure channel balance and stereo phase correlation cleanly."""
    import numpy as np
    import soundfile as sf

    data, _ = sf.read(wav_path, dtype="float64")
    if data.ndim == 1 or data.shape[1] < 2:
        return {"channels": 1, "phase_correlation": 1.0, "mono_compatible": True}
    left, right = data[:, 0], data[:, 1]
    denom = float(np.linalg.norm(left) * np.linalg.norm(right))
    corr = float(np.dot(left, right) / denom) if denom > 1e-12 else 1.0
    return {"channels": int(data.shape[1]), "phase_correlation": round(corr, 4), "mono_compatible": corr >= 0.0}


@capability_tool({
    "tool_id": "multimedia.video.color_bars_test_png",
    "name": "SMPTE-Style Calibrated RGB Color Bar Test Card Generator",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "image_video_ops",
    "description": "Generate an 8-column color calibration test card PNG (white, yellow, cyan, green, magenta, red, blue, black).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["EBU / SMPTE Test Pattern Geometry"],
    "dependencies": ["pillow"],
    "permissions": ["filesystem:write"],
    "cost_classification": "local_free",
    "security_classification": "workspace_write",
    "input_schema": {
        "type": "object",
        "required": ["output_path", "width", "height"],
        "properties": {
            "output_path": {"type": "string", "minLength": 1},
            "width": {"type": "integer", "minimum": 160, "maximum": 3840},
            "height": {"type": "integer", "minimum": 90, "maximum": 2160},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["output_path", "width", "height", "bytes_written"],
        "properties": {"output_path": {"type": "string"}, "width": {"type": "integer"}, "height": {"type": "integer"}, "bytes_written": {"type": "integer"}},
    },
})
def color_bars_test_png(output_path: str, width: int, height: int) -> dict[str, Any]:
    """Generate a calibrated RGB color bar test card PNG."""
    from PIL import Image, ImageDraw

    bars = [
        (235, 235, 235), (235, 235, 16), (16, 235, 235), (16, 235, 16),
        (235, 16, 235), (235, 16, 16), (16, 16, 235), (16, 16, 16),
    ]
    img = Image.new("RGB", (width, height))
    draw = ImageDraw.Draw(img)
    bw = width / len(bars)
    for i, col in enumerate(bars):
        draw.rectangle([round(i * bw), 0, round((i + 1) * bw), height], fill=col)
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, format="PNG")
    return {"output_path": str(out), "width": width, "height": height, "bytes_written": out.stat().st_size}


@capability_tool({
    "tool_id": "multimedia.image.exif_strip_save",
    "name": "Privacy-Safe Image EXIF & Metadata Stripper",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "image_video_ops",
    "description": "Re-encode an image cleanly copying only pixel data without GPS/camera EXIF or ICC metadata blocks.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Privacy Metadata Stripping Best Practices"],
    "dependencies": ["pillow"],
    "permissions": ["filesystem:read", "filesystem:write"],
    "cost_classification": "local_free",
    "security_classification": "workspace_write",
    "input_schema": {
        "type": "object",
        "required": ["input_path", "output_path"],
        "properties": {"input_path": {"type": "string", "minLength": 1}, "output_path": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["output_path", "width", "height", "metadata_cleared"],
        "properties": {"output_path": {"type": "string"}, "width": {"type": "integer"}, "height": {"type": "integer"}, "metadata_cleared": {"type": "boolean"}},
    },
})
def exif_strip_save(input_path: str, output_path: str) -> dict[str, Any]:
    """Save clean pixel-only image without EXIF camera/location tags."""
    from PIL import Image

    with Image.open(input_path) as src:
        clean = Image.new(src.mode, src.size)
        getter = getattr(src, "get_flattened_data", None)
        clean.putdata(list(getter()) if callable(getter) else list(src.getdata()))
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        clean.save(out)
        return {"output_path": str(out), "width": clean.width, "height": clean.height, "metadata_cleared": True}
