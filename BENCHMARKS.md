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

| Metric | Phase 11 Pre-Refinement Baseline (WAL) | Refinement Round 1 (PERSIST + Upsert + Thread) | Measured Speedup |
|---|---:|---:|---:|
| 50 sequential validated runtime executions (`math.geometry.polygon_metrics`) | 4,844.21 ms | **243.88 ms** | **19.86x** |
| Average per-execution runtime overhead (incl. schema validation, SQLite telemetry & SHA-256 audit log) | 96.884 ms | **4.878 ms** | **19.86x** |
| Parallel 3-step DAG workflow | 301.01 ms | **53.08 ms** | **5.67x** |

**Measured Improvement:** Replacing WAL-per-connection file-creation/checkpoint overhead in `observability/telemetry.py` (`TelemetryStore` with `PERSIST` journal, `synchronous=OFF`, single SQLite `ON CONFLICT` upsert, cached `_OTEL_TRACER`) and replacing per-call `ThreadPoolExecutor` teardown in `sandbox/runner.py` with `threading.Thread` + `threading.Event` yielded a **19.86x speedup** on sequential validated runtime execution (`4,844.21 ms` -> `243.88 ms`) and **5.67x speedup** on parallel DAG workflows (`301.01 ms` -> `53.08 ms`).

### 3. Live Orchestrator Beam Planning & Maintenance Sweep (`benchmark_orchestrator_and_vectors`)

| Metric | Phase 11 Pre-Refinement (1,104 tools) | Refinement Round 1 (1,104 tools) |
|---|---:|---:|
| Live registered tools audited | 1,104 | **1,104** (1,102 verified countable) |
| 50k fixture bulk ingest | 3,161.45 ms (avg query 26.62 ms, max 32.24 ms) | **3,615.54 ms** (avg query **29.18 ms**, max **30.64 ms**) |
| Average CognitiveOrchestrator beam plan latency (5 cross-domain queries) | 60.26 ms | **56.03 ms** |
| Full Stage G registry maintenance sweep (all 1,104 specs) | 197.70 ms | **222.45 ms** |

### 4. All-Tool Negative Audit Studio (`examples/omni_universal_audit_studio.py`)

| Metric | Phase 11 Pre-Refinement | Refinement Round 1 |
|---|---:|---:|
| Total negative boundary inputs tested across `1,102` tools | 5,488 | **6,083** (`0` leaks) |
| Total sweep duration | 20,025.52 ms | **16,668.31 ms** |
| Static 1,102-tool schema injection vs hybrid `top-5` discovery | ~101,164 vs 356 tokens | **103,707 vs 376 tokens (`99.64%` savings in `71.28 ms`)** |
