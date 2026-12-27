# Project Omnicapability

**Universal Open-Source Intelligence, Tooling and Execution Infrastructure**

Project Omnicapability is a modular, local-first, Apache-2.0 open-source ecosystem designed to research, specify, implement, verify, and execute distinct, real-world software capabilities for humans, developers, and AI agents—without mandatory subscriptions, proprietary runtimes, or fake wrapper inflation.

## Core Principles

- **Free & Self-Hosted Core:** Runs locally on Windows, Linux, and macOS with zero mandatory commercial APIs.
- **No Fake Implementations:** Every countable tool performs a genuine, schema-validated operation backed by automated functional and negative tests.
- **Honest Verification Accounting:** Only tools passing `verification_status == "verified"` and `implementation_status in ("verified", "published")` count toward the long-term 50,000-capability target.
- **Dynamic Capability Discovery:** Hybrid SQLite FTS5 BM25 + semantic n-gram similarity loads only top-$k$ matching tool schemas instead of flooding AI contexts.
- **Security by Default:** Capability-based least-privilege permissions, workspace path confinement, secret redaction, scrubbed subprocess environments, and SHA-256 hash-chained audit logs.

## Quick Start

```bash
# 1. Install locally in editable mode
pip install -e . --no-build-isolation --no-deps

# 2. Initialize local registry & verify environment
omni init
omni doctor

# 3. Search across all 20 departments
omni search "dpll sat solver"
omni search "roblox luau" --category game_development

# 4. Execute a verified tool
omni run design.color.wcag_contrast --input-json '{"foreground":"#111111","background":"#FFFFFF"}'

# 5. Start the MCP stdio server or local Web Workbench
omni serve --mcp
omni serve --web --port 8420
```

## Documentation & Knowledge Map

- [ARCHITECTURE.md](ARCHITECTURE.md) — Modular 18-layer system design and data flows
- [ROADMAP.md](ROADMAP.md) — Phases 0 through 7 toward 50,000+ verified capabilities
- [DEVELOPMENT_STATUS.md](DEVELOPMENT_STATUS.md) — Live verified tool counts and milestone tracking
- [RESEARCH_INDEX.md](RESEARCH_INDEX.md) — Ecosystem & academic research index (Sections 3.1–3.6)
- [SECURITY.md](SECURITY.md) — Threat model, permission model, and sandbox boundaries
- [TESTING.md](TESTING.md) — Verification contract and test execution instructions
- [BENCHMARKS.md](BENCHMARKS.md) — Reproducible latency & 50k scaling benchmarks
- [TOOL_DEVELOPMENT_GUIDE.md](TOOL_DEVELOPMENT_GUIDE.md) — Authoring, testing, and verifying new tools
- [Obsidian Vault](vault/00%20-%20Home%20MOC.md) — Complete interconnected knowledge graph and `.canvas` map

## License

Apache License 2.0 — see [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
