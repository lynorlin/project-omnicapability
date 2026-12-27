"""Phase 8 expanded verified capabilities for Video & Audio (Multimedia)."""

from __future__ import annotations

import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "multimedia.audio_dsp.bpm_onset_peak_estimate",
    "name": "Acoustic Envelope Autocorrelation Beat Tempo (BPM) Estimator",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "audio_dsp",
    "description": "Estimate dominant periodic beat tempo in [60, 180] BPM from RMS amplitude envelope autocorrelation over a WAV file.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Time-Domain Envelope Autocorrelation Tempo Estimation"],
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
        "required": ["estimated_bpm", "envelope_frames"],
        "properties": {"estimated_bpm": {"type": "number"}, "envelope_frames": {"type": "integer"}},
    },
})
def bpm_onset_peak_estimate(wav_path: str) -> dict[str, Any]:
    """Estimate acoustic beat tempo cleanly via envelope autocorrelation."""
    import numpy as np
    import soundfile as sf

    data, sr = sf.read(wav_path, dtype="float64")
    mono = data.mean(axis=1) if data.ndim > 1 else data
    hop = max(64, sr // 100)  # ~10ms frames
    frames = len(mono) // hop
    if frames < 120:
        raise ValueError("WAV clip must be >= 1.2s for tempo periodicity estimation.")
    trimmed = mono[: frames * hop].reshape(frames, hop)
    env = np.sqrt(np.mean(trimmed ** 2, axis=1))
    env = env - env.mean()
    ac = np.correlate(env, env, mode="full")[frames - 1 :]
    fps = sr / hop
    min_lag = max(1, int((60.0 / 180.0) * fps))
    max_lag = min(len(ac) - 1, int((60.0 / 60.0) * fps))
    if max_lag <= min_lag:
        raise ValueError("Unable to bound BPM search lags.")
    best_lag = min_lag + int(np.argmax(ac[min_lag : max_lag + 1]))
    bpm = 60.0 * fps / best_lag
    return {"estimated_bpm": round(float(bpm), 2), "envelope_frames": int(frames)}


@capability_tool({
    "tool_id": "multimedia.subtitles_captions.srt_line_length_cps_lint",
    "name": "Netflix-Style SRT Subtitle Line Count & 42-Char Width Linter",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "subtitles_captions",
    "description": "Audit SRT caption cue text blocks for >2 lines per cue or >42 characters per line cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Broadcast / Streaming Timed Text <=42 CPL Line Wrapping Guide"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["srt_text"],
        "properties": {"srt_text": {"type": "string", "minLength": 12}},
    },
    "output_schema": {
        "type": "object",
        "required": ["cue_count", "violations", "compliant"],
        "properties": {"cue_count": {"type": "integer"}, "violations": {"type": "array"}, "compliant": {"type": "boolean"}},
    },
})
def srt_line_length_cps_lint(srt_text: str) -> dict[str, Any]:
    """Lint SRT caption line counts and 42-character max line length."""
    blocks = [b.strip() for b in re.split(r"\r?\n\r?\n", srt_text.strip()) if "-->" in b]
    if not blocks:
        raise ValueError("No valid SRT cue blocks found.")
    viols = []
    for idx, blk in enumerate(blocks, start=1):
        lines = [ln.strip() for ln in blk.splitlines()]
        text_lines = [ln for ln in lines[2:] if ln]
        if len(text_lines) > 2:
            viols.append({"cue": idx, "issue": f"{len(text_lines)} lines (>2)"})
        if any(len(tl) > 42 for tl in text_lines):
            viols.append({"cue": idx, "issue": "line exceeds 42 chars"})
    return {"cue_count": len(blocks), "violations": viols, "compliant": len(viols) == 0}


@capability_tool({
    "tool_id": "multimedia.video_planning.color_lut_cube_parse_lint",
    "name": "Adobe .cube 3D LUT Header & Sample Table Integrity Validator",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "video_planning",
    "description": "Parse .cube 3D color LUT text validating LUT_3D_SIZE and exact N^3 RGB triplet entry count.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Adobe Cube LUT Specification v1.0"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["cube_text"],
        "properties": {"cube_text": {"type": "string", "minLength": 15}},
    },
    "output_schema": {
        "type": "object",
        "required": ["lut_size", "expected_rows", "actual_rows", "valid"],
        "properties": {"lut_size": {"type": "integer"}, "expected_rows": {"type": "integer"}, "actual_rows": {"type": "integer"}, "valid": {"type": "boolean"}},
    },
})
def color_lut_cube_parse_lint(cube_text: str) -> dict[str, Any]:
    """Validate .cube 3D color LUT metadata and sample lattice completeness."""
    size = None
    rows = 0
    for raw in cube_text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.upper().startswith("LUT_3D_SIZE"):
            size = int(line.split()[-1])
        elif re.match(r"^-?\d+(?:\.\d+)?\s+-?\d+(?:\.\d+)?\s+-?\d+(?:\.\d+)?$", line):
            rows += 1
    if size is None or size < 2:
        raise ValueError("Missing valid LUT_3D_SIZE header.")
    exp = size ** 3
    return {"lut_size": size, "expected_rows": exp, "actual_rows": rows, "valid": rows == exp}


@capability_tool({
    "tool_id": "multimedia.audio_dsp.dynamic_range_crest_factor",
    "name": "Audio Peak-to-RMS Crest Factor (dB) Dynamic Range Meter",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "audio_dsp",
    "description": "Measure peak-to-RMS Crest Factor in dB across a WAV audio file via soundfile + NumPy cleanly.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["AES Audio Crest Factor Peak-to-RMS Dynamic Range"],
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
        "required": ["crest_factor_db", "peak_linear", "rms_linear"],
        "properties": {"crest_factor_db": {"type": "number"}, "peak_linear": {"type": "number"}, "rms_linear": {"type": "number"}},
    },
})
def dynamic_range_crest_factor(wav_path: str) -> dict[str, Any]:
    """Compute audio crest factor (20*log10(peak/rms)) cleanly via NumPy."""
    import numpy as np
    import soundfile as sf

    data, _sr = sf.read(wav_path, dtype="float64")
    mono = data.mean(axis=1) if data.ndim > 1 else data
    rms = float(np.sqrt(np.mean(mono ** 2)))
    peak = float(np.max(np.abs(mono)))
    if rms <= 1e-12:
        raise ValueError("Silent audio clip has undefined crest factor.")
    cf_db = 20.0 * float(np.log10(peak / rms))
    return {"crest_factor_db": round(cf_db, 3), "peak_linear": round(peak, 5), "rms_linear": round(rms, 5)}
