"""Phase 3 extended verified capabilities for the Video & Audio (Multimedia) department."""

from __future__ import annotations

import math
import re
from pathlib import Path
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "multimedia.audio.fft_spectrum",
    "name": "Audio FFT Frequency Spectrum & Harmonic Peak Analyzer",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "audio_dsp",
    "description": "Compute FFT magnitude spectrum over WAV file or float samples to find dominant frequency peaks and spectral centroid.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Cooley-Tukey Real FFT Spectral Analysis"],
    "dependencies": ["numpy", "soundfile"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "properties": {
            "wav_path": {"type": "string", "minLength": 1},
            "samples": {"type": "array", "items": {"type": "number"}},
            "sample_rate": {"type": "integer", "minimum": 1000},
            "top_k": {"type": "integer", "minimum": 1, "maximum": 20},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["peak_frequencies_hz", "spectral_centroid_hz", "sample_rate"],
        "properties": {
            "peak_frequencies_hz": {"type": "array"},
            "spectral_centroid_hz": {"type": "number"},
            "sample_rate": {"type": "integer"},
        },
    },
})
def fft_spectrum(
    wav_path: str | None = None,
    samples: list[float] | None = None,
    sample_rate: int = 16000,
    top_k: int = 5,
) -> dict[str, Any]:
    """Compute dominant FFT peaks and spectral centroid from WAV or raw samples."""
    import numpy as np

    if wav_path:
        import soundfile as sf

        data, sr = sf.read(wav_path, dtype="float64")
        arr = data.mean(axis=1) if data.ndim > 1 else data
        sample_rate = int(sr)
    elif samples and len(samples) >= 8:
        arr = np.asarray(samples, dtype=np.float64)
    else:
        raise ValueError("Provide either wav_path or at least 8 numeric audio samples.")

    window = np.hanning(len(arr))
    mag = np.abs(np.fft.rfft(arr * window))
    freqs = np.fft.rfftfreq(len(arr), d=1.0 / sample_rate)
    denom = float(mag.sum()) or 1.0
    centroid = float((freqs * mag).sum() / denom)
    top_idx = np.argsort(mag)[::-1][:top_k]
    peaks = [{"freq_hz": round(float(freqs[i]), 2), "magnitude": round(float(mag[i]), 4)} for i in top_idx]
    return {
        "peak_frequencies_hz": peaks,
        "spectral_centroid_hz": round(centroid, 2),
        "sample_rate": int(sample_rate),
    }


@capability_tool({
    "tool_id": "multimedia.audio.fade_envelope",
    "name": "WAV Cosine Fade-In & Fade-Out Envelope Processor",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "audio_dsp",
    "description": "Apply smooth half-cosine fade-in and fade-out envelopes to a WAV audio file via soundfile.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Cosine Taper Audio Envelope DSP"],
    "dependencies": ["numpy", "soundfile"],
    "permissions": ["filesystem:read", "filesystem:write"],
    "cost_classification": "local_free",
    "security_classification": "workspace_write",
    "input_schema": {
        "type": "object",
        "required": ["input_wav", "output_wav", "fade_in_ms", "fade_out_ms"],
        "properties": {
            "input_wav": {"type": "string", "minLength": 1},
            "output_wav": {"type": "string", "minLength": 1},
            "fade_in_ms": {"type": "number", "minimum": 0},
            "fade_out_ms": {"type": "number", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["output_wav", "frames_processed", "sample_rate"],
        "properties": {"output_wav": {"type": "string"}, "frames_processed": {"type": "integer"}, "sample_rate": {"type": "integer"}},
    },
})
def fade_envelope(input_wav: str, output_wav: str, fade_in_ms: float, fade_out_ms: float) -> dict[str, Any]:
    """Write a WAV file with smooth half-cosine fade-in and fade-out tapers."""
    import numpy as np
    import soundfile as sf

    data, sr = sf.read(input_wav, dtype="float64")
    n = len(data)
    fi = min(n, int(sr * (fade_in_ms / 1000.0)))
    fo = min(n, int(sr * (fade_out_ms / 1000.0)))
    out = data.copy()
    if fi > 0:
        curve = 0.5 * (1.0 - np.cos(np.linspace(0, np.pi, fi)))
        out[:fi] = (out[:fi].T * curve).T
    if fo > 0:
        curve = 0.5 * (1.0 + np.cos(np.linspace(0, np.pi, fo)))
        out[n - fo :] = (out[n - fo :].T * curve).T
    Path(output_wav).parent.mkdir(parents=True, exist_ok=True)
    sf.write(output_wav, out, sr)
    return {"output_wav": str(output_wav), "frames_processed": int(n), "sample_rate": int(sr)}


@capability_tool({
    "tool_id": "multimedia.audio.clipping_detect",
    "name": "Digital Audio Clipping & DC Offset Inspector",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "audio_dsp",
    "description": "Scan a WAV file for full-scale digital clipping peaks (|sample| >= threshold) and DC offset bias.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["ITU-R BS.1770 Digital Audio QC"],
    "dependencies": ["numpy", "soundfile"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["wav_path"],
        "properties": {
            "wav_path": {"type": "string", "minLength": 1},
            "clip_threshold": {"type": "number", "minimum": 0.5, "maximum": 1.0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["clipped_samples", "dc_offset", "peak_dbfs", "clean"],
        "properties": {
            "clipped_samples": {"type": "integer"},
            "dc_offset": {"type": "number"},
            "peak_dbfs": {"type": "number"},
            "clean": {"type": "boolean"},
        },
    },
})
def clipping_detect(wav_path: str, clip_threshold: float = 0.999) -> dict[str, Any]:
    """Detect clipped samples and DC offset bias in WAV files."""
    import numpy as np
    import soundfile as sf

    data, _ = sf.read(wav_path, dtype="float64")
    flat = np.abs(data).ravel()
    clipped = int(np.sum(flat >= clip_threshold))
    peak = float(np.max(flat)) if len(flat) else 0.0
    peak_dbfs = round(20.0 * math.log10(max(peak, 1e-9)), 2)
    dc = round(float(np.mean(data)), 6)
    return {"clipped_samples": clipped, "dc_offset": dc, "peak_dbfs": peak_dbfs, "clean": clipped == 0 and abs(dc) < 0.02}


@capability_tool({
    "tool_id": "multimedia.audio.resample_scipy",
    "name": "Audio Sample-Rate Converter (SciPy Signal)",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "audio_dsp",
    "description": "Resample a WAV audio file to a target sample rate cleanly using SciPy bandlimited resampling.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SciPy Polyphase / FFT Signal Resampling"],
    "dependencies": ["scipy", "soundfile"],
    "permissions": ["filesystem:read", "filesystem:write"],
    "cost_classification": "local_free",
    "security_classification": "workspace_write",
    "input_schema": {
        "type": "object",
        "required": ["input_wav", "output_wav", "target_sample_rate"],
        "properties": {
            "input_wav": {"type": "string", "minLength": 1},
            "output_wav": {"type": "string", "minLength": 1},
            "target_sample_rate": {"type": "integer", "minimum": 8000, "maximum": 192000},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["output_wav", "original_sr", "target_sr", "output_frames"],
        "properties": {"output_wav": {"type": "string"}, "original_sr": {"type": "integer"}, "target_sr": {"type": "integer"}, "output_frames": {"type": "integer"}},
    },
})
def resample_scipy(input_wav: str, output_wav: str, target_sample_rate: int) -> dict[str, Any]:
    """Resample WAV file cleanly to target_sample_rate."""
    import soundfile as sf
    from scipy.signal import resample

    data, orig_sr = sf.read(input_wav, dtype="float64")
    if orig_sr == target_sample_rate:
        out = data
    else:
        n_out = max(1, round(len(data) * (target_sample_rate / orig_sr)))
        out = resample(data, n_out, axis=0)
    Path(output_wav).parent.mkdir(parents=True, exist_ok=True)
    sf.write(output_wav, out, target_sample_rate)
    return {
        "output_wav": str(output_wav),
        "original_sr": int(orig_sr),
        "target_sr": int(target_sample_rate),
        "output_frames": int(len(out)),
    }


def _srt_to_ms(ts: str) -> int:
    hms, ms = ts.strip().split(",")
    h, m, s = [int(x) for x in hms.split(":")]
    return ((h * 3600) + (m * 60) + s) * 1000 + int(ms)


def _ms_to_srt(total_ms: int) -> str:
    ms = max(0, total_ms)
    h, rem = divmod(ms, 3600_000)
    m, rem = divmod(rem, 60_000)
    s, rem_ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{rem_ms:03d}"


@capability_tool({
    "tool_id": "multimedia.subtitles.srt_timeshift",
    "name": "SRT Subtitle Offset Synchronizer",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "subtitles_captions",
    "description": "Shift all SubRip (.srt) cue timestamps by a positive or negative millisecond offset safely.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SubRip SRT Timing Synchronization"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["srt_text", "offset_ms"],
        "properties": {"srt_text": {"type": "string", "minLength": 5}, "offset_ms": {"type": "integer"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["shifted_srt", "cue_count"],
        "properties": {"shifted_srt": {"type": "string"}, "cue_count": {"type": "integer"}},
    },
})
def srt_timeshift(srt_text: str, offset_ms: int) -> dict[str, Any]:
    """Shift SRT subtitle cues by exact millisecond delta."""
    pat = re.compile(r"(\d{2}:\d{2}:\d{2},\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2},\d{3})")
    count = 0

    def _sub(match: re.Match[str]) -> str:
        nonlocal count
        count += 1
        a = _ms_to_srt(_srt_to_ms(match.group(1)) + offset_ms)
        b = _ms_to_srt(_srt_to_ms(match.group(2)) + offset_ms)
        return f"{a} --> {b}"

    shifted = pat.sub(_sub, srt_text)
    if count == 0:
        raise ValueError("No valid SRT timestamp cues found.")
    return {"shifted_srt": shifted, "cue_count": count}


@capability_tool({
    "tool_id": "multimedia.subtitles.cps_reading_lint",
    "name": "Subtitle Reading Speed (CPS) & Line Width Linter",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "subtitles_captions",
    "description": "Audit SRT subtitle cues for reading speed (characters per second) and line width ergonomics.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Netflix Timed Text Style Guide"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["srt_text"],
        "properties": {
            "srt_text": {"type": "string", "minLength": 5},
            "max_cps": {"type": "number", "minimum": 5},
            "max_line_chars": {"type": "integer", "minimum": 20},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["cue_count", "violations", "compliant"],
        "properties": {"cue_count": {"type": "integer"}, "violations": {"type": "array"}, "compliant": {"type": "boolean"}},
    },
})
def cps_reading_lint(srt_text: str, max_cps: float = 20.0, max_line_chars: int = 42) -> dict[str, Any]:
    """Audit SRT subtitle blocks for CPS and line length limits."""
    blocks = [b.strip() for b in re.split(r"\r?\n\r?\n", srt_text.strip()) if b.strip()]
    violations: list[dict[str, Any]] = []
    cues = 0
    for blk in blocks:
        lines = blk.splitlines()
        if len(lines) < 3 or "-->" not in lines[1]:
            continue
        cues += 1
        t1, t2 = [p.strip() for p in lines[1].split("-->", 1)]
        dur_s = max(0.001, (_srt_to_ms(t2) - _srt_to_ms(t1)) / 1000.0)
        text_lines = lines[2:]
        cps = sum(len(l.strip()) for l in text_lines) / dur_s
        longest = max(len(l.strip()) for l in text_lines)
        if cps > max_cps or longest > max_line_chars:
            violations.append({"cue": lines[0], "cps": round(cps, 2), "max_line": longest})
    return {"cue_count": cues, "violations": violations, "compliant": len(violations) == 0 and cues > 0}


@capability_tool({
    "tool_id": "multimedia.image.dhash_compare",
    "name": "Perceptual dHash Image Similarity Comparator",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "image_video_ops",
    "description": "Compute 64-bit difference hashes (dHash) for two image files and return Hamming distance and similarity.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Neal Krawetz Perceptual dHash"],
    "dependencies": ["pillow"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["image_a", "image_b"],
        "properties": {"image_a": {"type": "string", "minLength": 1}, "image_b": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["hash_a", "hash_b", "hamming_distance", "similarity"],
        "properties": {"hash_a": {"type": "string"}, "hash_b": {"type": "string"}, "hamming_distance": {"type": "integer"}, "similarity": {"type": "number"}},
    },
})
def dhash_compare(image_a: str, image_b: str) -> dict[str, Any]:
    """Compute perceptual 64-bit dHash distance between two images."""
    from PIL import Image

    def _dhash(path: str) -> int:
        with Image.open(path) as img:
            gray = img.convert("L").resize((9, 8), Image.Resampling.LANCZOS)
            getter = getattr(gray, "get_flattened_data", None)
            px = list(getter()) if callable(getter) else list(gray.getdata())
        bits = 0
        for row in range(8):
            off = row * 9
            for col in range(8):
                if px[off + col] > px[off + col + 1]:
                    bits |= 1 << (row * 8 + col)
        return bits

    ha = _dhash(image_a)
    hb = _dhash(image_b)
    dist = (ha ^ hb).bit_count()
    return {
        "hash_a": f"{ha:016x}",
        "hash_b": f"{hb:016x}",
        "hamming_distance": dist,
        "similarity": round(1.0 - (dist / 64.0), 4),
    }


@capability_tool({
    "tool_id": "multimedia.image.contact_sheet",
    "name": "Thumbnail Grid Contact Sheet Generator",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "image_video_ops",
    "description": "Compose multiple image files into a uniform labeled contact sheet PNG via Pillow.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Pillow Grid Image Composition"],
    "dependencies": ["pillow"],
    "permissions": ["filesystem:read", "filesystem:write"],
    "cost_classification": "local_free",
    "security_classification": "workspace_write",
    "input_schema": {
        "type": "object",
        "required": ["image_paths", "output_path"],
        "properties": {
            "image_paths": {"type": "array", "minItems": 1, "items": {"type": "string"}},
            "output_path": {"type": "string", "minLength": 1},
            "columns": {"type": "integer", "minimum": 1, "maximum": 10},
            "thumb_width": {"type": "integer", "minimum": 64, "maximum": 1024},
            "thumb_height": {"type": "integer", "minimum": 64, "maximum": 1024},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["output_path", "width", "height", "tile_count"],
        "properties": {"output_path": {"type": "string"}, "width": {"type": "integer"}, "height": {"type": "integer"}, "tile_count": {"type": "integer"}},
    },
})
def contact_sheet(
    image_paths: list[str],
    output_path: str,
    columns: int = 2,
    thumb_width: int = 240,
    thumb_height: int = 160,
) -> dict[str, Any]:
    """Build a visual thumbnail contact sheet PNG."""
    from PIL import Image, ImageOps

    rows = math.ceil(len(image_paths) / columns)
    pad = 12
    w = columns * thumb_width + (columns + 1) * pad
    h = rows * thumb_height + (rows + 1) * pad
    canvas = Image.new("RGB", (w, h), (248, 247, 244))
    for idx, p in enumerate(image_paths):
        r, c = divmod(idx, columns)
        with Image.open(p) as im:
            tile = ImageOps.fit(im.convert("RGB"), (thumb_width, thumb_height), Image.Resampling.LANCZOS)
        canvas.paste(tile, (pad + c * (thumb_width + pad), pad + r * (thumb_height + pad)))
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out, format="PNG")
    return {"output_path": str(out), "width": w, "height": h, "tile_count": len(image_paths)}


@capability_tool({
    "tool_id": "multimedia.image.watermark_stamp",
    "name": "Image Corner Label Watermark Stamper",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "image_video_ops",
    "description": "Overlay a subtle translucent attribution pill banner in the bottom-right corner of an image.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Pillow Alpha Compositing"],
    "dependencies": ["pillow"],
    "permissions": ["filesystem:read", "filesystem:write"],
    "cost_classification": "local_free",
    "security_classification": "workspace_write",
    "input_schema": {
        "type": "object",
        "required": ["input_path", "output_path", "label"],
        "properties": {
            "input_path": {"type": "string", "minLength": 1},
            "output_path": {"type": "string", "minLength": 1},
            "label": {"type": "string", "minLength": 1},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["output_path", "width", "height"],
        "properties": {"output_path": {"type": "string"}, "width": {"type": "integer"}, "height": {"type": "integer"}},
    },
})
def watermark_stamp(input_path: str, output_path: str, label: str) -> dict[str, Any]:
    """Composite a subtle attribution watermark onto an image."""
    from PIL import Image, ImageDraw

    with Image.open(input_path) as im:
        base = im.convert("RGBA")
        overlay = Image.new("RGBA", base.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        box_w = min(base.width - 20, max(120, len(label) * 7 + 24))
        box_h = 28
        x1 = base.width - box_w - 12
        y1 = base.height - box_h - 12
        draw.rounded_rectangle([x1, y1, x1 + box_w, y1 + box_h], radius=6, fill=(17, 17, 17, 175))
        draw.text((x1 + 10, y1 + 8), label, fill=(250, 250, 248, 240))
        merged = Image.alpha_composite(base, overlay).convert("RGB")
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        merged.save(out)
        return {"output_path": str(out), "width": base.width, "height": base.height}


@capability_tool({
    "tool_id": "multimedia.video.gop_keyframe_plan",
    "name": "Video GOP Keyframe & VBV Buffer Planner",
    "version": "1.0.0",
    "category": "multimedia",
    "subcategory": "image_video_ops",
    "description": "Compute optimal H.264/HEVC keyframe interval, GOP frame count, and VBV buffer sizing for streaming targets.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["HLS / DASH Segment Alignment Guidelines"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["fps", "segment_seconds", "video_bitrate_kbps"],
        "properties": {
            "fps": {"type": "number", "minimum": 1},
            "segment_seconds": {"type": "number", "minimum": 0.5},
            "video_bitrate_kbps": {"type": "number", "minimum": 100},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["keyint_frames", "vbv_bufsize_kbits", "segment_size_mb"],
        "properties": {"keyint_frames": {"type": "integer"}, "vbv_bufsize_kbits": {"type": "integer"}, "segment_size_mb": {"type": "number"}},
    },
})
def gop_keyframe_plan(fps: float, segment_seconds: float, video_bitrate_kbps: float) -> dict[str, Any]:
    """Calculate keyframe spacing and VBV buffer parameters for segmented video delivery."""
    keyint = max(1, round(fps * segment_seconds))
    buf = round(video_bitrate_kbps * 1.5)
    seg_mb = (video_bitrate_kbps * segment_seconds) / (8.0 * 1024.0)
    return {
        "keyint_frames": keyint,
        "vbv_bufsize_kbits": buf,
        "segment_size_mb": round(seg_mb, 3),
    }
