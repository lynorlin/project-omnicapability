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

## Latest Measured Verification Snapshot (Refinement Round 7 — 2026-12-29)

- **Verified Countable Capabilities:** `1,102` across all `20` departments (`>=55` per department; `1,104` total registered incl. `2` unverified).
- **Full Unit & Integration Suite:** `91 / 91` test methods passing (`0` failures, `0` errors) in `88.776s`.
- **Negative Boundary Sweep (`omni_universal_audit_studio.py`):** `7,689` synthesized boundary inputs cleanly blocked across all `1,102` verified tools (`0` leaks) in `15,821.72 ms`.
- **Positive Latency Distribution:** Full-catalog `p50 = 5.742 ms` / `p95 = 11.095 ms` (`1,103` tools); 20-dept representative `p50 = 0.394 ms` / `p95 = 0.586 ms`; `hardware_profile` `7.05 ms` (**381.1x** speedup).
- **Runtime & Discovery Speedups:** 50 sequential runs in `184.72 ms` (**26.22x** vs pre-R1); 50 live hybrid searches in `463.58 ms` (`9.27 ms`/q, `Recall@5 = 1.0`, `MRR@5 = 1.0`); warm SDK startup `234.04 ms`; `audit_chain` valid (`87,056` entries).
