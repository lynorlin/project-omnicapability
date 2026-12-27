---
department_id: computer
title: "Computer and Operating Systems"
target_tools: 1500
registered_tools: 56
verified_tools: 55
tags: [department, computer]
---

# Computer and Operating Systems (`computer`)

Back to [[00 - Home MOC]] | [[18-Layer System Architecture]]

- **Target Allocation:** 1,500
- **Currently Registered:** 56
- **Verified Countable:** 55
- **Module Directory:** `capabilities/computer`

## Taxonomy Subcategories & Families

### OS, CPU, Disk & Environment Inspection (`system_inspection` — Target: 700)
Families: `system_profile`, `disk_usage_tree`, `env_path_audit`, `process_snapshot`

### Local Indexing, Sync & Backup Manifests (`filesystem_utilities` — Target: 800)
Families: `directory_index`, `incremental_backup_plan`, `symlink_audit`, `file_age_report`

## Implemented Capabilities

- **`computer.diagnostics.env_var_resolve_expand`** (VERIFIED, `local_free`) — Sandboxed Configuration ${VAR} Template Expander: Expand ${VAR} placeholders inside a config string against an explicit isolated variable dictionary.
- **`computer.diagnostics.log_tail_errors`** (VERIFIED, `local_free`) — Structured System Log Severity & Error Triage: Classify log stream lines into ERROR, WARNING, and INFO buckets and rank repeated failure signatures.
- **`computer.diagnostics.port_format_parse`** (VERIFIED, `local_free`) — Netstat / SS Socket Output Parser: Parse netstat or ss listening socket output text into structured protocol, local address, port, and state records.
- **`computer.diagnostics.small_file_fragment_ratio`** (VERIFIED, `local_free`) — Directory Small-File Fragmentation & Block Efficiency Audit: Measure share of tiny files (<4 KiB cluster block) and average file size across a directory cleanly.
- **`computer.disk.temp_bloat_preview`** (VERIFIED, `local_free`) — Non-Destructive Cache & Build Artifact Cleanup Preview: Estimate disk space occupied by __pycache__, .pyc, .tmp, and .log artifacts in a workspace without deleting files.
- **`computer.env.secret_leak_scan`** (VERIFIED, `local_free`) — Environment Variable Secret Exposure Auditor: Scan a candidate environment key-value map for sensitive credential names without echoing secret values.
- **`computer.files.find_duplicate_hashes`** (VERIFIED, `local_free`) — Content-Hashed Exact Duplicate File Finder: Scan a workspace directory using file-size prefiltering + streaming SHA-256 to locate byte-identical duplicate files cleanly.
- **`computer.files.line_ending_audit`** (VERIFIED, `local_free`) — Workspace Text File LF vs CRLF Line-Ending Auditor: Inspect text bytes or file paths for LF vs CRLF vs mixed line endings and UTF-8 BOM.
- **`computer.filesystem.directory_index`** (VERIFIED, `local_free`) — Local Directory File Indexer: Build a searchable index of files under a directory filtered by optional substring or extension.
- **`computer.filesystem.file_age_buckets`** (VERIFIED, `local_free`) — Directory File Age Distribution Analyzer: Group files in a directory by modification age (<24h, <7d, <30d, >=30d) with file counts and total bytes.
- **`computer.filesystem.incremental_backup_plan`** (VERIFIED, `local_free`) — Incremental Directory Sync & Backup Planner: Compare source and backup directories without modifying files, listing new, modified, and unchanged items.
- **`computer.filesystem.largest_files_top_n`** (VERIFIED, `local_free`) — Directory Top-N Largest Disk Consumers Profiler: Report the N largest files inside a directory tree with exact byte and MiB sizes cleanly read-only.
- **`computer.filesystem.stale_lockfile_scan`** (VERIFIED, `local_free`) — Read-Only Stale .lock / .pid Lockfile Age Auditor: Scan a directory tree read-only for leftover .lock or .pid files older than max_age_hours without deleting them.
- **`computer.filesystem.symlink_audit`** (VERIFIED, `local_free`) — Directory Symlink & Escape Auditor: Scan a local directory for symbolic links and flag broken targets or links pointing outside the root directory.
- **`computer.filesystem_utilities.duplicate_filename_collision_scan`** (VERIFIED, `local_free`) — Read-Only Cross-Directory Duplicate Basename Scanner: Scan directory tree read-only to identify filenames appearing across multiple folders for flat-bundle collision safety.
- **`computer.filesystem_utilities.empty_zero_tree_prune_dry`** (VERIFIED, `local_free`) — Dry-Run Workspace Cleanup (Empty Dirs + Temp Files) Previewer: Report empty directories and .tmp/.bak files under root_path read-only without mutating disk.
- **`computer.filesystem_utilities.extension_mismatch_magic`** (VERIFIED, `local_free`) — File Magic-Bytes Signature vs Filename Extension Verifier: Read first 16 magic header bytes of a local file read-only to detect PNG/JPEG/PDF/ZIP/WAV extension spoofing.
- **`computer.filesystem_utilities.filename_cross_os_compat_lint`** (VERIFIED, `local_free`) — Windows / macOS / Linux Portable Filename Safety Linter: Validate filenames against Windows NTFS reserved device names, illegal characters, and trailing dots/spaces.
- **`computer.filesystem_utilities.gitignore_untracked_sim`** (VERIFIED, `local_free`) — Gitignore Glob Pattern Path Filter Simulator: Simulate .gitignore exclusion patterns against relative file paths returning kept and ignored path lists.
- **`computer.filesystem_utilities.path_depth_limit_audit`** (VERIFIED, `local_free`) — Read-Only Deeply Nested Directory Depth Auditor: Measure directory tree nesting depth and report paths exceeding max_depth read-only.
- **`computer.filesystem_utilities.symbolic_chmod_octal_convert`** (VERIFIED, `local_free`) — POSIX Octal Mode <-> Symbolic rwxrwxrwx Permission Decoder: Decode a 3-digit POSIX octal file mode ('755', '600') into symbolic rwx strings and world-writable alerts.
- **`computer.filesystem_utilities.temp_artifact_size_summary`** (VERIFIED, `local_free`) — Read-Only Cache & Temporary Artifact Footprint Summary: Sum byte footprints across __pycache__, .tmp, .log, and .bak files inside a workspace read-only without deletion.
- **`computer.fs.extension_histogram`** (VERIFIED, `local_free`) — Directory File Extension & Byte Distribution Analyzer: Aggregate workspace file counts and cumulative byte sizes grouped by lowercase extension cleanly.
- **`computer.fs.hidden_dotfiles_audit`** (VERIFIED, `local_free`) — Workspace Hidden Dotfiles & Config Inventory: Read-only scan of top-level hidden dotfiles and directories inside a target workspace directory.
- **`computer.fs.path_length_windows_audit`** (VERIFIED, `local_free`) — Cross-Platform Path Length & Reserved Filename Auditor: Scan a list of file paths for Windows MAX_PATH (>240 chars) limits and reserved DOS names (CON, PRN, NUL).
- **`computer.fs.zero_byte_empty_scan`** (VERIFIED, `local_free`) — Zero-Byte File & Empty Directory Scanner: Scan a directory tree read-only for 0-byte empty files and empty folders cleanly.
- **`computer.native.rust_fnv_checksum`** (IMPLEMENTED, `local_free`) — Rust Native FNV-1a & Adler-32 Checksum: Execute the compiled zero-dependency Rust binary (omni_native_hash) in a scrubbed sandbox to compute FNV-1a 64-bit and Adler-32 checksums.
- **`computer.net.dns_resolve_check`** (VERIFIED, `local_free`) — Local DNS Resolution & Latency Inspector: Resolve a hostname to IPv4/IPv6 addresses via OS resolver and measure lookup duration.
- **`computer.net.ip_address_classify`** (VERIFIED, `local_free`) — IPv4/IPv6 Address Scope & Reserved Range Classifier: Classify IP addresses into loopback, private RFC1918, link-local, multicast, or globally routable scope.
- **`computer.net.tcp_port_probe`** (VERIFIED, `local_free`) — Localhost & Authorized TCP Socket Readiness Probe: Probe whether a TCP service port is open on loopback/target host cleanly with sub-second timeout.
- **`computer.net.uri_query_sanitize`** (VERIFIED, `local_free`) — Log-Safe URI Sensitive Query Parameter Redactor: Redact sensitive query parameters (token, api_key, sig, secret, password, code) from URLs before logging.
- **`computer.pkg.python_inventory`** (VERIFIED, `local_free`) — Python Environment Package Inventory & Presence Audit: List installed Python packages with versions and audit required package presence in the active interpreter.
- **`computer.process.runtime_snapshot`** (VERIFIED, `local_free`) — Current Interpreter Process & Thread Inspector: Report live Python process PID, executable path, active thread count, and recursion/GC diagnostics.
- **`computer.sys.endianness_wordsize_info`** (VERIFIED, `local_free`) — CPU Byte-Order, Pointer Word-Size & ABI Inspector: Report native CPU byteorder ('little'/'big'), pointer bit width, and platform ABI triple.
- **`computer.sys.locale_encoding_check`** (VERIFIED, `local_free`) — OS Locale, Encoding & Path Separator Diagnostics: Report filesystem encoding, preferred locale encoding, stdout encoding, and OS path separators for portability checks.
- **`computer.sys.mac_address_normalize`** (VERIFIED, `local_free`) — IEEE 802 MAC Address Validator & Format Normalizer: Validate and normalize colon/hyphen/Cisco-dot MAC addresses into canonical colon format and check unicast/multicast bits.
- **`computer.sys.monotonic_clock_probe`** (VERIFIED, `local_free`) — High-Resolution Monotonic & Perf-Counter Timer Diagnostics: Inspect OS monotonic_ns and perf_counter_ns clock resolution and precision characteristics cleanly.
- **`computer.system.checksum_fnv1a_adler`** (VERIFIED, `local_free`) — FNV-1a 64-bit & Adler-32 Pure-Python Checksum: Compute exact 64-bit FNV-1a and Adler-32 checksums in pure Python matching crates/omni_native_hash.
- **`computer.system.cidr_subnet_hosts_calc`** (VERIFIED, `local_free`) — IPv4/IPv6 CIDR Subnet Boundary & Host Capacity Calculator: Compute network address, broadcast/last address, prefix length, and usable host capacity for any IPv4/IPv6 CIDR block.
- **`computer.system.cpu_core_topology_probe`** (VERIFIED, `local_free`) — Local CPU Logical Core Count & Pointer Architecture Probe: Report host logical CPU count, Python pointer width (32/64-bit), machine ISA, and OS release cleanly read-only.
- **`computer.system.disk_usage_tree`** (VERIFIED, `local_free`) — Workspace Disk Usage & Extension Breakdown: Scan a local directory to report total files, total bytes, and top file extensions by storage size.
- **`computer.system.env_path_audit`** (VERIFIED, `local_free`) — PATH Environment Integrity Auditor: Audit system PATH entries for missing directories and duplicate segments without reading secret environment variables.
- **`computer.system.hardware_profile`** (VERIFIED, `local_free`) — Host Hardware & Runtime Profiler: Inspect local OS, CPU architecture, logical core count, Python version, CUDA GPU availability, and disk free space.
- **`computer.system.installed_tools_probe`** (VERIFIED, `local_free`) — Local Toolchain Availability Probe: Probe PATH for installed developer and media binaries (git, python, cargo, rustc, node, docker, ffmpeg).
- **`computer.system.subprocess_sandbox_probe`** (VERIFIED, `local_free`) — Isolated Subprocess Sandbox Probe: Execute a real Python worker inside sandbox/runner.py process isolation to verify scrubbed environment and IPC.
- **`computer.system_inspection.byte_unit_human_format`** (VERIFIED, `local_free`) — Dual IEC Binary (GiB) & SI Decimal (GB) Storage Formatter: Convert raw byte count into exact human-readable IEC (1024) and SI (1000) storage strings cleanly.
- **`computer.system_inspection.cpu_cache_line_pad_calc`** (VERIFIED, `local_free`) — 64-Byte CPU L1 Cache Line Alignment & False-Sharing Pad Solver: Compute stride alignment padding to fit a struct cleanly inside 64B cache lines avoiding multi-core false sharing.
- **`computer.system_inspection.cpu_load_average_saturation`** (VERIFIED, `local_free`) — POSIX 1m/5m/15m Load Average Core Saturation & Trend Classifier: Normalize POSIX 1/5/15-minute load averages by logical CPU cores to classify saturation & workload trend.
- **`computer.system_inspection.env_var_duplicate_path_check`** (VERIFIED, `local_free`) — OS PATH String Duplicate & Empty-Segment Cleaner: Parse a PATH environment string using separator and report duplicates/empty slots alongside deduplicated PATH.
- **`computer.system_inspection.memory_page_align_calc`** (VERIFIED, `local_free`) — Virtual Memory Page Size (4KiB/64KiB/2MiB) Allocation Aligner: Round requested byte allocation cleanly upward to page_bytes alignment reporting slack waste %.
- **`computer.system_inspection.nvme_iops_queue_depth_little`** (VERIFIED, `local_free`) — NVMe Queue-Depth Little's Law IOPS & Latency Calculator: Compute achievable storage IOPS from NVMe queue depth and mean device latency (ms) via Little's Law.
- **`computer.system_inspection.port_range_conflict_check`** (VERIFIED, `local_free`) — Local Service Port Binding Conflict & Privileged Range Auditor: Audit local service port maps detecting duplicate host port collisions and privileged <1024 ports cleanly.
- **`computer.system_inspection.python_venv_site_check`** (VERIFIED, `local_free`) — Python Interpreter & Virtualenv Isolation Inspector: Report active Python version, prefix vs base_prefix virtualenv state, and default stdout/filesystem encoding cleanly.
- **`computer.system_inspection.semver_toolchain_constraint`** (VERIFIED, `local_free`) — Local Binary / Interpreter Version Range Satisfaction Checker: Check whether an installed version string (e.g. '3.12.4') satisfies min_version and exclusive max_version bounds.
- **`computer.system_inspection.ups_battery_runtime_minutes`** (VERIFIED, `local_free`) — Workstation UPS Battery Runtime & Load Percentage Estimator: Estimate battery UPS backup minutes under workstation watt draw accounting for inverter efficiency.
- **`computer.system_inspection.uptime_human_duration`** (VERIFIED, `local_free`) — System Seconds Uptime to Days/Hours/Minutes/Seconds Formatter: Break raw OS/service uptime seconds into exact days, hours, minutes, seconds and ISO display label.
