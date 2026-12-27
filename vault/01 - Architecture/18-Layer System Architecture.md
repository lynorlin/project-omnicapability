---
title: 18-Layer System Architecture
tags: [architecture, layers, core]
---

# 18-Layer System Architecture

Back to [[00 - Home MOC]]. Related: [[Universal Tool Runtime & Sandbox]], [[Hybrid Discovery & Tool Factory]], [[Security Threat Model & Licensing]].

| Layer | Module Path | Responsibility |
|---|---|---|
| 1. Human Interaction | `apps/dashboard/`, `apps/cli/` | FastAPI editorial web workbench & Click `omni` CLI |
| 2. Developer SDK | `sdk/client.py` | High-level `OmniClient` Python interface |
| 3. Model Gateway | `models/gateway/gateway.py` | Ollama, OpenAI-compatible, Anthropic, Gemini, offline deterministic |
| 4. Cognitive Orchestration | `core/cognition/orchestrator.py` | Complexity classification, dynamic discovery, verification |
| 5. Capability Discovery | `registry/discovery/engine.py` | SQLite FTS5 BM25 + semantic n-gram TF-IDF + telemetry ranking |
| 6. Universal Tool Registry | `registry/store.py`, `registry/fingerprint.py` | Canonical YAML/JSON specs & duplicate rejection |
| 7. Tool Execution Runtime | `core/runtime/engine.py`, `core/schema.py` | JSON Schema validation, caching, retries, idempotency |
| 8. Integration & Protocol | `integrations/mcp/server.py`, `integrations/openapi/` | JSON-RPC 2.0 MCP server & OpenAPI connector compiler |
| 9. Workflow Engine | `workflows/engine.py` | DAG parallel waves, branching, bounded loops, checkpoints |
| 10. Memory & Knowledge | `memory/store.py` | Workspace-isolated SQLite memory with TTL & deduplication |
| 11. Security & Permissions | `security/permissions.py` | Capability checks, path confinement, secret redaction, hash chain |
| 12. Sandboxed Computation | `sandbox/runner.py` | Scrubbed subprocess env, timeouts, output caps |
| 13. Resource Management | `core/runtime/`, `models/gateway/` | CPU/CUDA detection, concurrency & timeout bounds |
| 14. Verification & Testing | `tests/`, `factory/pipeline.py` | Automated functional & negative-input verification gates |
| 15. Observability | `observability/telemetry.py` | Trace spans & per-tool latency/reliability metrics |
| 16. Learning & Optimization | `registry/discovery/engine.py` | Telemetry-weighted discovery ranking |
| 17. Tool Factory | `factory/pipeline.py` | Controlled Stage A–F specification, scaffold, test, review, publish |
| 18. Community Infrastructure | `CONTRIBUTING.md`, `GOVERNANCE.md` | Apache-2.0 governance, taxonomy, contributor guide |
