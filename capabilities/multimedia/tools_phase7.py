"""Phase 7 expanded verified capabilities for Video & Audio (Multimedia)."""

from __future__ import annotations

import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "multimedia.audio.spectral_centroid_hz",
    "name": "Audio RFFT Spectral Centroid Brightness Analyzer",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "audio_dsp",
    "description": "Compute spectral centroid (frequency center-of-mass in Hz) of a WAV file via soundfile + NumPy RFFT.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Discrete RFFT Spectral Centroid Timbre Feature"],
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
        "required": ["centroid_hz", "sample_rate"],
        "properties": {"centroid_hz": {"type": "number"}, "sample_rate": {"type": "integer"}},
    },
})
def spectral_centroid_hz(wav_path: str) -> dict[str, Any]:
    """Compute magnitude-weighted RFFT spectral centroid in Hz."""
    import numpy as np
    import soundfile as sf

    data, sr = sf.read(wav_path, dtype="float64")
    mono = data.mean(axis=1) if data.ndim > 1 else data
    if len(mono) < 8:
        raise ValueError("WAV clip too short for FFT spectral analysis.")
    mags = np.abs(np.fft.rfft(mono))
    freqs = np.fft.rfftfreq(len(mono), d=1.0 / sr)
    denom = float(mags.sum())
    if denom <= 1e-12:
        raise ValueError("Silent audio clip has undefined spectral centroid.")
    centroid = float((freqs * mags).sum() / denom)
    return {"centroid_hz": round(centroid, 2), "sample_rate": int(sr)}


@capability_tool({
    "tool_id": "multimedia.subtitles.srt_overlap_gap_audit",
    "name": "SRT Subtitle Cue Overlap & Duration Anomaly Auditor",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "subtitles_captions",
    "description": "Parse SRT timestamp ranges and detect inverted durations or overlapping consecutive caption cues.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SubRip SRT Cue Timing Integrity"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["srt_text"],
        "properties": {"srt_text": {"type": "string", "minLength": 12}},
    },
    "output_schema": {
        "type": "object",
        "required": ["cue_count", "overlaps", "invalid_durations", "clean"],
        "properties": {
            "cue_count": {"type": "integer"},
            "overlaps": {"type": "array"},
            "invalid_durations": {"type": "array"},
            "clean": {"type": "boolean"},
        },
    },
})
def srt_overlap_gap_audit(srt_text: str) -> dict[str, Any]:
    """Audit SRT subtitle cue start/end timings for overlaps and zero durations."""
    pat = re.compile(r"(\d{2}):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2})[,.](\d{3})")
    matches = list(pat.finditer(srt_text))
    if not matches:
        raise ValueError("No valid SRT cue timecodes found.")

    def _ms(h: str, m: str, s: str, ms: str) -> int:
        return ((int(h) * 3600) + (int(m) * 60) + int(s)) * 1000 + int(ms)

    intervals = [(_ms(*m.groups()[:4]), _ms(*m.groups()[4:])) for m in matches]
    invalid = [idx + 1 for idx, (st, en) in enumerate(intervals) if en <= st]
    overlaps = [idx + 1 for idx in range(len(intervals) - 1) if intervals[idx + 1][0] < intervals[idx][1]]
    return {"cue_count": len(intervals), "overlaps": overlaps, "invalid_durations": invalid, "clean": not invalid and not overlaps}


@capability_tool({
    "tool_id": "multimedia.video.storage_size_estimate",
    "name": "Muxed Video+Audio Export File Size Estimator",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "video_planning",
    "description": "Estimate encoded MP4/MKV container storage size in MiB and GiB from video kbps, audio kbps, and clip seconds.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Bitrate x Duration Multiplexed Media Sizing"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["video_kbps", "audio_kbps", "duration_seconds"],
        "properties": {
            "video_kbps": {"type": "number", "minimum": 50},
            "audio_kbps": {"type": "number", "minimum": 16},
            "duration_seconds": {"type": "number", "minimum": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["estimated_mib", "estimated_gib"],
        "properties": {"estimated_mib": {"type": "number"}, "estimated_gib": {"type": "number"}},
    },
})
def storage_size_estimate(video_kbps: float, audio_kbps: float, duration_seconds: float) -> dict[str, Any]:
    """Calculate expected container byte footprint from bitrates and duration."""
    total_bits = (video_kbps + audio_kbps) * 1000.0 * duration_seconds * 1.015
    mib = (total_bits / 8.0) / (1024.0 * 1024.0)
    return {"estimated_mib": round(mib, 2), "estimated_gib": round(mib / 1024.0, 4)}


@capability_tool({
    "tool_id": "multimedia.audio.silence_head_tail_trim_bounds",
    "name": "WAV Leading & Trailing Silence Trim Sample-Offset Finder",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "audio_dsp",
    "description": "Locate exact non-silent [start_sample, end_sample] boundaries in a WAV file above a dBFS gate without mutating audio.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Non-Destructive Audio Endpoint Gating"],
    "dependencies": ["numpy", "soundfile"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["wav_path"],
        "properties": {"wav_path": {"type": "string", "minLength": 1}, "threshold_dbfs": {"type": "number", "minimum": -90, "maximum": -1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["start_sample", "end_sample", "trimmed_duration_sec"],
        "properties": {"start_sample": {"type": "integer"}, "end_sample": {"type": "integer"}, "trimmed_duration_sec": {"type": "number"}},
    },
})
def silence_head_tail_trim_bounds(wav_path: str, threshold_dbfs: float = -40.0) -> dict[str, Any]:
    """Find head/tail non-silent sample bounds cleanly via NumPy."""
    import numpy as np
    import soundfile as sf

    data, sr = sf.read(wav_path, dtype="float64")
    mono = np.abs(data.mean(axis=1) if data.ndim > 1 else data)
    amp = 10.0 ** (threshold_dbfs / 20.0)
    active = np.flatnonzero(mono >= amp)
    if len(active) == 0:
        raise ValueError("Audio clip falls completely below threshold.")
    st, en = int(active[0]), int(active[-1] + 1)
    return {"start_sample": st, "end_sample": en, "trimmed_duration_sec": round((en - st) / sr, 4)}
