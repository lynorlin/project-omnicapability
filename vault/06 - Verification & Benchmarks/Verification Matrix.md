---
title: Verification Matrix & Testing Contract
tags: [verification, testing, benchmarks]
---

# Verification Matrix & Testing Contract

Back to [[00 - Home MOC]].

## Contract Requirements
Every verified tool in `MASTER_CAPABILITY_REGISTRY.json` passes:
1. Canonical `ToolSpec` schema validation (`registry/schemas/tool_spec.schema.json`).
2. Fingerprint deduplication (`registry/fingerprint.py`).
3. Runtime `input_schema` and `output_schema` validation (`core/schema.py`).
4. Automated functional and negative-input unit tests (`tests/`).

## Latest Measured Verification Snapshot (Refinement Round 5 — 2026-12-29)

- **Verified Countable Capabilities:** `1,102` across all `20` departments (`>=55` per department; `1,104` total registered incl. `2` unverified).
- **Full Unit & Integration Suite:** `89 / 89` test methods passing (`0` failures, `0` errors) in `86.408s`.
- **Negative Boundary Sweep (`omni_universal_audit_studio.py`):** `7,689` synthesized boundary inputs cleanly blocked across all `1,102` verified tools (`0` leaks) in `13,103.44 ms`.
- **Positive Latency Distribution (`1,103` tools):** `p50 = 5.742 ms`, `p90 = 7.953 ms`, `p95 = 11.095 ms`; `hardware_profile` reduced `381.1x` (`2,686.93 ms` -> `7.05 ms`).
- **Runtime & Discovery Speedups:** 50 sequential runs in `204.46 ms` (**23.69x** vs pre-R1); 50 live hybrid searches in `436.06 ms` (`8.72 ms`/q, `Recall@5 = 1.0`, `MRR@5 = 1.0`); warm SDK startup `244.11 ms`; `audit_chain` valid (`71,480` entries).
