"""Video and Audio Phase 2 capabilities (WAV normalize, WAV trim, FFmpeg command builder, VTT merge, SMPTE)."""

from __future__ import annotations

import math
import re
import struct
import wave
from pathlib import Path
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "multimedia.audio.wav_normalize_gain",
    "name": "PCM WAV Peak Normalizer",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "audio_dsp",
    "description": "Peak-normalize a 16-bit PCM .wav file to a target dBFS ceiling and write the normalized .wav output.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Digital audio peak gain normalization"],
    "permissions": ["filesystem:read", "filesystem:write"],
    "cost_classification": "local_free",
    "security_classification": "workspace_write",
    "input_schema": {
        "type": "object",
        "required": ["input_path", "output_path"],
        "properties": {
            "input_path": {"type": "string", "minLength": 1},
            "output_path": {"type": "string", "minLength": 1},
            "target_peak_dbfs": {"type": "number", "minimum": -24.0, "maximum": -0.1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["output_path", "gain_applied_db"],
        "properties": {"output_path": {"type": "string"}, "gain_applied_db": {"type": "number"}},
    },
})
def wav_normalize_gain(input_path: str, output_path: str, target_peak_dbfs: float = -1.0) -> dict[str, Any]:
    with wave.open(input_path, "rb") as wf:
        ch, sw, sr, nf = wf.getnchannels(), wf.getsampwidth(), wf.getframerate(), wf.getnframes()
        raw = wf.readframes(nf)
    if sw != 2:
        raise ValueError("Only 16-bit PCM WAV supported.")
    vals = struct.unpack(f"<{nf * ch}h", raw)
    peak = max((abs(v) for v in vals), default=0)
    if peak == 0:
        gain = 1.0
        gain_db = 0.0
    else:
        target_amp = 32767.0 * (10.0 ** (target_peak_dbfs / 20.0))
        gain = target_amp / peak
        gain_db = 20.0 * math.log10(gain)
    scaled = [max(-32768, min(32767, int(round(v * gain)))) for v in vals]
    out_p = Path(output_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_p), "wb") as out_wf:
        out_wf.setnchannels(ch)
        out_wf.setsampwidth(sw)
        out_wf.setframerate(sr)
        out_wf.writeframes(struct.pack(f"<{len(scaled)}h", *scaled))
    return {"output_path": str(out_p), "gain_applied_db": round(gain_db, 3)}


@capability_tool({
    "tool_id": "multimedia.audio.wav_trim_slice",
    "name": "PCM WAV Lossless Time Slicer",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "audio_dsp",
    "description": "Trim a 16-bit PCM .wav file cleanly between start_sec and end_sec into a new .wav file.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Python wave frame slicing"],
    "permissions": ["filesystem:read", "filesystem:write"],
    "cost_classification": "local_free",
    "security_classification": "workspace_write",
    "input_schema": {
        "type": "object",
        "required": ["input_path", "output_path", "start_sec", "end_sec"],
        "properties": {
            "input_path": {"type": "string", "minLength": 1},
            "output_path": {"type": "string", "minLength": 1},
            "start_sec": {"type": "number", "minimum": 0},
            "end_sec": {"type": "number", "exclusiveMinimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["output_path", "trimmed_duration_sec"],
        "properties": {"output_path": {"type": "string"}, "trimmed_duration_sec": {"type": "number"}},
    },
})
def wav_trim_slice(input_path: str, output_path: str, start_sec: float, end_sec: float) -> dict[str, Any]:
    if end_sec <= start_sec:
        raise ValueError("end_sec must exceed start_sec.")
    with wave.open(input_path, "rb") as wf:
        ch, sw, sr, nf = wf.getnchannels(), wf.getsampwidth(), wf.getframerate(), wf.getnframes()
        f0 = min(nf, int(start_sec * sr))
        f1 = min(nf, int(end_sec * sr))
        wf.setpos(f0)
        sliced = wf.readframes(max(0, f1 - f0))
    out_p = Path(output_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_p), "wb") as out_wf:
        out_wf.setnchannels(ch)
        out_wf.setsampwidth(sw)
        out_wf.setframerate(sr)
        out_wf.writeframes(sliced)
    return {"output_path": str(out_p), "trimmed_duration_sec": round((f1 - f0) / sr, 4)}


@capability_tool({
    "tool_id": "multimedia.video.ffmpeg_pipeline_build",
    "name": "Safe FFmpeg Argument Vector Builder",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "video_planning",
    "description": "Construct a shell-safe FFmpeg argv list for transcoding, scaling, CRF compression, or audio extraction.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["FFmpeg CLI Transcode & Scale Options"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["input_file", "output_file", "preset_mode"],
        "properties": {
            "input_file": {"type": "string", "minLength": 1},
            "output_file": {"type": "string", "minLength": 1},
            "preset_mode": {"type": "string", "enum": ["h264_compress", "extract_mp3", "scale_1080p"]},
            "crf": {"type": "integer", "minimum": 14, "maximum": 35},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["argv"],
        "properties": {"argv": {"type": "array", "items": {"type": "string"}}},
    },
})
def ffmpeg_pipeline_build(
    input_file: str, output_file: str, preset_mode: str, crf: int = 23
) -> dict[str, Any]:
    if preset_mode == "h264_compress":
        argv = ["ffmpeg", "-y", "-i", input_file, "-c:v", "libx264", "-crf", str(crf), "-c:a", "aac", "-b:a", "128k", output_file]
    elif preset_mode == "extract_mp3":
        argv = ["ffmpeg", "-y", "-i", input_file, "-vn", "-c:a", "libmp3lame", "-q:a", "2", output_file]
    else:
        argv = ["ffmpeg", "-y", "-i", input_file, "-vf", "scale=-2:1080", "-c:v", "libx264", "-crf", str(crf), "-c:a", "copy", output_file]
    return {"argv": argv}


@capability_tool({
    "tool_id": "multimedia.subtitles.vtt_merge_cues",
    "name": "WebVTT Cue Transcript Paragraph Merger",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "subtitles_captions",
    "description": "Extract clean plain-text transcript paragraphs from a WebVTT (.vtt) subtitle file by stripping timestamps and tags.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["W3C WebVTT text extraction"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["vtt_text"],
        "properties": {"vtt_text": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["transcript", "cue_lines"],
        "properties": {"transcript": {"type": "string"}, "cue_lines": {"type": "integer"}},
    },
})
def vtt_merge_cues(vtt_text: str) -> dict[str, Any]:
    lines: list[str] = []
    for raw in vtt_text.splitlines():
        ln = raw.strip()
        if not ln or ln.startswith(("WEBVTT", "NOTE")) or "-->" in ln or ln.isdigit():
            continue
        clean = re.sub(r"<[^>]+>", "", ln).strip()
        if clean:
            lines.append(clean)
    return {"transcript": " ".join(lines), "cue_lines": len(lines)}


@capability_tool({
    "tool_id": "multimedia.video.frame_timecode_convert",
    "name": "SMPTE Frame <-> Timecode Converter",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "video_planning",
    "description": "Convert integer frame numbers to SMPTE non-drop-frame HH:MM:SS:FF timecodes and seconds at exact FPS.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SMPTE ST 12-1 Non-Drop-Frame Timecode"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["frame", "fps"],
        "properties": {
            "frame": {"type": "integer", "minimum": 0},
            "fps": {"type": "integer", "minimum": 1, "maximum": 240},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["timecode", "seconds"],
        "properties": {"timecode": {"type": "string"}, "seconds": {"type": "number"}},
    },
})
def frame_timecode_convert(frame: int, fps: int) -> dict[str, Any]:
    ff = frame % fps
    tot_sec = frame // fps
    hh, rem = divmod(tot_sec, 3600)
    mm, ss = divmod(rem, 60)
    return {"timecode": f"{hh:02d}:{mm:02d}:{ss:02d}:{ff:02d}", "seconds": round(frame / fps, 4)}
