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

| Metric | Phase 11 Baseline | Round 1 | Round 2 Latest | Speedup vs Baseline |
|---|---:|---:|---:|---:|
| 50 sequential validated executions (`math.geometry.polygon_metrics`) | 4,844.21 ms | 243.88 ms | **212.92 ms** | **22.75x** |
| Avg per-execution overhead (validation + SQLite telemetry + audit log) | 96.884 ms | 4.878 ms | **4.258 ms** | **22.75x** |
| Parallel 3-step DAG workflow | 301.01 ms | 53.08 ms | **26.02 ms** | **11.57x** |

**Measured Improvements (Round 1 -> Round 2):** Switching `TelemetryStore` (`PERSIST` journal, `synchronous=OFF`, SQLite `ON CONFLICT` upsert, cached `_OTEL_TRACER`) and replacing `ThreadPoolExecutor` teardown in `sandbox/runner.py` cut validated runtime overhead by **22.75x** and 3-step workflow execution by **11.57x**.

### 3. Startup, Vector Scoring, Orchestrator & Maintenance (`benchmark_orchestrator_and_vectors`)

| Metric | Pre-Round-2 Baseline | Round 2 Latest | Speedup |
|---|---:|---:|---:|
| Live registered tools audited | 1,104 | **1,104** (`1,102` verified countable) | — |
| 50k fixture bulk ingest | 3,615.54 ms (avg 29.18 ms) | **2,642.56 ms** (avg **28.41 ms**, max **33.5 ms**) | **1.37x** |
| Warm `OmniClient(auto_sync=True)` startup (`warm_client_startup_ms`) | 3,832.80 ms | **217.47 ms** | **17.62x** |
| 50 full-catalog vector cosine queries (`vector_50_queries_ms`) | 246.14 ms (`4.92 ms`/q) | **37.93 ms** (**`0.759 ms`**/q) | **6.49x** |
| Average CognitiveOrchestrator beam plan latency (5 cross-domain queries) | 60.26 ms | **51.88 ms** | **1.16x** |
| Full Stage G maintenance sweep (all 1,104 specs; includes `7,689` negative cases in R2) | 197.70 ms | **2,834.32 ms** | Expanded coverage |

### 4. All-Tool Negative Audit Studio (`examples/omni_universal_audit_studio.py`)

| Metric | Phase 11 Baseline | Round 1 | Round 2 Latest |
|---|---:|---:|---:|
| Negative boundary inputs tested & blocked across `1,102` tools | 5,488 (`0` leaks) | 6,083 (`0` leaks) | **7,689 (`0` leaks)** |
| Total negative sweep duration | 20,025.52 ms | 16,668.31 ms | **15,921.19 ms** |
| Static 1,102-tool schema injection vs hybrid `top-5` discovery | ~101,164 vs 356 tok | 103,707 vs 376 tok | **103,850 vs 376 tok (`99.64%` in `75.31 ms`)** |
