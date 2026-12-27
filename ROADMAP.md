# Project Omnicapability Roadmap (`ROADMAP.md`)

## Phase 0 — Research and Foundation (Complete)
- Inspect environment & toolchain availability.
- Establish Apache-2.0 governance, security model, and ADRs.
- Define 20-department hierarchical taxonomy (50,000 target allocation).
- Define canonical `ToolSpec` JSON Schema & fingerprint deduplication.
- Build full Obsidian knowledge vault (`vault/`).

## Phase 1 — Functional Core (Complete)
- SQLite + FTS5 Master Capability Registry & JSON/YAML export.
- Universal Tool Runtime with schema validation, caching, retries, permissions, and hash-chained audit logs.
- Hybrid Discovery Engine (FTS5 BM25 + n-gram similarity + telemetry ranking).
- `omni` CLI, Python `OmniClient` SDK, JSON-RPC 2.0 MCP stdio server, and FastAPI Web Workbench.
- Deliver >= 100 verified tools spanning all 20 departments.

## Phase 2 — Tool Discovery & Expansion (Foundation Built, Next Target: 1,000 Verified Tools)
- Expand multi-language AST parsers (Tree-sitter bindings for TypeScript, Rust, Go, Luau).
- Expand Tool Factory automated test generation & OpenAPI connector integration test harnesses.
- Add semantic embedding index option (local ONNX / sentence vectors) alongside FTS5+TF-IDF.

## Phase 3 — Intelligence Infrastructure (Foundation Built, Target: 5,000 Verified Tools)
- Expand Model Gateway with streaming, structured output schemas, and local vLLM/llama.cpp adapters.
- Expand Cognitive Orchestrator with multi-branch MCTS/beam plan verification.
- Add optional container/gVisor sandbox runners where Docker is available.

## Phase 4 — Departmental Expansion (Target: 10,000 Verified Tools)
- Deepen specialized tools across Software, AI/ML, Game Dev (Roblox/Godot/Unity/Blender), Web, Science, and Reasoning.

## Phase 5 — Industrial-Scale Tool Factory (Target: 25,000 Verified Tools)
- Automated gap discovery from public specifications, property-based test synthesis, and automated dependency vulnerability triage.

## Phase 6 — Universal Capability Ecosystem (Target: 50,000+ Verified Tools)
- Reach >= 50,000 verified, deduplicated, documented capabilities across all 20 departments with cross-platform CI verification.

## Phase 7 — Continuous Maintenance
- Continuous regression testing, dependency updates, deprecation of obsolete APIs, and expansion into emerging domains.
