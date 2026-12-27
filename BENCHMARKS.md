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

**Measured Improvement:** Switching `CapabilityRegistry.bulk_register` from row-by-row SQL execution to batched `executemany` reduced 50,000-entry bulk ingestion from `460,771.42 ms` to `2,359.55 ms` (~195x speedup) while keeping top-10 hybrid discovery near `20 ms`.

### 2. Runtime & Parallel Workflow Execution (`benchmark_runtime_and_workflow`)

| Metric | Measured Value |
|---|---|
| 50 sequential validated runtime executions (`math.geometry.polygon_metrics`) | 6,111.05 ms |
| Average per-execution runtime overhead (incl. schema validation, SQLite telemetry & SHA-256 audit log) | **122.221 ms** |
| Parallel 3-step DAG workflow | **744.33 ms** |

### 3. Live Orchestrator Beam Planning & Maintenance Sweep (`benchmark_orchestrator_and_vectors`)

| Metric | Measured Value |
|---|---|
| Live registered tools audited | **563** |
| 50k fixture bulk ingest (latest run) | **2,157.78 ms** (avg query **20.66 ms**, max **22.82 ms**) |
| Average CognitiveOrchestrator beam plan latency (5 cross-domain queries) | **91.95 ms** |
| Full Stage G registry maintenance sweep (all 563 specs) | **68.42 ms** |
