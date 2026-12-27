---
department_id: multimedia
title: "Video and Audio"
target_tools: 2000
registered_tools: 55
verified_tools: 55
tags: [department, multimedia]
---

# Video and Audio (`multimedia`)

Back to [[00 - Home MOC]] | [[18-Layer System Architecture]]

- **Target Allocation:** 2,000
- **Currently Registered:** 55
- **Verified Countable:** 55
- **Module Directory:** `capabilities/multimedia`

## Taxonomy Subcategories & Families

### WAV/Audio Analysis & DSP (`audio_dsp` — Target: 800)
Families: `wav_metadata`, `rms_lufs_meter`, `silence_detector`, `tone_generator`, `audio_trim`

### SRT/VTT Subtitles & Synchronization (`subtitles_captions` — Target: 650)
Families: `srt_vtt_convert`, `subtitle_timeshift`, `subtitle_lint`, `reading_speed_cps`

### Video Bitrate, Frames & FFmpeg Pipelines (`video_planning` — Target: 550)
Families: `bitrate_calculator`, `aspect_ratio_fit`, `ffmpeg_cmd_builder`, `storyboard_timing`

## Implemented Capabilities

- **`multimedia.audio.clipping_detect`** (VERIFIED, `local_free`) — Digital Audio Clipping & DC Offset Inspector: Scan a WAV file for full-scale digital clipping peaks (|sample| >= threshold) and DC offset bias.
- **`multimedia.audio.dbfs_rms_peak_meter`** (VERIFIED, `local_free`) — Audio Peak dBFS, RMS Loudness & Crest Factor Meter: Compute sample peak dBFS, overall RMS dBFS, and dynamic crest factor dB from any WAV file via soundfile.
- **`multimedia.audio.fade_envelope`** (VERIFIED, `local_free`) — WAV Cosine Fade-In & Fade-Out Envelope Processor: Apply smooth half-cosine fade-in and fade-out envelopes to a WAV audio file via soundfile.
- **`multimedia.audio.fft_spectrum`** (VERIFIED, `local_free`) — Audio FFT Frequency Spectrum & Harmonic Peak Analyzer: Compute FFT magnitude spectrum over WAV file or float samples to find dominant frequency peaks and spectral centroid.
- **`multimedia.audio.resample_scipy`** (VERIFIED, `local_free`) — Audio Sample-Rate Converter (SciPy Signal): Resample a WAV audio file to a target sample rate cleanly using SciPy bandlimited resampling.
- **`multimedia.audio.silence_head_tail_trim_bounds`** (VERIFIED, `local_free`) — WAV Leading & Trailing Silence Trim Sample-Offset Finder: Locate exact non-silent [start_sample, end_sample] boundaries in a WAV file above a dBFS gate without mutating audio.
- **`multimedia.audio.spectral_centroid_hz`** (VERIFIED, `local_free`) — Audio RFFT Spectral Centroid Brightness Analyzer: Compute spectral centroid (frequency center-of-mass in Hz) of a WAV file via soundfile + NumPy RFFT.
- **`multimedia.audio.stereo_phase_balance`** (VERIFIED, `local_free`) — Stereo Audio L/R Balance & Phase Correlation Inspector: Compute Left/Right channel RMS balance (dB) and stereo Pearson phase correlation [-1, +1] for WAV files.
- **`multimedia.audio.wav_analyze`** (VERIFIED, `local_free`) — PCM WAV Loudness & Metadata Analyzer: Inspect a local 16-bit PCM .wav file and compute channels, sample rate, duration, peak dBFS, and RMS dBFS.
- **`multimedia.audio.wav_generate_tone`** (VERIFIED, `local_free`) — PCM WAV Sine/Square Tone Synthesizer: Synthesize a mono 16-bit PCM .wav audio file at a specified frequency, duration, and sample rate.
- **`multimedia.audio.wav_normalize_gain`** (VERIFIED, `local_free`) — PCM WAV Peak Normalizer: Peak-normalize a 16-bit PCM .wav file to a target dBFS ceiling and write the normalized .wav output.
- **`multimedia.audio.wav_silence_detect`** (VERIFIED, `local_free`) — WAV Silence Window Detector: Detect contiguous silence regions in a 16-bit PCM .wav file below an RMS dBFS threshold.
- **`multimedia.audio.wav_trim_slice`** (VERIFIED, `local_free`) — PCM WAV Lossless Time Slicer: Trim a 16-bit PCM .wav file cleanly between start_sec and end_sec into a new .wav file.
- **`multimedia.audio.zero_crossing_rate`** (VERIFIED, `local_free`) — Audio Zero-Crossing Rate (ZCR) Speech/Percussive Feature: Compute signal Zero-Crossing Rate (crossings/sample and Hz equivalent) across a WAV recording via soundfile + NumPy.
- **`multimedia.audio_dsp.bpm_onset_peak_estimate`** (VERIFIED, `local_free`) — Acoustic Envelope Autocorrelation Beat Tempo (BPM) Estimator: Estimate dominant periodic beat tempo in [60, 180] BPM from RMS amplitude envelope autocorrelation over a WAV file.
- **`multimedia.audio_dsp.dynamic_range_crest_factor`** (VERIFIED, `local_free`) — Audio Peak-to-RMS Crest Factor (dB) Dynamic Range Meter: Measure peak-to-RMS Crest Factor in dB across a WAV audio file via soundfile + NumPy cleanly.
- **`multimedia.audio_dsp.fade_in_out_envelope_samples`** (VERIFIED, `local_free`) — Audio Linear/Sine Fade-In & Fade-Out Gain Envelope Applier: Apply smooth linear or cosine fade-in / fade-out sample gains to prevent digital click artifacts.
- **`multimedia.audio_dsp.nyquist_alias_freq_fold`** (VERIFIED, `local_free`) — Audio ADC Sampling Nyquist & Aliased Fold-Back Frequency Solver: Compute Nyquist frequency fs/2, whether input signal f_in aliases, and apparent folded frequency cleanly.
- **`multimedia.audio_dsp.podcast_lufs_gain_adjust_db`** (VERIFIED, `local_free`) — Podcast -16 LUFS Loudness Gain Alignment & Peak Margin Audit: Calculate linear/dB makeup gain from integrated LUFS to target (-16/-14 LUFS) checking -1 dBTP limiter headroom.
- **`multimedia.audio_dsp.rms_loudness_lufs_approx`** (VERIFIED, `local_free`) — PCM Normalized Sample RMS Peak & dBFS Crest Factor Analyzer: Measure RMS level (dBFS), true sample peak (dBFS), and crest factor from normalized [-1, 1] audio samples.
- **`multimedia.audio_dsp.true_peak_oversample_linear_est`** (VERIFIED, `local_free`) — 4x Catmull-Rom Inter-Sample True-Peak Clipping Detector: 4x cubic Catmull-Rom interpolate PCM [-1, 1] samples to catch inter-sample true peaks exceeding 1.0 FS.
- **`multimedia.audio_dsp.wav_channel_split_balance`** (VERIFIED, `local_free`) — Stereo WAV Left/Right Channel RMS Balance & Offset Meter: Inspect stereo WAV L/R channels via soundfile + NumPy reporting L/R RMS dBFS and channel imbalance dB.
- **`multimedia.image.contact_sheet`** (VERIFIED, `local_free`) — Thumbnail Grid Contact Sheet Generator: Compose multiple image files into a uniform labeled contact sheet PNG via Pillow.
- **`multimedia.image.crop_aspect_center`** (VERIFIED, `local_free`) — Aspect-Ratio Center-Crop Image Formatter: Center-crop an image cleanly to exact 16:9, 4:3, or 1:1 proportions using Pillow without distortion.
- **`multimedia.image.dhash_compare`** (VERIFIED, `local_free`) — Perceptual dHash Image Similarity Comparator: Compute 64-bit difference hashes (dHash) for two image files and return Hamming distance and similarity.
- **`multimedia.image.exif_strip_save`** (VERIFIED, `local_free`) — Privacy-Safe Image EXIF & Metadata Stripper: Re-encode an image cleanly copying only pixel data without GPS/camera EXIF or ICC metadata blocks.
- **`multimedia.image.laplacian_sharpness_cv`** (VERIFIED, `local_free`) — OpenCV Laplacian Focus Sharpness & Blur Detector: Compute Laplacian variance focus sharpness metric via OpenCV to detect out-of-focus blurry frames.
- **`multimedia.image.watermark_stamp`** (VERIFIED, `local_free`) — Image Corner Label Watermark Stamper: Overlay a subtle translucent attribution pill banner in the bottom-right corner of an image.
- **`multimedia.subtitles.cps_reading_lint`** (VERIFIED, `local_free`) — Subtitle Reading Speed (CPS) & Line Width Linter: Audit SRT subtitle cues for reading speed (characters per second) and line width ergonomics.
- **`multimedia.subtitles.speaker_tag_stats`** (VERIFIED, `local_free`) — Transcript Speaker Turn & Word-Share Diarization Stats: Aggregate 'Speaker: utterance' lines in podcast/video transcripts into turn counts and spoken word share %.
- **`multimedia.subtitles.srt_overlap_gap_audit`** (VERIFIED, `local_free`) — SRT Subtitle Cue Overlap & Duration Anomaly Auditor: Parse SRT timestamp ranges and detect inverted durations or overlapping consecutive caption cues.
- **`multimedia.subtitles.srt_parse_lint`** (VERIFIED, `local_free`) — SRT Subtitle Timing & Reading-Speed Linter: Parse SRT captions and check for timestamp overlaps, excessive reading speed (>20 cps), and long lines.
- **`multimedia.subtitles.srt_timeshift`** (VERIFIED, `local_free`) — SRT Subtitle Offset Synchronizer: Shift all SubRip (.srt) cue timestamps by a positive or negative millisecond offset safely.
- **`multimedia.subtitles.srt_to_vtt`** (VERIFIED, `local_free`) — SRT to WebVTT Converter & Time-Shifter: Convert SubRip (.srt) captions into WebVTT (.vtt) format with optional millisecond offset shift.
- **`multimedia.subtitles.vtt_merge_cues`** (VERIFIED, `local_free`) — WebVTT Cue Transcript Paragraph Merger: Extract clean plain-text transcript paragraphs from a WebVTT (.vtt) subtitle file by stripping timestamps and tags.
- **`multimedia.subtitles.vtt_to_srt_convert`** (VERIFIED, `local_free`) — WebVTT to SubRip (.srt) Subtitle Converter: Parse WebVTT subtitle cues and emit sequentially numbered SubRip (.srt) formatted subtitles.
- **`multimedia.subtitles_captions.srt_cue_split_merge_check`** (VERIFIED, `local_free`) — SRT Subtitle Cue Timing Overlap & Line-Length Audit: Parse SRT subtitle cues to flag timing overlaps, CPS reading speed excesses, and >42-character lines.
- **`multimedia.subtitles_captions.srt_line_length_cps_lint`** (VERIFIED, `local_free`) — Netflix-Style SRT Subtitle Line Count & 42-Char Width Linter: Audit SRT caption cue text blocks for >2 lines per cue or >42 characters per line cleanly.
- **`multimedia.subtitles_captions.vtt_cue_clean_plain`** (VERIFIED, `local_free`) — WebVTT / SRT Caption Timestamp & Markup Stripper: Strip WEBVTT headers, numeric cue IDs, timecode ranges, and inline <b>/<i>/<u> tags into plain reading prose.
- **`multimedia.subtitles_captions.vtt_cue_identifier_audit`** (VERIFIED, `local_free`) — WebVTT Header, Dot-Timestamp & Duplicate Cue ID Auditor: Validate WebVTT signature header, dot-millisecond cue formatting, and unique optional cue identifiers.
- **`multimedia.video.aspect_letterbox`** (VERIFIED, `local_free`) — Video Aspect-Ratio Fit & Padding Calculator: Calculate even-aligned scaled dimensions and letterbox/pillarbox margins to fit source video into target frame.
- **`multimedia.video.aspect_pad_geometry`** (VERIFIED, `local_free`) — Even-Aligned Video Transcode Scale & Pad Box Calculator: Calculate macroblock-even YUV420p scale width/height and pad offsets to fit inside a target video canvas.
- **`multimedia.video.bitrate_budget`** (VERIFIED, `local_free`) — Video Bitrate & File-Size Planner: Compute video bitrate kbps from target file size MB, duration seconds, and audio bitrate kbps.
- **`multimedia.video.color_bars_test_png`** (VERIFIED, `local_free`) — SMPTE-Style Calibrated RGB Color Bar Test Card Generator: Generate an 8-column color calibration test card PNG (white, yellow, cyan, green, magenta, red, blue, black).
- **`multimedia.video.ffmpeg_pipeline_build`** (VERIFIED, `local_free`) — Safe FFmpeg Argument Vector Builder: Construct a shell-safe FFmpeg argv list for transcoding, scaling, CRF compression, or audio extraction.
- **`multimedia.video.frame_timecode_convert`** (VERIFIED, `local_free`) — SMPTE Frame <-> Timecode Converter: Convert integer frame numbers to SMPTE non-drop-frame HH:MM:SS:FF timecodes and seconds at exact FPS.
- **`multimedia.video.gop_keyframe_plan`** (VERIFIED, `local_free`) — Video GOP Keyframe & VBV Buffer Planner: Compute optimal H.264/HEVC keyframe interval, GOP frame count, and VBV buffer sizing for streaming targets.
- **`multimedia.video.storage_size_estimate`** (VERIFIED, `local_free`) — Muxed Video+Audio Export File Size Estimator: Estimate encoded MP4/MKV container storage size in MiB and GiB from video kbps, audio kbps, and clip seconds.
- **`multimedia.video_planning.anamorphic_desqueeze_dims`** (VERIFIED, `local_free`) — Anamorphic Cinema Lens Squeeze Factor to Square-Pixel DAR Solver: Compute desqueezed horizontal width (mod-2 aligned) and true display aspect ratio from sensor pixel squeeze factor.
- **`multimedia.video_planning.chroma_subsampling_bandwidth`** (VERIFIED, `local_free`) — Uncompressed Video Chroma Subsampling (4:4:4/4:2:2/4:2:0) Bitrate: Compute uncompressed pixel throughput and Gbps data rate across bit depths and chroma formats.
- **`multimedia.video_planning.color_lut_cube_parse_lint`** (VERIFIED, `local_free`) — Adobe .cube 3D LUT Header & Sample Table Integrity Validator: Parse .cube 3D color LUT text validating LUT_3D_SIZE and exact N^3 RGB triplet entry count.
- **`multimedia.video_planning.color_primaries_bt709_check`** (VERIFIED, `local_free`) — Video Color Space (BT.709 SDR vs BT.2020 HDR) Profile Validator: Validate video stream color_primaries, transfer, and matrix metadata against strict SDR (BT.709) or HDR10 (BT.2020+PQ).
- **`multimedia.video_planning.frame_timecode_smpte_convert`** (VERIFIED, `local_free`) — Frame Number <-> Non-Drop SMPTE HH:MM:SS:FF Timecode Converter: Convert integer frame indices into non-drop SMPTE HH:MM:SS:FF timecodes and total seconds for any integer fps.
- **`multimedia.video_planning.gop_segment_hls_calc`** (VERIFIED, `local_free`) — HLS/DASH ABR Segment Alignment & Keyframe GOP Calculator: Compute exact keyframe interval (frames) and segment count aligning GOP evenly with HLS target segment seconds.
- **`multimedia.video_planning.rec709_limited_vs_full_range_clip`** (VERIFIED, `local_free`) — SMPTE 8-Bit Limited Range [16..235] Legal Luma Excursion Audit: Audit 8-bit Y/luma values for sub-black (<16) and super-white (>235) broadcast legal range violations.
