# Architecture — Project Omnicapability

Project Omnicapability is structured as modular, layered infrastructure where each subsystem communicates through explicit, versioned interfaces and can be used independently via Python SDK, CLI, REST API, or MCP.

## 18-Layer Architecture Mapping

| # | Architectural Layer | Repository Module | Primary Responsibility |
|---|---|---|---|
| 1 | Human Interaction Layer | `apps/dashboard/`, `apps/cli/` | FastAPI editorial web workbench & `omni` Click CLI |
| 2 | Developer SDK Layer | `sdk/client.py` | Unified `OmniClient` programmatic facade |
| 3 | AI Model Gateway | `models/gateway/gateway.py` | Provider-independent LLM routing (Ollama, OpenAI-compatible, Anthropic, Gemini, deterministic offline) |
| 4 | Cognitive Orchestration | `core/cognition/orchestrator.py` | Complexity classification, dynamic plan synthesis, verification |
| 5 | Capability Discovery | `registry/discovery/engine.py` | Hybrid SQLite FTS5 BM25 + n-gram TF-IDF + telemetry ranking |
| 6 | Universal Tool Registry | `registry/store.py`, `registry/fingerprint.py` | Canonical YAML/JSON specs, SQLite FTS5 storage, duplicate rejection |
| 7 | Tool Execution Runtime | `core/runtime/engine.py`, `core/schema.py` | Schema validation, caching, retries, idempotency, unified `ExecutionResult` |
| 8 | Integration & Protocol | `integrations/mcp/`, `integrations/openapi/` | JSON-RPC 2.0 MCP stdio server & OpenAPI-to-connector compiler |
| 9 | Workflow Engine | `workflows/engine.py` | Typed DAG composition, parallel waves, branching, bounded loops, checkpoints |
| 10 | Memory & Knowledge | `memory/store.py` | Workspace-isolated SQLite memory (working/episodic/semantic/procedural) with TTL |
| 11 | Security & Permissions | `security/permissions.py` | Least-privilege capability checks, path confinement, secret redaction, hash-chained audit |
| 12 | Sandboxed Computation | `sandbox/runner.py` | Scrubbed subprocess env, timeouts, output caps, callable timeout isolation |
| 13 | Resource Management | `core/runtime/`, `models/gateway/` | Hardware profiling (CPU/CUDA), concurrency & timeout limits |
| 14 | Verification & Testing | `tests/`, `factory/pipeline.py` | Automated functional + negative schema verification gates |
| 15 | Observability | `observability/telemetry.py` | Execution trace spans and per-tool reliability/latency telemetry |
| 16 | Learning & Optimization | `registry/discovery/engine.py`, `telemetry.py` | Empirical success-rate feedback into discovery ranking |
| 17 | Tool Factory | `factory/pipeline.py` | Controlled Stage A–F discovery, spec, scaffold, verification, and publication gate |
| 18 | Community Infrastructure | `CONTRIBUTING.md`, `GOVERNANCE.md`, `registry/taxonomy/` | 20-department taxonomy, contribution standards, license & SBOM hygiene |

## Data & Execution Flow

1. **Discovery:** A user or AI agent calls `omni search` or MCP `omni_discover`. `DiscoveryEngine` queries SQLite FTS5 and computes semantic similarity, returning only the top-$k$ matching schemas.
2. **Authorization:** `PermissionPolicy.authorize_tool` evaluates declared `permissions`, `security_classification`, and `side_effects` independently of any model output.
3. **Validation:** `core/schema.py` validates arguments against `input_schema`.
4. **Execution:** `ToolRuntime` executes the handler inside `sandbox/runner.py` with timeout enforcement and optional retry/idempotency caching.
5. **Output & Audit:** Outputs are validated against `output_schema`, latency/success metrics are saved to `TelemetryStore`, and redacted metadata is appended to the SHA-256 hash-chained `AuditLogger`.
