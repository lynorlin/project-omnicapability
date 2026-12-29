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

| Metric | Phase 11 Baseline | Round 1 | Round 2 | Round 3 | Round 4 | Round 5 Latest | Speedup vs Baseline |
|---|---:|---:|---:|---:|---:|---:|---:|
| 50 sequential validated executions (`math.geometry.polygon_metrics`) | 4,844.21 ms | 243.88 ms | 212.92 ms | 237.78 ms | 207.65 ms | **204.46 ms** | **23.69x** |
| Avg per-execution overhead (validation + SQLite telemetry + audit log) | 96.884 ms | 4.878 ms | 4.258 ms | 4.756 ms | 4.153 ms | **4.089 ms** | **23.69x** |
| Parallel 3-step DAG workflow | 301.01 ms | 53.08 ms | 26.02 ms | 18.12 ms | 25.62 ms | **25.58 ms** | **11.77x** |

### 3. Full 1,103-Tool Positive Profiler, Discovery, Startup & Maintenance

| Metric | Pre-Optimization Baseline | Round 4 | Round 5 Latest | Speedup / Notes |
|---|---:|---:|---:|---|
| All `1,103` live positively executed tools (`tests` profiler) | `p50=5.869 ms`, `p95=11.807 ms` | **`p50=5.742 ms`, `p90=7.953 ms`, `p95=11.095 ms`** | Verified | Full-catalog latency profile |
| `computer.system.hardware_profile` execution latency | 2,686.93 ms | **7.05 ms** | **7.05 ms** | **381.1x speedup** |
| 50k fixture bulk ingest | 3,615.54 ms (avg 29.18 ms) | 2,825.80 ms (avg 12.64 ms) | **2,410.58 ms** (avg **13.43 ms**, max **28.21 ms**) | **2.17x** discovery at 50k scale |
| Warm `OmniClient(auto_sync=True)` startup | 3,832.80 ms | 230.49 ms | **244.11 ms** | **15.70x** speedup |
| 50 full-catalog vector cosine queries | 246.14 ms | 32.11 ms | **33.23 ms** (**`0.665 ms`**/q) | **7.41x** speedup |
| 50 live hybrid `DiscoveryEngine.search` queries | 2,399.38 ms (`47.99 ms`/q) | 434.88 ms (`8.70 ms`/q) | **436.06 ms** (**`8.72 ms`**/q) | **5.50x** speedup |
| Cross-department Discovery accuracy (10-query suite) | — | Recall@5 = 1.0, MRR@5 = 1.0 | **Recall@5 = 1.0, MRR@5 = 1.0** | Top-1 across all 10 queries |
| 20-department execution latency distribution | — | p50 = 0.292 ms, p95 = 0.543 ms | **p50 = 0.347 ms, p95 = 0.499 ms** | Sub-millisecond compute tools |
| Average CognitiveOrchestrator beam plan latency (5 queries) | 60.26 ms | 17.42 ms | **16.65 ms** | **3.62x** speedup |
| Full Stage G maintenance sweep (1,104 specs; `7,689` negative cases) | 197.70 ms | 2,489.91 ms | **2,970.67 ms** | Includes all synthesized probes |

### 4. All-Tool Negative Audit Studio (`examples/omni_universal_audit_studio.py`)

| Metric | Phase 11 Baseline | Round 1 | Round 2 | Round 3 | Round 4 | Round 5 Latest |
|---|---:|---:|---:|---:|---:|---:|
| Negative boundary inputs tested & blocked across `1,102` tools | 5,488 (`0` leaks) | 6,083 (`0` leaks) | 7,689 (`0` leaks) | 7,689 (`0` leaks) | 7,689 (`0` leaks) | **7,689 (`0` leaks)** |
| Total negative sweep duration | 20,025.52 ms | 16,668.31 ms | 15,921.19 ms | 16,300.46 ms | 13,912.47 ms | **13,103.44 ms** |
| Static 1,102-tool schema injection vs hybrid `top-5` discovery | ~101,164 vs 356 tok | 103,707 vs 376 tok | 103,850 vs 376 tok | 103,850 vs 376 tok | 103,850 vs 376 tok | **103,850 vs 376 tok (`99.64%` in `15.08 ms`)** |
