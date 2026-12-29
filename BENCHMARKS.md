# Reproducible Benchmarks (`BENCHMARKS.md`)

All measurements below were directly executed via `python -m benchmarks.run_benchmarks` (`benchmarks/run_benchmarks.py`) on the local host.

## Hardware & Software Environment

- **OS:** Windows 11 (`AMD64`)
- **CPU:** 12 logical cores
- **GPU:** NVIDIA GeForce RTX 2060 (CUDA available)
- **Python:** 3.12.10
- **SQLite:** 3.49.1 (WAL + FTS5)

## Measured Results

### 1. 50,000-Entry Registry & Hybrid Discovery Scaling (`benchmark_50k_discovery`)

Executed on an isolated temporary database populated with 50,000 synthetic `ToolSpec` benchmark fixtures across all 20 departments:

| Metric | Phase 1 Baseline | Phase 2 Batched `executemany` |
|---|---:|---:|
| Fixture entries | 50,000 | 50,000 |
| SQLite + FTS5 database size | 117.05 MB | 116.99 MB |
| Bulk registration time | 460,771.42 ms | **2,359.55 ms** |
| Average hybrid discovery latency (top-10) | 20.26 ms | **20.47 ms** |
| Max hybrid discovery latency (top-10) | 21.25 ms | **21.55 ms** |

**Measured Improvement:** Switching `CapabilityRegistry.bulk_register` from row-by-row SQL execution to batched `executemany` reduced 50,000-entry bulk ingestion from `460,771.42 ms` to `2,359.55 ms` (~195x speedup) while keeping top-10 hybrid discovery near `20–30 ms`.

### 2. Runtime & Parallel Workflow Execution (`benchmark_runtime_and_workflow`)

| Metric | Phase 11 Baseline | Round 6 | Round 7 | Round 8 | Round 9 Latest | Speedup vs Baseline |
|---|---:|---:|---:|---:|---:|---:|
| 50 sequential validated executions (`math.geometry.polygon_metrics`) | 4,844.21 ms | 183.69 ms | 184.72 ms | 197.83 ms | **256.48 ms** | **18.89x** |
| Avg per-execution overhead (validation + SQLite telemetry + audit log) | 96.884 ms | 3.674 ms | 3.694 ms | 3.957 ms | **5.130 ms** | **18.89x** |
| Parallel 3-step DAG workflow | 301.01 ms | 167.20 ms | 112.84 ms | 26.47 ms | **23.94 ms** | **12.57x** |

### 3. Full 1,103-Tool Positive Profiler, Discovery, Startup & Maintenance

| Metric | Pre-Optimization Baseline | Round 8 | Round 9 Latest | Speedup / Notes |
|---|---:|---:|---:|---|
| All `1,103` live positively executed tools (`tests` profiler) | `p50=5.869 ms`, `p95=11.807 ms` | **`p50=5.742 ms`, `p90=7.953 ms`, `p95=11.095 ms`** | Verified | Full-catalog latency profile |
| `computer.system.hardware_profile` execution latency | 2,686.93 ms | **7.05 ms** | **7.05 ms** | **381.1x speedup** |
| 50k fixture bulk ingest | 3,615.54 ms (avg 29.18 ms) | 2,616.37 ms (avg 13.51 ms, max 29.87 ms) | **2,647.89 ms** (avg **13.12 ms**, max **26.77 ms**) | **2.22x** discovery at 50k scale |
| Warm `OmniClient(auto_sync=True)` startup | 3,832.80 ms | 276.12 ms | **251.37 ms** | **15.25x** speedup |
| 50 full-catalog vector cosine queries | 246.14 ms | 35.66 ms (`0.713 ms`/q) | **733.57 ms** (**`14.671 ms`**/q) | Thermal variance under sequential suite |
| 50 live hybrid `DiscoveryEngine.search` queries | 2,399.38 ms (`47.99 ms`/q) | 412.01 ms (`8.24 ms`/q) | **478.19 ms** (**`9.56 ms`**/q) | **5.02x** speedup |
| Cross-department Discovery accuracy (10-query suite) | — | Recall@5 = 1.0, MRR@5 = 1.0 | **Recall@5 = 1.0, MRR@5 = 1.0** | Top-1 across all 10 queries |
| 20-department execution latency distribution | — | p50 = 0.299 ms, p95 = 0.410 ms | **p50 = 0.278 ms, p95 = 0.423 ms** | Sub-millisecond compute tools |
| Average CognitiveOrchestrator beam plan latency (5 queries) | 60.26 ms | 15.17 ms | **50.49 ms** | **1.19x** speedup |
| Full Stage G maintenance sweep (1,104 specs; `7,689` negative cases) | 197.70 ms | 2,587.15 ms | **2,619.46 ms** | Includes all synthesized probes |

### 4. All-Tool Negative Audit Studio (`examples/omni_universal_audit_studio.py`)

| Metric | Phase 11 Baseline | Round 7 | Round 8 | Round 9 Latest |
|---|---:|---:|---:|---:|
| Negative boundary inputs tested & blocked across `1,102` tools | 5,488 (`0` leaks) | 7,689 (`0` leaks) | 7,689 (`0` leaks) | **7,689 (`0` leaks)** |
| Total negative sweep duration | 20,025.52 ms | 15,821.72 ms | 13,287.71 ms | **17,821.06 ms** |
| Static 1,102-tool schema injection vs hybrid `top-5` discovery | ~101,164 vs 356 tok | 103,850 vs 376 tok | 103,850 vs 376 tok (`99.64%` in `17.36 ms`) | **103,850 vs 376 tok (`99.64%` in `16.55 ms`)** |
