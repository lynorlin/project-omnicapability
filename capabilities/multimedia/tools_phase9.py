"""Phase 9 expanded verified capabilities for Video & Audio (Multimedia)."""

from __future__ import annotations

import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "multimedia.audio_dsp.wav_channel_split_balance",
    "name": "Stereo WAV Left/Right Channel RMS Balance & Offset Meter",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "audio_dsp",
    "description": "Inspect stereo WAV L/R channels via soundfile + NumPy reporting L/R RMS dBFS and channel imbalance dB.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Stereo Audio L/R Balance & Gain Staging Metering"],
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
        "required": ["channels", "left_dbfs", "right_dbfs", "imbalance_db"],
        "properties": {"channels": {"type": "integer"}, "left_dbfs": {"type": "number"}, "right_dbfs": {"type": "number"}, "imbalance_db": {"type": "number"}},
    },
})
def wav_channel_split_balance(wav_path: str) -> dict[str, Any]:
    """Measure stereo left/right channel RMS balance cleanly."""
    import numpy as np
    import soundfile as sf

    data, _sr = sf.read(wav_path, dtype="float64")
    if data.ndim == 1:
        ch = 1
        left = right = data
    else:
        ch = data.shape[1]
        left, right = data[:, 0], data[:, min(1, ch - 1)]

    def _dbfs(x: Any) -> float:
        rms = max(1e-12, float(np.sqrt(np.mean(x ** 2))))
        return 20.0 * float(np.log10(rms))

    ld, rd = _dbfs(left), _dbfs(right)
    return {"channels": int(ch), "left_dbfs": round(ld, 2), "right_dbfs": round(rd, 2), "imbalance_db": round(abs(ld - rd), 2)}


@capability_tool({
    "tool_id": "multimedia.video_planning.gop_segment_hls_calc",
    "name": "HLS/DASH ABR Segment Alignment & Keyframe GOP Calculator",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "video_planning",
    "description": "Compute exact keyframe interval (frames) and segment count aligning GOP evenly with HLS target segment seconds.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Apple HLS Authoring Spec Keyframe & Segment Alignment"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["fps", "segment_sec", "duration_sec"],
        "properties": {
            "fps": {"type": "number", "minimum": 1},
            "segment_sec": {"type": "number", "minimum": 1, "maximum": 10},
            "duration_sec": {"type": "number", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["gop_frames", "segment_count", "exact_frame_aligned"],
        "properties": {"gop_frames": {"type": "integer"}, "segment_count": {"type": "integer"}, "exact_frame_aligned": {"type": "boolean"}},
    },
})
def gop_segment_hls_calc(fps: float, segment_sec: float, duration_sec: float) -> dict[str, Any]:
    """Compute ABR streaming GOP frame cadence and HLS segment count."""
    import math

    raw_gop = fps * segment_sec
    gop = round(raw_gop)
    segs = math.ceil(duration_sec / segment_sec)
    return {"gop_frames": int(gop), "segment_count": int(segs), "exact_frame_aligned": abs(raw_gop - gop) < 1e-6}


@capability_tool({
    "tool_id": "multimedia.subtitles_captions.vtt_cue_clean_plain",
    "name": "WebVTT / SRT Caption Timestamp & Markup Stripper",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "subtitles_captions",
    "description": "Strip WEBVTT headers, numeric cue IDs, timecode ranges, and inline <b>/<i>/<u> tags into plain reading prose.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["W3C WebVTT Transcript Plain-Text Extraction"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["caption_text"],
        "properties": {"caption_text": {"type": "string", "minLength": 10}},
    },
    "output_schema": {
        "type": "object",
        "required": ["transcript", "line_count"],
        "properties": {"transcript": {"type": "string"}, "line_count": {"type": "integer"}},
    },
})
def vtt_cue_clean_plain(caption_text: str) -> dict[str, Any]:
    """Extract clean spoken text lines from WebVTT or SRT subtitle files."""
    out = []
    for raw in caption_text.splitlines():
        s = raw.strip()
        if not s or s.upper() == "WEBVTT" or s.isdigit() or "-->" in s:
            continue
        clean = re.sub(r"<[^>]+>", "", s).strip()
        if clean:
            out.append(clean)
    if not out:
        raise ValueError("No spoken caption text lines extracted.")
    return {"transcript": "\n".join(out), "line_count": len(out)}


@capability_tool({
    "tool_id": "multimedia.audio_dsp.nyquist_alias_freq_fold",
    "name": "Audio ADC Sampling Nyquist & Aliased Fold-Back Frequency Solver",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "audio_dsp",
    "description": "Compute Nyquist frequency fs/2, whether input signal f_in aliases, and apparent folded frequency cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Nyquist-Shannon Sampling Theorem & Frequency Folding"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["sample_rate_hz", "signal_hz"],
        "properties": {"sample_rate_hz": {"type": "number", "minimum": 100}, "signal_hz": {"type": "number", "minimum": 0}},
    },
    "output_schema": {
        "type": "object",
        "required": ["nyquist_hz", "is_aliased", "apparent_hz"],
        "properties": {"nyquist_hz": {"type": "number"}, "is_aliased": {"type": "boolean"}, "apparent_hz": {"type": "number"}},
    },
})
def nyquist_alias_freq_fold(sample_rate_hz: float, signal_hz: float) -> dict[str, Any]:
    """Compute Nyquist ceiling and exact aliased fold frequency cleanly."""
    nyq = sample_rate_hz / 2.0
    if signal_hz <= nyq:
        app = signal_hz
        aliased = False
    else:
        aliased = True
        k = round(signal_hz / sample_rate_hz)
        app = abs(signal_hz - k * sample_rate_hz)
    return {"nyquist_hz": round(nyq, 2), "is_aliased": aliased, "apparent_hz": round(app, 2)}


@capability_tool({
    "tool_id": "multimedia.video_planning.color_primaries_bt709_check",
    "name": "Video Color Space (BT.709 SDR vs BT.2020 HDR) Profile Validator",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "video_planning",
    "description": "Validate video stream color_primaries, transfer, and matrix metadata against strict SDR (BT.709) or HDR10 (BT.2020+PQ).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["ITU-R BT.709 / BT.2020 Broadcast Color Pipeline Compliance"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["target_profile", "color_primaries", "color_trc", "colorspace"],
        "properties": {
            "target_profile": {"type": "string", "enum": ["sdr_bt709", "hdr10_bt2020"]},
            "color_primaries": {"type": "string", "minLength": 3},
            "color_trc": {"type": "string", "minLength": 3},
            "colorspace": {"type": "string", "minLength": 3},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["mismatches", "compliant"],
        "properties": {"mismatches": {"type": "array"}, "compliant": {"type": "boolean"}},
    },
})
def color_primaries_bt709_check(
    target_profile: str, color_primaries: str, color_trc: str, colorspace: str
) -> dict[str, Any]:
    """Audit video stream NCLC color tags cleanly against broadcast profiles."""
    if target_profile == "sdr_bt709":
        exp = ("bt709", "bt709", "bt709")
    else:
        exp = ("bt2020", "smpte2084", "bt2020nc")
    mism = []
    for k, got, want in (("color_primaries", color_primaries, exp[0]), ("color_trc", color_trc, exp[1]), ("colorspace", colorspace, exp[2])):
        if got.strip().lower() != want:
            mism.append(f"{k}={got!r} (expected {want!r})")
    return {"mismatches": mism, "compliant": len(mism) == 0}
