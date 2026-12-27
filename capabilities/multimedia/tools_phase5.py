"""Phase 5 expanded verified capabilities for Video & Audio (Multimedia)."""

from __future__ import annotations

import math
import re
from pathlib import Path
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "multimedia.audio.dbfs_rms_peak_meter",
    "name": "Audio Peak dBFS, RMS Loudness & Crest Factor Meter",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "audio_dsp",
    "description": "Compute sample peak dBFS, overall RMS dBFS, and dynamic crest factor dB from any WAV file via soundfile.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["AES17 / Digital Audio Metering Standards"],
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
        "required": ["peak_dbfs", "rms_dbfs", "crest_factor_db"],
        "properties": {"peak_dbfs": {"type": "number"}, "rms_dbfs": {"type": "number"}, "crest_factor_db": {"type": "number"}},
    },
})
def dbfs_rms_peak_meter(wav_path: str) -> dict[str, Any]:
    """Measure peak, RMS, and crest factor in dBFS for WAV files."""
    import numpy as np
    import soundfile as sf

    data, _ = sf.read(wav_path, dtype="float64")
    flat = data.ravel()
    peak = max(1e-9, float(np.max(np.abs(flat))))
    rms = max(1e-9, float(np.sqrt(np.mean(flat ** 2))))
    peak_db = 20.0 * math.log10(peak)
    rms_db = 20.0 * math.log10(rms)
    return {
        "peak_dbfs": round(peak_db, 2),
        "rms_dbfs": round(rms_db, 2),
        "crest_factor_db": round(peak_db - rms_db, 2),
    }


@capability_tool({
    "tool_id": "multimedia.image.crop_aspect_center",
    "name": "Aspect-Ratio Center-Crop Image Formatter",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "image_video_ops",
    "description": "Center-crop an image cleanly to exact 16:9, 4:3, or 1:1 proportions using Pillow without distortion.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Pillow Exact Aspect Center Crop"],
    "dependencies": ["pillow"],
    "permissions": ["filesystem:read", "filesystem:write"],
    "cost_classification": "local_free",
    "security_classification": "workspace_write",
    "input_schema": {
        "type": "object",
        "required": ["input_path", "output_path", "aspect_ratio"],
        "properties": {
            "input_path": {"type": "string", "minLength": 1},
            "output_path": {"type": "string", "minLength": 1},
            "aspect_ratio": {"type": "string", "enum": ["16:9", "4:3", "1:1"]},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["output_path", "width", "height"],
        "properties": {"output_path": {"type": "string"}, "width": {"type": "integer"}, "height": {"type": "integer"}},
    },
})
def crop_aspect_center(input_path: str, output_path: str, aspect_ratio: str) -> dict[str, Any]:
    """Center-crop an image to exact aspect ratio cleanly."""
    from PIL import Image

    rw, rh = [int(x) for x in aspect_ratio.split(":")]
    target_ar = rw / rh
    with Image.open(input_path) as im:
        w, h = im.size
        cur_ar = w / h
        if cur_ar > target_ar:
            new_w = round(h * target_ar)
            left = (w - new_w) // 2
            box = (left, 0, left + new_w, h)
        else:
            new_h = round(w / target_ar)
            top = (h - new_h) // 2
            box = (0, top, w, top + new_h)
        cropped = im.crop(box)
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        cropped.save(out)
        return {"output_path": str(out), "width": cropped.width, "height": cropped.height}


@capability_tool({
    "tool_id": "multimedia.subtitles.vtt_to_srt_convert",
    "name": "WebVTT to SubRip (.srt) Subtitle Converter",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "subtitles_captions",
    "description": "Parse WebVTT subtitle cues and emit sequentially numbered SubRip (.srt) formatted subtitles.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["W3C WebVTT -> SubRip .srt Transcoding"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["vtt_text"],
        "properties": {"vtt_text": {"type": "string", "minLength": 10}},
    },
    "output_schema": {
        "type": "object",
        "required": ["srt_text", "cue_count"],
        "properties": {"srt_text": {"type": "string"}, "cue_count": {"type": "integer"}},
    },
})
def vtt_to_srt_convert(vtt_text: str) -> dict[str, Any]:
    """Convert WebVTT text cues cleanly into numbered SubRip (.srt)."""
    def _norm(t: str) -> str:
        t_clean = t.strip().replace(".", ",")
        if t_clean.count(":") == 1:
            t_clean = "00:" + t_clean
        return t_clean

    blocks = [b.strip() for b in re.split(r"\r?\n\r?\n", vtt_text.strip()) if b.strip()]
    out_blocks: list[str] = []
    idx = 0
    for blk in blocks:
        if blk.upper().startswith("WEBVTT"):
            continue
        lines = blk.splitlines()
        timing_i = next((i for i, l in enumerate(lines) if "-->" in l), -1)
        if timing_i == -1:
            continue
        a, b = lines[timing_i].split("-->", 1)
        b = b.strip().split()[0]
        body = "\n".join(lines[timing_i + 1 :]).strip()
        idx += 1
        out_blocks.append(f"{idx}\n{_norm(a)} --> {_norm(b)}\n{body}")
    if idx == 0:
        raise ValueError("No valid WebVTT cues found.")
    return {"srt_text": "\n\n".join(out_blocks) + "\n", "cue_count": idx}
