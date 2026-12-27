"""Phase 6 expanded verified capabilities for Video & Audio (Multimedia)."""

from __future__ import annotations

import re
from collections import Counter
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "multimedia.audio.zero_crossing_rate",
    "name": "Audio Zero-Crossing Rate (ZCR) Speech/Percussive Feature",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "audio_dsp",
    "description": "Compute signal Zero-Crossing Rate (crossings/sample and Hz equivalent) across a WAV recording via soundfile + NumPy.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Audio Time-Domain Zero-Crossing Rate Feature"],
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
        "required": ["zcr_per_sample", "estimated_crossing_hz", "sample_rate"],
        "properties": {"zcr_per_sample": {"type": "number"}, "estimated_crossing_hz": {"type": "number"}, "sample_rate": {"type": "integer"}},
    },
})
def zero_crossing_rate(wav_path: str) -> dict[str, Any]:
    """Calculate audio zero-crossing rate cleanly via NumPy."""
    import numpy as np
    import soundfile as sf

    data, sr = sf.read(wav_path, dtype="float64")
    mono = data.mean(axis=1) if data.ndim > 1 else data
    if len(mono) < 2:
        raise ValueError("Audio clip too short to compute zero-crossing rate.")
    crossings = int(np.sum(np.diff(np.signbit(mono))))
    zcr = crossings / (len(mono) - 1)
    est_hz = (zcr * sr) / 2.0
    return {"zcr_per_sample": round(zcr, 5), "estimated_crossing_hz": round(est_hz, 2), "sample_rate": int(sr)}


@capability_tool({
    "tool_id": "multimedia.image.laplacian_sharpness_cv",
    "name": "OpenCV Laplacian Focus Sharpness & Blur Detector",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "image_video_ops",
    "description": "Compute Laplacian variance focus sharpness metric via OpenCV to detect out-of-focus blurry frames.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Pech-Pacheco Laplacian Variance Focus Measure"],
    "dependencies": ["opencv-python"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["image_path"],
        "properties": {"image_path": {"type": "string", "minLength": 1}, "blur_threshold": {"type": "number", "minimum": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["laplacian_variance", "is_sharp"],
        "properties": {"laplacian_variance": {"type": "number"}, "is_sharp": {"type": "boolean"}},
    },
})
def laplacian_sharpness_cv(image_path: str, blur_threshold: float = 50.0) -> dict[str, Any]:
    """Measure spatial image sharpness via OpenCV Laplacian variance."""
    import cv2

    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(f"Unable to read image: {image_path}")
    var = float(cv2.Laplacian(img, cv2.CV_64F).var())
    return {"laplacian_variance": round(var, 3), "is_sharp": var >= blur_threshold}


@capability_tool({
    "tool_id": "multimedia.video.aspect_pad_geometry",
    "name": "Even-Aligned Video Transcode Scale & Pad Box Calculator",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "image_video_ops",
    "description": "Calculate macroblock-even YUV420p scale width/height and pad offsets to fit inside a target video canvas.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["H.264 Mod-2 Aspect-Preserving Scale & Pad"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["src_width", "src_height", "dst_width", "dst_height"],
        "properties": {
            "src_width": {"type": "integer", "minimum": 16},
            "src_height": {"type": "integer", "minimum": 16},
            "dst_width": {"type": "integer", "minimum": 16},
            "dst_height": {"type": "integer", "minimum": 16},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["scaled_w", "scaled_h", "pad_x", "pad_y"],
        "properties": {"scaled_w": {"type": "integer"}, "scaled_h": {"type": "integer"}, "pad_x": {"type": "integer"}, "pad_y": {"type": "integer"}},
    },
})
def aspect_pad_geometry(src_width: int, src_height: int, dst_width: int, dst_height: int) -> dict[str, Any]:
    """Compute even-pixel fitted video dimensions and centering offsets."""
    scale = min(dst_width / src_width, dst_height / src_height)
    sw = max(2, int(round(src_width * scale)) & ~1)
    sh = max(2, int(round(src_height * scale)) & ~1)
    return {
        "scaled_w": sw,
        "scaled_h": sh,
        "pad_x": (dst_width - sw) // 2,
        "pad_y": (dst_height - sh) // 2,
    }


@capability_tool({
    "tool_id": "multimedia.subtitles.speaker_tag_stats",
    "name": "Transcript Speaker Turn & Word-Share Diarization Stats",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "subtitles_captions",
    "description": "Aggregate 'Speaker: utterance' lines in podcast/video transcripts into turn counts and spoken word share %.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Podcast Transcript Speaker Talk-Time Analytics"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["transcript"],
        "properties": {"transcript": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["speaker_count", "word_share_pct", "turns_by_speaker"],
        "properties": {"speaker_count": {"type": "integer"}, "word_share_pct": {"type": "object"}, "turns_by_speaker": {"type": "object"}},
    },
})
def speaker_tag_stats(transcript: str) -> dict[str, Any]:
    """Compute per-speaker turn count and spoken word percentages."""
    turns: Counter[str] = Counter()
    words: Counter[str] = Counter()
    for raw in transcript.splitlines():
        m = re.match(r"^\s*\[?([A-Za-z0-9 _.-]{1,32})\]?:\s*(.+)$", raw)
        if not m:
            continue
        spk, body = m.group(1).strip(), m.group(2).strip()
        turns[spk] += 1
        words[spk] += len(body.split())
    if not turns:
        raise ValueError("No 'Speaker: utterance' lines detected.")
    tot_w = max(1, sum(words.values()))
    shares = {spk: round((w / tot_w) * 100.0, 2) for spk, w in words.items()}
    return {"speaker_count": len(turns), "word_share_pct": shares, "turns_by_speaker": dict(turns)}
