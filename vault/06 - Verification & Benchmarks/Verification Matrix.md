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

## Latest Measured Verification Snapshot (Refinement Round 10 — 2026-12-29)

- **Verified Countable Capabilities:** `1,102` across all `20` departments (`>=55` per department; `1,104` total registered incl. `2` unverified; JSON/YAML catalogs synchronized).
- **Full Unit & Integration Suite:** `94 / 94` test methods passing (`0` failures, `0` errors) in `192.716s`.
- **Agent Connection & Browser Verification:** `omni connect verify` passes end-to-end (`2024-11-05`, `1,290.14 ms`); Playwright browser check across all 8 Workbench tabs at `1280x800` reports `0` console errors and `0` horizontal overflow.
- **Negative Boundary Sweep (`omni_universal_audit_studio.py`):** `7,689` synthesized boundary inputs cleanly blocked across all `1,102` verified tools (`0` leaks) in `17,821.06 ms`; `103,850` vs `376` tokens (`99.64%` savings in `16.55 ms`).
- **Positive Latency Distribution:** Full-catalog `p50 = 5.742 ms` / `p95 = 11.095 ms` (`1,103` tools); 20-dept representative `p50 = 0.278 ms` / `p95 = 0.423 ms`; `hardware_profile` `7.05 ms` (**381.1x** speedup).
- **Runtime & Discovery Speedups:** 50 sequential runs in `256.48 ms` (**18.89x** vs pre-R1); parallel 3-step DAG in `23.94 ms` (**12.57x** vs baseline); 50 live hybrid searches in `478.19 ms` (`9.56 ms`/q — **5.02x** speedup, `Recall@5 = 1.0`, `MRR@5 = 1.0`); warm SDK startup `251.37 ms` (**15.25x**); `audit_chain` valid (`102,642` entries).
