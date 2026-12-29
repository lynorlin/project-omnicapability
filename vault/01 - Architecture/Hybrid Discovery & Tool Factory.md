---
title: Hybrid Discovery & Tool Factory
tags: [architecture, discovery, factory]
---

# Hybrid Discovery & Tool Factory

Back to [[00 - Home MOC]] | [[18-Layer System Architecture]]

## Hybrid Discovery (`registry/discovery/engine.py`)

Never floods LLM context with 50,000 schemas (`99.64%` token reduction: `103,850` vs `376` top-5 tokens). Combines:
- **Lexical BM25:** Stopword-filtered SQLite FTS5 (`tools_fts` with `porter unicode61` tokenizer).
- **Vectorized Dense & Sparse Semantics:** Cached character 3-gram + word TF-IDF paired with 64-dim float32 `DenseVectorIndex` matrix multiplication (`0.69 ms` / query) and full-catalog semantic fallback (`8.24 ms`/query, `MRR@5 = 1.0`).
- **Compatibility Filtering:** Platform, max security tier, cost classification, verified-only toggle.
- **Batch Telemetry & Feedback Ranking:** Uses single-query `get_bulk_tool_stats` (`success_runs / total_runs`) and `get_bulk_ranking_priors` (`[-0.15, +0.15]`) instead of N+1 DB lookups.

## Autonomous Tool Factory (`factory/pipeline.py`)

- **Stage A (Discovery):** Identify missing taxonomy families vs 50,000 target.
- **Stage B–C (Spec & Scaffold):** Generate canonical `spec.yaml`, `impl.py`, `test_tool.py` in `factory/staging/`.
- **Stage D–E (Review Gate & Synthesis):** Automatically synthesizes whitespace `"   "`, `""`, `NaN`, `Inf`, type-mismatch, `min/max`/`exclusive*`, `minItems`, and `minProperties` `{}` negative boundary probes (`7,689` blocked probes across `1,102` tools, `0` leaks), paired with cross-subcategory fingerprint deduplication (`registry/fingerprint.py`).
- **Stage F–G (Publication & Maintenance):** `promote_if_verified` refuses unverified promotion; Stage G maintenance audits schema/handler integrity continuously (`0` failures).
