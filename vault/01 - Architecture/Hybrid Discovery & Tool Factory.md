---
title: Hybrid Discovery & Tool Factory
tags: [architecture, discovery, factory]
---

# Hybrid Discovery & Tool Factory

Back to [[00 - Home MOC]] | [[18-Layer System Architecture]]

## Hybrid Discovery (`registry/discovery/engine.py`)

Never floods LLM context with 50,000 schemas. Combines:
- **Lexical BM25:** SQLite FTS5 (`tools_fts` with `porter unicode61` tokenizer).
- **Semantic Similarity:** Character 3-gram + word token TF-IDF cosine similarity.
- **Compatibility Filtering:** Platform, max security tier, cost classification, verified-only toggle.
- **Telemetry Ranking:** Incorporates empirical `success_runs / total_runs` and `local_free` preference.

## Autonomous Tool Factory (`factory/pipeline.py`)

- **Stage A (Discovery):** Identify missing taxonomy families.
- **Stage B–C (Spec & Scaffold):** Generate canonical `spec.yaml`, `impl.py`, `test_tool.py` in `factory/staging/`.
- **Stage D–E (Review Gate):** Run schema validation, duplicate fingerprint check against `CapabilityRegistry`, functional assertions, and negative invalid-input cases.
- **Stage F (Publication Gate):** `promote_if_verified` strictly refuses promotion unless `report.passed == True`.
