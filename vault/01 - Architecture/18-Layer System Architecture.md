---
title: 18-Layer System Architecture
tags: [architecture, layers, core]
---

# 18-Layer System Architecture

Back to [[00 - Home MOC]]. Related: [[Universal Tool Runtime & Sandbox]], [[Hybrid Discovery & Tool Factory]], [[Security Threat Model & Licensing]].

| Layer | Module Path | Responsibility |
|---|---|---|
| 1. Human Interaction | `apps/dashboard/`, `apps/cli/`, `apps/desktop/` | FastAPI XSS-safe workbench, Click `omni` CLI, and `pywebview` desktop launcher |
| 2. Developer SDK | `sdk/client.py`, `sdk/typescript/` | Python `OmniClient` (digest-gated sync) & full TypeScript `OmniHttpClient` |
| 3. Model Gateway | `models/gateway/gateway.py` | Ollama, OpenAI-compatible, Anthropic, Gemini, offline deterministic, cached `nvidia-smi` GPU probe, streaming & structured JSON parsing |
| 4. Cognitive Orchestration | `core/cognition/orchestrator.py`, `core/planning/`, `core/orchestration/` | Complexity classification, beam search planning, `TaskPlanner`, and deterministic `ReviewCoordinator` |
| 5. Capability Discovery | `registry/discovery/engine.py`, `registry/discovery/vectors.py` | SQLite FTS5 BM25 + 64-dim vectorized dense index + cached TF-IDF + full-catalog semantic fallback (`MRR@5 = 1.0`) |
| 6. Universal Tool Registry | `registry/store.py`, `registry/fingerprint.py` | Canonical JSON/YAML specs (`1,102` verified), batched `executemany` ingest, cross-subcategory duplicate rejection |
| 7. Tool Execution Runtime | `core/runtime/engine.py`, `core/schema.py` | Draft-7 JSON Schema + non-finite float validation, `_confine_filesystem_args`, thread-safe bounded cache, retries |
| 8. Integration & Protocol | `integrations/mcp/`, `integrations/openapi/`, `integrations/graphql/` | JSON-RPC 2.0 MCP server (`-32602` validation) & SSRF-hardened OpenAPI/GraphQL compilers |
| 9. Workflow Engine | `workflows/engine.py` | Parallel DAG waves, safe predicate/dunder/depth-checked conditions, `$steps.<id>.status`, checkpoints |
| 10. Memory & Knowledge | `memory/store.py` | Workspace-isolated SQLite memory with safe TTL re-insert, `LIKE` escaping & deduplication |
| 11. Security & Permissions | `security/permissions.py` | Least-privilege checks, path confinement, secret redaction, thread-safe SHA-256 hash chain (`AuditLogger`) |
| 12. Sandboxed Computation | `sandbox/runner.py` | Scrubbed subprocess env blocking credential injection, non-blocking timeouts, UTF-8 byte output caps |
| 13. Resource Management | `core/runtime/`, `core/scheduling/`, `packages/` | CUDA/CPU detection, thread-safe `ExecutionScheduler` priority queue, and lazy `BundleManager` subsets |
| 14. Verification & Testing | `tests/`, `factory/pipeline.py` | `92`-suite regression harness & automated negative-input boundary verification (`7,689` blocked probes) |
| 15. Observability | `observability/telemetry.py` | OpenTelemetry spans, `PERSIST` SQLite `ON CONFLICT` upserts, bulk stats & bounded trace pruning |
| 16. Learning & Optimization | `learning/feedback.py`, `registry/discovery/engine.py` | Bounded `[-0.15, +0.15]` Laplace-smoothed feedback priors & bulk discovery ranking |
| 17. Tool Factory | `factory/pipeline.py` | Controlled Stage A–G taxonomy gap discovery, scaffold, property/negative synthesis, review, maintenance |
| 18. Community Infrastructure | `CONTRIBUTING.md`, `GOVERNANCE.md` | Apache-2.0 governance, taxonomy, contributor guide, and CI/Docker parity |
