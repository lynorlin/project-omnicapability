---
title: Architectural Decision Records Index
tags: [adr, decisions]
---

# Architectural Decision Records Index

Back to [[00 - Home MOC]]. Full text in `D:\cckkkkk\DECISIONS.md`.

- **ADR-001:** Python 3.12 core runtime with optional Rust native acceleration (`crates/omni_native_hash`).
- **ADR-002:** SQLite WAL + FTS5 registry with canonical structural/semantic fingerprinting (`registry/fingerprint.py`).
- **ADR-003:** Strict verification counting gate (`verified_countable` excludes unverified/scaffolded/generated connectors).
- **ADR-004:** Least-privilege capability security independent of LLM decisions (`security/permissions.py`).
- **ADR-005:** Editorial utilitarian web workbench with zero AI slop (`apps/dashboard/`).
- **ADR-006:** Batched SQLite FTS5 bulk ingestion (`2.36s` for 50k) & network-gated OpenAPI HTTP executor.
- **ADR-007:** Deterministic 64-dim dense vector index & process-isolated `execution_mode: "subprocess"`.
- **ADR-008:** Phase 3 intelligence orchestration, `BundleManager`, Stage A/G factory automation, and `showcase/` end-to-end synthesis.
- **ADR-009:** GraphQL SDL compiler, OpenTelemetry spans, Dashboard Phase 3 APIs, and >=25 verified floor per department (`502` total).
- **ADR-010:** Workbench Planner/Factory UI tabs, orchestrator/maintenance benchmarks, and >=28 verified floor (`562` total).
- **ADR-011:** Phase 6 native algorithmic expansion raising all 20 departments to >=32 verified tools (`642` total verified countable).
- **ADR-012:** Phase 7 native algorithmic expansion raising all 20 departments to >=36 verified tools (`722` total verified countable).
- **ADR-013:** Phase 8 expansion (`802` verified / `>=40` per dept), 3,770-case all-tool negative sweep, whitespace/path hardening, and 20-department comparative studio.
- **ADR-014:** Phase 9 hundred-tool native expansion raising all 20 departments to >=45 verified tools (`902` total verified countable).
- **ADR-015:** Phase 10 thousand-tool milestone adding 100 native tools (`1,002` total verified countable, `>=50` per department).
- **ADR-016:** Draft-7 schema hardening and Phase 11 hundred-tool expansion (`1,102` total verified countable, `>=55` per department).
- **ADR-017:** Refinement Round 1 — 23.7x runtime/telemetry speedup, cross-subcategory dedup (16 replaced), and zero-leak blank/empty boundary hardening.
- **ADR-018:** Refinement Round 2 — Non-finite `NaN`/`Inf` schema guard, `17.62x` incremental SDK startup, `6.49x` vectorized vector scoring, `7,689`-case negative sweep, and CLI/UI hardening.
- **ADR-019:** Refinement Round 3 — Universal runtime confinement across 70 `filesystem:*` tools, `4.56x` batch discovery / `11.66 ms` 50k latency, `MRR@5 = 1.0`, `p95 = 0.541 ms`, and MCP `-32602` validation.
- **ADR-020:** Refinement Round 4 — Full `1,103`-tool latency profile (`p50=5.742 ms`, `p95=11.095 ms`), `381x` hardware probe speedup (`7.05 ms`), hardened Workflow DAG syntax/dunder checks, and recursive `NaN`/`Inf` output guards.
- **ADR-021:** Refinement Round 5 — Thread-safe `AuditLogger` SHA-256 chaining, bounded runtime cache, FastAPI REST validation + 64 KB audit tail-read, and full Obsidian `vault/` parity.
- **ADR-022:** Refinement Round 6 — Connector SSRF/traversal protection, OpenAPI/GraphQL parser hardening, Gateway code-fence JSON parsing, TypeScript SDK parity, and `90/90` tests (`26.37x` runtime speedup).
- **ADR-023:** Refinement Round 7 — `BundleManager` `importlib.util` fix, `MemoryStore` TTL/wildcard hardening, `ExecutionScheduler` locking/cancellation, and CI/`pyproject.toml` `0.13.7` parity (`91/91` tests).
- **ADR-024:** Refinement Round 8 — Sandbox secret/UTF-8 hardening, deterministic `ReviewCoordinator`, CLI structured exit codes, synced JSON/YAML catalogs, and `5.82x` live discovery speedup (`92/92` tests).
- **ADR-025:** Refinement Round 9 — Non-root healthchecked Dockerfile, `TelemetryStore.prune_traces`, Desktop `/api/stats` readiness probe, and deep Obsidian architecture parity (`93/93` tests).
- **ADR-026:** Refinement Round 10 — Universal AI agent connection workflow (`omni connect`, `.mcp.json`, HTTP `POST /mcp`), TypeScript SDK parity, and Web Workbench **Connect Agents** tab + UI overflow/schema fixes (`94/94` tests).
