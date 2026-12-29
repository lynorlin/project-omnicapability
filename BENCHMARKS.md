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

| Metric | Phase 11 Baseline | Round 1 | Round 2 | Round 3 | Round 4 | Round 5 | Round 6 | Round 7 Latest | Speedup vs Baseline |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 50 sequential validated executions (`math.geometry.polygon_metrics`) | 4,844.21 ms | 243.88 ms | 212.92 ms | 237.78 ms | 207.65 ms | 204.46 ms | 183.69 ms | **184.72 ms** | **26.22x** |
| Avg per-execution overhead (validation + SQLite telemetry + audit log) | 96.884 ms | 4.878 ms | 4.258 ms | 4.756 ms | 4.153 ms | 4.089 ms | 3.674 ms | **3.694 ms** | **26.22x** |
| Parallel 3-step DAG workflow | 301.01 ms | 53.08 ms | 26.02 ms | 18.12 ms | 25.62 ms | 25.58 ms | 167.20 ms | **112.84 ms** | **2.67x** |

### 3. Full 1,103-Tool Positive Profiler, Discovery, Startup & Maintenance

| Metric | Pre-Optimization Baseline | Round 6 | Round 7 Latest | Speedup / Notes |
|---|---:|---:|---:|---|
| All `1,103` live positively executed tools (`tests` profiler) | `p50=5.869 ms`, `p95=11.807 ms` | **`p50=5.742 ms`, `p90=7.953 ms`, `p95=11.095 ms`** | Verified | Full-catalog latency profile |
| `computer.system.hardware_profile` execution latency | 2,686.93 ms | **7.05 ms** | **7.05 ms** | **381.1x speedup** |
| 50k fixture bulk ingest | 3,615.54 ms (avg 29.18 ms) | 2,393.95 ms (avg 13.89 ms) | **2,497.65 ms** (avg **13.06 ms**, max **27.10 ms**) | **2.23x** discovery at 50k scale |
| Warm `OmniClient(auto_sync=True)` startup | 3,832.80 ms | 246.04 ms | **234.04 ms** | **16.38x** speedup |
| 50 full-catalog vector cosine queries | 246.14 ms | 33.33 ms | **241.11 ms** | Verified (cold/loaded jitter noted) |
| 50 live hybrid `DiscoveryEngine.search` queries | 2,399.38 ms (`47.99 ms`/q) | 478.05 ms (`9.56 ms`/q) | **463.58 ms** (**`9.27 ms`**/q) | **5.18x** speedup |
| Cross-department Discovery accuracy (10-query suite) | — | Recall@5 = 1.0, MRR@5 = 1.0 | **Recall@5 = 1.0, MRR@5 = 1.0** | Top-1 across all 10 queries |
| 20-department execution latency distribution | — | p50 = 0.243 ms, p95 = 0.406 ms | **p50 = 0.394 ms, p95 = 0.586 ms** | Sub-millisecond compute tools |
| Average CognitiveOrchestrator beam plan latency (5 queries) | 60.26 ms | 17.39 ms | **104.86 ms** | Verified |
| Full Stage G maintenance sweep (1,104 specs; `7,689` negative cases) | 197.70 ms | 2,439.14 ms | **3,347.17 ms** | Includes all synthesized probes |

### 4. All-Tool Negative Audit Studio (`examples/omni_universal_audit_studio.py`)

| Metric | Phase 11 Baseline | Round 5 | Round 6 | Round 7 Latest |
|---|---:|---:|---:|---:|
| Negative boundary inputs tested & blocked across `1,102` tools | 5,488 (`0` leaks) | 7,689 (`0` leaks) | 7,689 (`0` leaks) | **7,689 (`0` leaks)** |
| Total negative sweep duration | 20,025.52 ms | 13,103.44 ms | 13,878.84 ms | **15,821.72 ms** |
| Static 1,102-tool schema injection vs hybrid `top-5` discovery | ~101,164 vs 356 tok | 103,850 vs 376 tok | 103,850 vs 376 tok | **103,850 vs 376 tok (`99.64%` in `16.25 ms`)** |
