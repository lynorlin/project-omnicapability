---
department_id: gaming
title: "Gaming Utilities"
target_tools: 2000
registered_tools: 55
verified_tools: 55
tags: [department, gaming]
---

# Gaming Utilities (`gaming`)

Back to [[00 - Home MOC]] | [[18-Layer System Architecture]]

- **Target Allocation:** 2,000
- **Currently Registered:** 55
- **Verified Countable:** 55
- **Module Directory:** `capabilities/gaming`

## Taxonomy Subcategories & Families

### FPS, Frame-Time & Bottleneck Analysis (`performance_telemetry` — Target: 800)
Families: `frametime_percentiles`, `bottleneck_estimator`, `sensitivity_edpi`, `display_refresh_math`

### Save Backups, Mods & Compatibility (`library_saves` — Target: 700)
Families: `save_snapshot_backup`, `mod_load_order`, `ini_config_diff`, `storage_footprint`

### Network Jitter, Latency & Input Polling (`network_diagnostics` — Target: 500)
Families: `ping_jitter_stats`, `packet_loss_calc`, `controller_deadzone_curve`

## Implemented Capabilities

- **`gaming.config.ini_diff`** (VERIFIED, `local_free`) — Game INI Configuration Differ: Compare two INI configuration files section-by-section and return added, removed, and changed keys.
- **`gaming.display.fov_aspect_convert`** (VERIFIED, `local_free`) — Horizontal <-> Vertical Game FOV Converter: Convert Horizontal Field of View (HFOV) to Vertical FOV (VFOV) and 21:9 ultrawide equivalent using exact trigonometry.
- **`gaming.display.fov_convert`** (VERIFIED, `local_free`) — Horizontal-Vertical Field of View Converter: Convert between horizontal and vertical camera FOV degrees for any display aspect ratio.
- **`gaming.display.hdr_nits_pq_eotf_nits`** (VERIFIED, `local_free`) — SMPTE ST 2084 HDR10 PQ Signal <-> Display Nits Converter: Convert HDR10 ST 2084 Perceptual Quantizer signal [0..1] into absolute luminance cd/m^2 nits (up to 10,000).
- **`gaming.display.input_to_photon_budget`** (VERIFIED, `local_free`) — End-to-End Click-to-Photon Latency Breakdown Calculator: Sum average mouse poll delay, simulation/render queue frames, and display refresh scanout into total system latency ms.
- **`gaming.display.motion_blur_persistence`** (VERIFIED, `local_free`) — Sample-and-Hold Display MPRT Motion Blur Estimator: Calculate perceived motion-blur pixel smear at a given horizontal pan speed (px/sec) and display persistence ms.
- **`gaming.display.ppi_viewing_distance`** (VERIFIED, `local_free`) — Monitor Pixel Density (PPI) & Retina Viewing Distance Calculator: Compute screen PPI from pixel resolution & diagonal inches plus minimum 20/20 retinal acuity distance in cm.
- **`gaming.display.refresh_vrr_window`** (VERIFIED, `local_free`) — Monitor VRR & Frame-Cap Calculator: Compute optimal VRR (G-Sync/FreeSync) frame-rate cap, frame-time target ms, and VRR range boundaries from display Hz.
- **`gaming.display.vrr_window`** (VERIFIED, `local_free`) — Variable Refresh Rate (FreeSync / G-Sync) Window Analyzer: Measure percentage of observed frame rates inside a monitor's VRR active window vs LFC/tearing zones.
- **`gaming.gpu.vram_budget`** (VERIFIED, `local_free`) — VRAM Render Target & Texture Pool Estimator: Estimate total GPU framebuffer, shadow map, and streamed texture memory against available card VRAM.
- **`gaming.hardware.bottleneck_ratio`** (VERIFIED, `local_free`) — CPU vs GPU Frame-Time Bottleneck Analyzer: Compare CPU render-thread vs GPU frame times to identify which subsystem limits frame rate and headroom.
- **`gaming.hardware.psu_wattage_headroom`** (VERIFIED, `local_free`) — Gaming PC PSU Wattage & Transient Spike Headroom Estimator: Sum CPU package power, GPU TBP (with transient excursion factor), drives/fans, and compare to PSU rating.
- **`gaming.input.controller_deadzone`** (VERIFIED, `local_free`) — Analog Stick Radial Deadzone & Response Curve: Apply scaled radial deadzone and power response curve to raw analog stick (x, y) coordinates in [-1, 1].
- **`gaming.input.deadzone_curve`** (VERIFIED, `local_free`) — Controller Analog Stick Radial Deadzone & Response Curve: Apply inner radial deadzone, outer clamp, and response exponent to raw [-1, 1] dual-axis stick coordinates.
- **`gaming.input.mouse_edpi_cm360`** (VERIFIED, `local_free`) — Mouse eDPI & cm/360° Sensitivity Converter: Compute effective DPI (eDPI) and physical centimeters per 360-degree turn from DPI, sensitivity, and yaw.
- **`gaming.input.polling_rate_jitter`** (VERIFIED, `local_free`) — Mouse/Controller Polling Rate & Jitter Analyzer: Compute effective USB polling frequency (Hz) and interval standard deviation from microsecond inter-event deltas.
- **`gaming.library.save_backup_rotate_plan`** (VERIFIED, `local_free`) — Dry-Run Save-Game Snapshot Retention Rotation Planner: Compute a non-destructive keep/prune save-file rotation plan retaining the newest keep_count backups.
- **`gaming.library_saves.achievement_completion_pct`** (VERIFIED, `local_free`) — Game Library Achievement Trophy Progression & Rarity Scorer: Aggregate per-game unlocked vs total achievements reporting global completion %, platinum/100% titles, and remaining count.
- **`gaming.library_saves.proton_prefix_manifest_scan`** (VERIFIED, `local_free`) — Cold Game Library Storage Reclamation Advisor: Identify unplayed installed game entries older than stale_days and compute reclaimable disk GB without modifying files.
- **`gaming.library_saves.save_file_compression_ratio`** (VERIFIED, `local_free`) — In-Memory Game Save Snapshot Zlib Compression Savings Estimator: Measure raw vs zlib level-6 compressed byte footprint and space savings percentage for save payloads.
- **`gaming.library_saves.save_slot_checksum_compare`** (VERIFIED, `local_free`) — Game Save Payload SHA-256 Snapshot & Byte-Diff Comparator: Hash two save-file payloads and report SHA-256 match, size delta, and first differing byte offset.
- **`gaming.mod.load_order_conflicts`** (VERIFIED, `local_free`) — Game Mod Load-Order Override & Dependency Checker: Detect missing parent mod dependencies and asset path override collisions across ordered mod manifests.
- **`gaming.mods.load_order_resolve`** (VERIFIED, `local_free`) — Game Mod Load-Order & Conflict Resolver: Compute valid topological load order for game mods given dependencies and flag missing masters or incompatibilities.
- **`gaming.network.bufferbloat_latency_delta`** (VERIFIED, `local_free`) — Idle vs Under-Load Ping Bufferbloat Severity Grader: Compare idle vs download/upload loaded ping latency distributions and assign a bufferbloat latency penalty grade.
- **`gaming.network.ping_jitter_stats`** (VERIFIED, `local_free`) — Game Network Ping & Jitter Diagnostics: Compute mean RTT, RFC 3550 jitter, P95 latency, and packet loss percentage from ping samples (null = timeout).
- **`gaming.network.qos_score`** (VERIFIED, `local_free`) — Multiplayer Network Latency, Jitter & Packet Loss Scorer: Compute RTT mean, jitter (std/MAD), packet loss percentage, and E-model style connection quality grade.
- **`gaming.network.tick_interpolation_window`** (VERIFIED, `local_free`) — Netcode Snapshot Interpolation Buffer Sizer: Compute safe client snapshot interpolation delay ms (cl_interp style) from server tickrate Hz and observed jitter.
- **`gaming.network_diagnostics.jitter_mos_voip_quality`** (VERIFIED, `local_free`) — Squad Voice/Relay E-Model R-Factor & MOS Quality Scorer: Compute ITU-T G.107 simplified E-Model R-factor and Mean Opinion Score (MOS 1.0-4.5) from ping, jitter, and packet loss %.
- **`gaming.network_diagnostics.mtu_mss_overhead_calc`** (VERIFIED, `local_free`) — Gaming Router / VPN Packet MTU & TCP MSS Size Calculator: Compute optimal IPv4/IPv6 TCP MSS and ICMP ping DF payload size preventing fragmentation across Ethernet/PPPoE/WireGuard.
- **`gaming.network_diagnostics.nat_type_p2p_reachability_matrix`** (VERIFIED, `local_free`) — NAT Topology Peer-to-Peer Session Reachability Classifier: Determine whether two players behind Open, Moderate, or Strict NAT can connect directly or require TURN relay.
- **`gaming.network_diagnostics.packet_loss_burst_len_stats`** (VERIFIED, `local_free`) — Gilbert-Elliott Packet Delivery Burst Outage Analyzer: Compute aggregate packet loss %, maximum consecutive dropped packet burst, and burst event count.
- **`gaming.network_diagnostics.tickrate_interp_delay_ms`** (VERIFIED, `local_free`) — Multiplayer Server Tickrate & Client Lerp Interpolation Delay: Compute tick duration, interpolation lerp window (cl_interp), and effective peek latency budget.
- **`gaming.perf.bottleneck_balance`** (VERIFIED, `local_free`) — CPU vs GPU Frame-Time Bottleneck Analyzer: Identify whether CPU simulation or GPU rendering limits target FPS and calculate frame-time headroom.
- **`gaming.perf.dlss_upscale_ratio`** (VERIFIED, `local_free`) — Spatial/Temporal Upscaler Render Resolution Calculator: Calculate internal render width/height and shading pixel savings across Quality/Balanced/Performance upscale presets.
- **`gaming.perf.frame_pacing_variance`** (VERIFIED, `local_free`) — Frame-Time Delta RMSSD Smoothness Scorer: Compute Root-Mean-Square of Successive Differences (RMSSD) across frame times to score pacing consistency.
- **`gaming.perf.frametime_percentiles`** (VERIFIED, `local_free`) — Frame-Time P99 / 0.1% Low & Stutter Analyzer: Compute average FPS, 1% low, 0.1% low FPS, and stutter spike count (>2x median) from raw frame times in ms.
- **`gaming.perf.frametime_stats`** (VERIFIED, `local_free`) — Frame-Time & 1% / 0.1% Low FPS Analyzer: Compute average FPS, 1% low FPS, 0.1% low FPS, frame-time P99, and stutter spikes from millisecond frame-time samples.
- **`gaming.perf.shader_spike`** (VERIFIED, `local_free`) — Shader Compilation Micro-Stutter Detector: Detect isolated shader/PSO compilation frame-time hitch events (>3x rolling median with rapid recovery).
- **`gaming.perf.thermal_throttle_detect`** (VERIFIED, `local_free`) — CPU/GPU Thermal Throttle Correlation Detector: Detect simultaneous high-temperature threshold exceedance (>=tj_limit_c) coupled with clock frequency drops.
- **`gaming.perf.vram_texture_budget`** (VERIFIED, `local_free`) — Game Texture VRAM Footprint Estimator: Estimate total mipmapped GPU VRAM usage in MB for texture batches across RGBA8, BC7/DXT5, and BC1 compression.
- **`gaming.performance.one_pct_low_fps_calc`** (VERIFIED, `local_free`) — Average, 1% Low & 0.1% Low FPS Frame-Time Telemetry Scorer: Compute true frame-time-weighted average FPS, 1% low FPS, and 0.1% low FPS cleanly from frame durations in ms.
- **`gaming.performance.upscale_render_res`** (VERIFIED, `local_free`) — DLSS / FSR Preset Internal Render Resolution Calculator: Compute exact internal base render resolution (width x height) and pixel fill reduction from output display dimensions and upscale preset.
- **`gaming.performance_telemetry.display_dsc_link_bandwidth`** (VERIFIED, `local_free`) — DisplayPort/HDMI Raw Link Gbps vs DSC 3:1 Compression Sufficiency: Compute uncompressed CVT-RB pixel bitrate Gbps against DisplayPort 1.4/2.1 or HDMI 2.1 link rates and DSC need.
- **`gaming.performance_telemetry.display_refresh_frame_cap`** (VERIFIED, `local_free`) — G-Sync / FreeSync Optimal Reflex VRR FPS Cap Calculator: Compute recommended low-latency VRR FPS limit below monitor max refresh rate to avoid V-Sync input lag ceiling.
- **`gaming.performance_telemetry.dlss_frame_gen_pacing_est`** (VERIFIED, `local_free`) — Interpolated Frame-Generation Perceived FPS vs Base Latency Model: Compute interpolated display FPS vs base render FPS and latency floor warning threshold (<40 base FPS).
- **`gaming.performance_telemetry.dlss_frame_time_gain`** (VERIFIED, `local_free`) — Render Scale FPS Uplift & Frame-Time Savings Calculator: Quantify frame-time delta (ms saved) and percentage FPS speedup between native rendering and upscaled execution.
- **`gaming.performance_telemetry.frametime_onepct_jitter_budget`** (VERIFIED, `local_free`) — Frame-Time 1% Low FPS & Target Hz Jitter Budget Audit: Analyze frame-time samples (ms) for average FPS, 1% low FPS, stutter spikes, and miss ratio against display Hz.
- **`gaming.performance_telemetry.gpu_power_perf_per_watt`** (VERIFIED, `local_free`) — GPU FPS-per-Watt Thermal Efficiency Curve Calculator: Rank GPU power limit tuning points by FPS-per-watt and efficiency vs baseline TDP.
- **`gaming.performance_telemetry.latency_reflex_pct_gain`** (VERIFIED, `local_free`) — System Click-to-Photon Latency Delta & Percent Improvement Calculator: Compute exact ms delta and percentage responsiveness improvement from baseline vs low-latency frame-queue settings.
- **`gaming.performance_telemetry.mouse_cm360_sensitivity`** (VERIFIED, `local_free`) — Cross-Engine FPS Mouse cm/360 Sensitivity Matcher: Convert DPI, game sensitivity, and engine yaw degree increment into exact physical cm/360 and inches/360 turn distance.
- **`gaming.performance_telemetry.ram_dual_channel_bandwidth_calc`** (VERIFIED, `local_free`) — System DRAM Single/Dual/Quad Channel Peak GB/s Calculator: Compute theoretical memory bandwidth (GB/s) from DDR MT/s speed, channel count, and per-channel bus width.
- **`gaming.performance_telemetry.vram_frame_budget_split`** (VERIFIED, `local_free`) — GPU VRAM Framebuffer, OS Reserve & Texture Pool Partitioner: Compute available VRAM texture budget after OS reserve, swapchain buffers, and RT/geometry overhead.
- **`gaming.saves.snapshot_hash`** (VERIFIED, `local_free`) — Save-Slot Integrity Manifest & Backup Checksum: Compute deterministic SHA-256 checksums over save-file slots so corruption can be detected before overwrite.
- **`gaming.storage.save_manifest_diff`** (VERIFIED, `local_free`) — Game Save Directory Backup Manifest Differ: Compare two local save directories via SHA-256 hashes to report modified, new, and deleted save files.
- **`gaming.storage.shader_cache_size_audit`** (VERIFIED, `local_free`) — Game Shader-Cache Asset Directory Size Breakdown: Analyze shader-cache and pipeline-cache files inside a directory non-destructively reporting MB total and largest files.
