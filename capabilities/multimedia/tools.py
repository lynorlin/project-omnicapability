"""Video and Audio department capabilities (real WAV synthesis/DSP, SRT/VTT subtitles, video bitrate math)."""

from __future__ import annotations

import math
import re
import struct
import wave
from pathlib import Path
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "multimedia.audio.wav_generate_tone",
    "name": "PCM WAV Sine/Square Tone Synthesizer",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "audio_dsp",
    "description": "Synthesize a mono 16-bit PCM .wav audio file at a specified frequency, duration, and sample rate.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RIFF WAVE PCM specification", "Python wave module"],
    "permissions": ["filesystem:write"],
    "cost_classification": "local_free",
    "security_classification": "workspace_write",
    "input_schema": {
        "type": "object",
        "required": ["output_path", "frequency_hz", "duration_seconds"],
        "properties": {
            "output_path": {"type": "string", "minLength": 1},
            "frequency_hz": {"type": "number", "minimum": 20, "maximum": 20000},
            "duration_seconds": {"type": "number", "minimum": 0.05, "maximum": 30},
            "sample_rate": {"type": "integer", "enum": [16000, 22050, 44100, 48000]},
            "amplitude": {"type": "number", "minimum": 0.05, "maximum": 1.0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["output_path", "frames", "sample_rate"],
        "properties": {"output_path": {"type": "string"}, "frames": {"type": "integer"}, "sample_rate": {"type": "integer"}},
    },
})
def wav_generate_tone(
    output_path: str,
    frequency_hz: float,
    duration_seconds: float,
    sample_rate: int = 16000,
    amplitude: float = 0.5,
) -> dict[str, Any]:
    out_p = Path(output_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    n_frames = int(sample_rate * duration_seconds)
    scale = int(32767 * amplitude)
    samples = [
        int(scale * math.sin(2.0 * math.pi * frequency_hz * (i / sample_rate)))
        for i in range(n_frames)
    ]
    pcm_bytes = struct.pack(f"<{n_frames}h", *samples)
    with wave.open(str(out_p), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm_bytes)
    return {"output_path": str(out_p), "frames": n_frames, "sample_rate": sample_rate}


@capability_tool({
    "tool_id": "multimedia.audio.wav_analyze",
    "name": "PCM WAV Loudness & Metadata Analyzer",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "audio_dsp",
    "description": "Inspect a local 16-bit PCM .wav file and compute channels, sample rate, duration, peak dBFS, and RMS dBFS.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["ITU/EBU digital dBFS metering"],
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
        "required": ["channels", "sample_rate", "duration_seconds", "peak_dbfs", "rms_dbfs"],
        "properties": {
            "channels": {"type": "integer"},
            "sample_rate": {"type": "integer"},
            "duration_seconds": {"type": "number"},
            "peak_dbfs": {"type": "number"},
            "rms_dbfs": {"type": "number"},
        },
    },
})
def wav_analyze(wav_path: str) -> dict[str, Any]:
    with wave.open(wav_path, "rb") as wf:
        ch = wf.getnchannels()
        sw = wf.getsampwidth()
        sr = wf.getframerate()
        nf = wf.getnframes()
        raw = wf.readframes(nf)
    if sw != 2:
        raise ValueError(f"Only 16-bit PCM WAV supported (got sampwidth={sw}).")
    total_samples = nf * ch
    vals = struct.unpack(f"<{total_samples}h", raw) if total_samples else (0,)
    peak = max((abs(v) for v in vals), default=0) / 32768.0
    rms = math.sqrt(sum((v / 32768.0) ** 2 for v in vals) / max(1, len(vals)))
    peak_db = 20.0 * math.log10(peak) if peak > 0 else -120.0
    rms_db = 20.0 * math.log10(rms) if rms > 0 else -120.0
    return {
        "channels": ch,
        "sample_rate": sr,
        "duration_seconds": round(nf / sr, 4),
        "peak_dbfs": round(peak_db, 2),
        "rms_dbfs": round(rms_db, 2),
    }


@capability_tool({
    "tool_id": "multimedia.audio.wav_silence_detect",
    "name": "WAV Silence Window Detector",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "audio_dsp",
    "description": "Detect contiguous silence regions in a 16-bit PCM .wav file below an RMS dBFS threshold.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Windowed RMS silence thresholding"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["wav_path"],
        "properties": {
            "wav_path": {"type": "string", "minLength": 1},
            "threshold_dbfs": {"type": "number", "maximum": 0},
            "window_ms": {"type": "integer", "minimum": 20, "maximum": 1000},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["silent_intervals"],
        "properties": {"silent_intervals": {"type": "array"}},
    },
})
def wav_silence_detect(wav_path: str, threshold_dbfs: float = -40.0, window_ms: int = 100) -> dict[str, Any]:
    with wave.open(wav_path, "rb") as wf:
        sr = wf.getframerate()
        ch = wf.getnchannels()
        nf = wf.getnframes()
        raw = wf.readframes(nf)
    vals = struct.unpack(f"<{nf * ch}h", raw)
    step = max(1, int((sr * window_ms) / 1000) * ch)
    intervals: list[dict[str, float]] = []
    cur_start: float | None = None
    for idx in range(0, len(vals), step):
        chunk = vals[idx : idx + step]
        rms = math.sqrt(sum((v / 32768.0) ** 2 for v in chunk) / max(1, len(chunk)))
        db = 20.0 * math.log10(rms) if rms > 0 else -120.0
        t_sec = idx / (sr * ch)
        if db <= threshold_dbfs:
            if cur_start is None:
                cur_start = t_sec
        else:
            if cur_start is not None:
                intervals.append({"start_sec": round(cur_start, 3), "end_sec": round(t_sec, 3)})
                cur_start = None
    if cur_start is not None:
        intervals.append({"start_sec": round(cur_start, 3), "end_sec": round(nf / sr, 3)})
    return {"silent_intervals": intervals}


@capability_tool({
    "tool_id": "multimedia.subtitles.srt_parse_lint",
    "name": "SRT Subtitle Timing & Reading-Speed Linter",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "subtitles_captions",
    "description": "Parse SRT captions and check for timestamp overlaps, excessive reading speed (>20 cps), and long lines.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SubRip SRT & Netflix Timed Text Style Guide"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["srt_text"],
        "properties": {"srt_text": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["cue_count", "warnings"],
        "properties": {"cue_count": {"type": "integer"}, "warnings": {"type": "array"}},
    },
})
def srt_parse_lint(srt_text: str) -> dict[str, Any]:
    def to_sec(ts: str) -> float:
        h, m, rest = ts.split(":")
        s, ms = rest.replace(".", ",").split(",")
        return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0

    blocks = re.split(r"\r?\n\s*\r?\n", srt_text.strip())
    warnings: list[str] = []
    prev_end = 0.0
    cues = 0
    for b in blocks:
        lines = [ln.strip() for ln in b.splitlines() if ln.strip()]
        if len(lines) < 3:
            continue
        m = re.match(r"(\d{2}:\d{2}:\d{2}[,.]\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}[,.]\d{3})", lines[1])
        if not m:
            continue
        cues += 1
        start, end = to_sec(m.group(1)), to_sec(m.group(2))
        if start < prev_end:
            warnings.append(f"Cue {cues} overlaps previous cue.")
        dur = max(0.01, end - start)
        body = " ".join(lines[2:])
        if len(body) / dur > 20.0:
            warnings.append(f"Cue {cues} reading speed exceeds 20 chars/sec.")
        if any(len(ln) > 42 for ln in lines[2:]):
            warnings.append(f"Cue {cues} has a line longer than 42 characters.")
        prev_end = end
    return {"cue_count": cues, "warnings": warnings}


@capability_tool({
    "tool_id": "multimedia.subtitles.srt_to_vtt",
    "name": "SRT to WebVTT Converter & Time-Shifter",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "subtitles_captions",
    "description": "Convert SubRip (.srt) captions into WebVTT (.vtt) format with optional millisecond offset shift.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["W3C WebVTT Specification"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["srt_text"],
        "properties": {
            "srt_text": {"type": "string", "minLength": 5},
            "shift_ms": {"type": "integer"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["vtt_text"],
        "properties": {"vtt_text": {"type": "string"}},
    },
})
def srt_to_vtt(srt_text: str, shift_ms: int = 0) -> dict[str, Any]:
    def shift_ts(ts: str) -> str:
        h, m, rest = ts.split(":")
        s, ms = rest.replace(".", ",").split(",")
        total_ms = max(0, ((int(h) * 3600 + int(m) * 60 + int(s)) * 1000 + int(ms)) + shift_ms)
        nh, rem = divmod(total_ms, 3_600_000)
        nm, rem = divmod(rem, 60_000)
        ns, nms = divmod(rem, 1000)
        return f"{nh:02d}:{nm:02d}:{ns:02d}.{nms:03d}"

    out = ["WEBVTT", ""]
    for b in re.split(r"\r?\n\s*\r?\n", srt_text.strip()):
        lines = [ln.rstrip() for ln in b.splitlines() if ln.strip()]
        if len(lines) >= 2 and "-->" in lines[1]:
            t1, t2 = [p.strip() for p in lines[1].split("-->", 1)]
            out.append(f"{shift_ts(t1)} --> {shift_ts(t2.split()[0])}")
            out.extend(lines[2:])
            out.append("")
    return {"vtt_text": "\n".join(out)}


@capability_tool({
    "tool_id": "multimedia.video.bitrate_budget",
    "name": "Video Bitrate & File-Size Planner",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "video_planning",
    "description": "Compute video bitrate kbps from target file size MB, duration seconds, and audio bitrate kbps.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Multimedia encoding bitrate budgeting"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["target_size_mb", "duration_seconds"],
        "properties": {
            "target_size_mb": {"type": "number", "exclusiveMinimum": 0},
            "duration_seconds": {"type": "number", "exclusiveMinimum": 0},
            "audio_kbps": {"type": "number", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["video_kbps", "total_kbps"],
        "properties": {"video_kbps": {"type": "number"}, "total_kbps": {"type": "number"}},
    },
})
def bitrate_budget(target_size_mb: float, duration_seconds: float, audio_kbps: float = 128.0) -> dict[str, Any]:
    total_kilobits = target_size_mb * 8192.0
    total_kbps = total_kilobits / duration_seconds
    video_kbps = max(0.0, total_kbps - audio_kbps)
    return {"video_kbps": round(video_kbps, 2), "total_kbps": round(total_kbps, 2)}


@capability_tool({
    "tool_id": "multimedia.video.aspect_letterbox",
    "name": "Video Aspect-Ratio Fit & Padding Calculator",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "video_planning",
    "description": "Calculate even-aligned scaled dimensions and letterbox/pillarbox margins to fit source video into target frame.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["FFmpeg scale/pad geometry"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["src_w", "src_h", "dst_w", "dst_h"],
        "properties": {
            "src_w": {"type": "integer", "minimum": 2},
            "src_h": {"type": "integer", "minimum": 2},
            "dst_w": {"type": "integer", "minimum": 2},
            "dst_h": {"type": "integer", "minimum": 2},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["scaled_w", "scaled_h", "pad_x", "pad_y"],
        "properties": {
            "scaled_w": {"type": "integer"},
            "scaled_h": {"type": "integer"},
            "pad_x": {"type": "integer"},
            "pad_y": {"type": "integer"},
        },
    },
})
def aspect_letterbox(src_w: int, src_h: int, dst_w: int, dst_h: int) -> dict[str, Any]:
    scale = min(dst_w / src_w, dst_h / src_h)
    sw = int(round((src_w * scale) / 2) * 2)
    sh = int(round((src_h * scale) / 2) * 2)
    return {
        "scaled_w": sw,
        "scaled_h": sh,
        "pad_x": max(0, (dst_w - sw) // 2),
        "pad_y": max(0, (dst_h - sh) // 2),
    }
