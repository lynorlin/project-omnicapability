# Project Omnicapability — Version 1.0

**Universal Open-Source Intelligence, Tooling and Execution Infrastructure**

> **Version 1 Public Release — Try It & Report Issues!**  
> This is **Version 1** of Project Omnicapability. It is an actively evolving open-source foundation with **1,102 verified, schema-enforced executable tools** spanning **20 technical & everyday departments** (`>=55` verified capabilities per department), plus full runtime, security, discovery, workflow DAG, MCP, CLI, SDK, Web Workbench, and Obsidian vault infrastructure.  
> **More versions are coming afterward.** We want developers, researchers, gamers, and everyday users to try everything here, stress-test it on your OS and workflows, and tell us what breaks, what feels rough, or what capability should come next via **GitHub Issues** or **Pull Requests** — anything broken or incomplete will be fixed in upcoming releases.

---

## What Problem Does This Solve?

Modern AI assistants, developer extensions, and automation platforms lock basic utilities behind paid SaaS subscriptions, brittle cloud wrappers, or bloated prompts that dump hundreds of schemas into context at once.

**Project Omnicapability** builds the underlying capabilities themselves as modular, local-first, Apache-2.0 open-source infrastructure:

- **Zero Mandatory Subscriptions or Cloud Lock-In:** Deterministic tools run locally on Windows, Linux, and macOS with no API key required. Optional cloud/local LLM routing (`Ollama`, OpenAI-compatible servers, Anthropic, Gemini) is strictly opt-in.
- **No Fake Tools or Inflated Counts:** Every countable capability performs a real, independently identifiable operation guarded by JSON Schema Draft-7 validation and automated positive + negative-input tests. Unverified connectors or platform-blocked binaries (`1,104` total registered vs. `1,102` verified countable) are never counted as verified.
- **Dynamic Hybrid Discovery (Context-Efficient):** Instead of stuffing `1,100+` tool schemas (~`103,850` tokens) into an AI prompt, hybrid SQLite FTS5 BM25 + 64-dim dense vector + learning-prior retrieval loads only the top-$k$ matching schemas (`376` tokens for top-5 — **99.64% token savings** at `~9.56 ms`/query).
- **Security Independently Enforced From LLMs:** Workspace filesystem confinement, capability-based `PermissionPolicy`, SSRF & URL credential/traversal blocking, scrubbed subprocess environments (`build_scrubbed_env`), recursive `NaN`/`Inf` output rejection, secret redaction, and thread-safe SHA-256 hash-chained `AuditLogger` logs run outside model control.

---

## Architecture Overview

Project Omnicapability is organized as a modular monorepo ([ARCHITECTURE.md](ARCHITECTURE.md)):

| Layer / Module | Role | Key Path |
|---|---|---|
| **Registry & Deduplication** | SQLite WAL + FTS5 catalog, 64-dim dense vector index, SHA-256 semantic/structural fingerprinting | [`registry/`](registry/) |
| **Execution Runtime & Schemas** | Draft-7 input/output validation, bounded LRU cache (`2,048`), universal filesystem confinement | [`core/runtime/`](core/runtime/), [`core/schema.py`](core/schema.py) |
| **Security & Sandboxing** | Least-privilege capability permissions, secret redaction, hash-chained audit logs, scrubbed subprocess isolation | [`security/`](security/), [`sandbox/`](sandbox/) |
| **Workflow DAG & Scheduling** | Parallel wave DAG execution, conditional branching, human approval gates, checkpoints, priority cancellation | [`workflows/`](workflows/), [`core/scheduling/`](core/scheduling/) |
| **Cognitive Orchestration & Gateway** | Deterministic task planning, beam scoring, multi-tool `ReviewCoordinator`, hardware-aware local/cloud model routing | [`core/orchestration/`](core/orchestration/), [`models/gateway/`](models/gateway/) |
| **Memory & Operational Learning** | Workspace-isolated semantic/episodic/procedural SQLite memory (with TTL & dedup) + execution success/latency priors | [`memory/`](memory/), [`learning/`](learning/) |
| **Autonomous Tool Factory** | Taxonomy gap discovery, contract specification, scaffolding, synthesized negative/property testing, Stage G sweeps | [`factory/`](factory/) |
| **Protocol Integrations** | MCP JSON-RPC 2.0 stdio server, OpenAPI 3.x compiler & SSRF-hardened executor, GraphQL SDL compiler | [`integrations/`](integrations/) |
| **Human & Developer Surfaces** | `omni` CLI, FastAPI Web Workbench + REST API, Desktop launcher, Python & TypeScript SDKs, 5 modular bundles | [`apps/`](apps/), [`sdk/`](sdk/), [`packages/`](packages/) |
| **Obsidian Knowledge Vault** | Interconnected Markdown knowledge maps, Bases trackers, ADRs, and `.canvas` system diagram | [`vault/`](vault/00%20-%20Home%20MOC.md) |

---

## Verified Tool Coverage Across All 20 Departments (`1,102 / 50,000` Long-Term Goal)

Version 1 establishes a **>=55 verified tool floor in every single department** alongside industrial-scale discovery, orchestration, factory, and CI foundations:

| Department | Long-Term Target | V1 Verified | Example Capabilities Included |
|---|---:|---:|---|
| `software` | 5,000 | 56 | Multi-language AST analysis (Python/JS/TS/Rust/Go/Java/C/C++/Luau), cyclomatic complexity, call/dep graphs, SemVer, diffs |
| `ai_ml` | 4,500 | 56 | Dataset splitting, near-duplicate removal, PII/contamination detection, LoRA/VRAM estimation, IR/ECE metrics |
| `game_development` | 4,000 | 55 | BSP dungeon & heightmap generation, OBJ mesh metrics/LOD/UVs, loot/economy simulation, Roblox Luau & RemoteEvent checks |
| `web_development` | 3,500 | 55 | HTML a11y audit, CSS design tokens, JWT/CORS inspection, SEO JSON-LD & sitemaps, OpenAPI/GraphQL helpers |
| `productivity` | 3,500 | 55 | Timetables, iCal scheduling, 50/30/20 budgets, subscription tracking, packing lists, ATS resume checks |
| `agents` | 3,000 | 55 | Role/permission manifests, goal decomposition, plan ranking, multi-agent consensus, prompt-injection scanning |
| `automation` | 3,000 | 55 | 5-field cron parsing, HMAC webhook verification, DAG topological sort, exponential backoff, batching |
| `data_science` | 2,500 | 55 | CSV profiling, JSON flattening, XML parsing, descriptive stats, outlier detection, A/B Z-tests, OLS regression |
| `research` | 2,500 | 55 | BibTeX/DOI parsing, claim provenance, SM-2 spaced repetition, quizzes, co-occurrence, TF-IDF ranking |
| `design` | 2,500 | 55 | WCAG contrast, color vision deficiency simulation, palettes, SVG composition, Pillow raster quantization |
| `cybersecurity` | 2,000 | 55 | Secret & private-key scanning, Shannon entropy, CycloneDX SBOMs, CSP policies, Merkle trees, STRIDE modeling |
| `devops` | 2,000 | 55 | Dockerfile/Compose/K8s/GitHub Actions linting, SLO error budgets, GFS backup rotation |
| `gaming` | 2,000 | 55 | Frame-time 1% low analysis, CPU/GPU bottleneck estimation, eDPI/deadzone tuning, ping jitter, mod load order |
| `multimedia` | 2,000 | 55 | PCM WAV synthesis, dBFS & silence detection, SRT/VTT subtitle sync, video bitrate & aspect-ratio analysis |
| `business` | 2,000 | 55 | NPV/IRR, loan amortization, break-even, runway, invoicing, EOQ inventory, SaaS LTV/CAC metrics |
| `computer` | 1,500 | 55 | Fast hardware/GPU profiling (`nvidia-smi`), disk tree usage, PATH audit, directory indexing, sync planning |
| `documents` | 1,500 | 55 | Markdown TOC/frontmatter/HTML conversion, multi-hash integrity, duplicate scanning, ZIP & safe batch renaming |
| `mathematics` | 1,500 | 55 | SymPy symbolic calculus/algebra, NumPy linear algebra & FFT, computational geometry, unit conversions, RLC/beams |
| `communication` | 1,000 | 55 | Flesch-Kincaid readability, Unicode script detection, jargon simplification, heading/tabindex audits, action items |
| `reasoning` | 500 | 55 | DPLL SAT solving, BFS/DFS/A* graph search, Bayesian inference, linear/knapsack optimization, CSP/toposort |
| **Total (Catalog)** | **50,000** | **1,102** | **1,103 catalog native tools + 1 unverified CLI demo connector (`.omni`)** |

---

## Quick Start

### 1. Install Locally

Requires Python **3.11+** (tested on Python 3.12 across Windows and Ubuntu).

```bash
git clone https://github.com/lynorlin/project-omnicapability.git
cd project-omnicapability

# Editable install with core runtime dependencies
pip install -e . --no-build-isolation --no-deps

# Optional: install all scientific, vision, document, and audio extras
pip install numpy scipy sympy pillow opencv-python networkx python-pptx xlsxwriter lxml matplotlib fonttools soundfile
```

### 2. Initialize & Run Health Checks

```bash
omni init
omni doctor
omni tools verify
omni factory maintenance
omni bundle list
```

### 3. Discover & Run Tools

```bash
# Hybrid lexical + vector search across all 20 departments
omni search "dpll sat solver"
omni search "roblox luau" --category game_development

# Execute a verified tool directly
omni run design.color.wcag_contrast --input-json '{"foreground":"#111111","background":"#FFFFFF"}'
omni run reasoning.sat.dpll_solve --input-json '{"clauses":[[1,2],[-1,2],[-2]]}'

# Use modular dependency bundles
omni bundle list
```

### 4. Start MCP Server, Web Workbench, or Docker

```bash
# Model Context Protocol (stdio JSON-RPC 2.0) server
omni serve --mcp

# FastAPI Web Workbench (http://127.0.0.1:8420) & HTTP MCP (/mcp)
omni serve --web --port 8420

# Connect Claude Code, Claude Desktop, Antigravity, Cursor, Windsurf, VS Code, or Codex
omni connect list
omni connect install claude-code --portable
omni connect show antigravity --transport http
omni connect verify

# Desktop Workbench launcher
python -m apps.desktop.launcher

# Containerized Web Workbench (non-root omniuser, /api/stats healthcheck)
docker compose -f infrastructure/docker-compose.yml up --build
```

---

## Python & TypeScript SDK Usage

```python
from sdk.client import OmniClient

client = OmniClient(workspace_root=".", auto_sync=True)
matches = client.search("polygon area geometry", limit=5)
result = client.execute(
    "math.geometry.polygon_metrics",
    {"vertices": [[0, 0], [4, 0], [4, 3], [0, 3]]},
)
print(result.output)  # {'area': 12.0, 'perimeter': 14.0, ...}
```

TypeScript clients are provided in [`sdk/typescript/index.ts`](sdk/typescript/index.ts) covering tool search, execution, workflows (including approval gates), planning, feedback, bundles, and audit logs.

---

## Testing & Verified Benchmarks (Version 1)

Run the full automated verification suite, benchmarks, and 20-department negative audit:

```bash
# Run all 93 unit & integration test suites
python -m unittest discover -s tests -v

# Run 50k scaling, runtime, DAG, and orchestrator benchmarks
python -m benchmarks.run_benchmarks

# Run the 20-department all-tool negative boundary audit & comparison studio
python examples/omni_universal_audit_studio.py
```

Measured Version 1 highlights (detailed tables & environment specs in [BENCHMARKS.md](BENCHMARKS.md) and [DEVELOPMENT_STATUS.md](DEVELOPMENT_STATUS.md)):
- **Test Suite:** `94 / 94` test suites passing (`0` failures, `0` errors).
- **Live MCP Agent Handshake (`omni connect verify`):** `connected: true`, `protocol_version: 2024-11-05`, works over both local stdio (`omni serve --mcp` / `.mcp.json`) and HTTP JSON-RPC (`POST /mcp`).
- **Negative Boundary Defense:** `7,689` synthesized invalid/boundary inputs cleanly blocked across all `1,102` verified tools (`0` unexpected successes).
- **50k Discovery Scaling:** `50,000` tool fixtures ingested in `2.65s`; average hybrid discovery query `13.12 ms` at 50k scale (`Recall@5 = 1.0`, `MRR@5 = 1.0` on live cross-department suite).
- **Representative Execution Latency:** `p50 = 0.278 ms`, `p95 = 0.423 ms` across 20-department compute sample; `50` sequential validated executions with SQLite telemetry & SHA-256 audit logging in `256.48 ms` (`18.89x` speedup over baseline).

---

## Known Limitations in Version 1 (Transparent Accounting)

See [KNOWN_LIMITATIONS.md](KNOWN_LIMITATIONS.md) for the complete list:
1. **Scale vs. Long-Term Target:** Version 1 delivers **1,102 verified tools** (`2.204%` of the 50,000 Phase 6 target) on top of the complete 18-layer infrastructure. Future releases will expand genuine verified capabilities systematically without synthetic count inflation.
2. **Optional External Toolchains:** `computer.native.rust_fnv_checksum` (`crates/omni_native_hash`) remains `unverified` on hosts lacking a local Rust linker (`link.exe` / Visual C++ Build Tools on Windows); optional CLI binaries (`docker`, `ffmpeg`, `node`) are only required for workflows invoking them.
3. **OpenAPI Connectors:** Auto-imported specs default to `unverified` until tested against an authorized target environment.
4. **OS-Level Sandboxing:** Local subprocess runs use scrubbed env vars, timeouts, output caps, and workspace confinement; Linux container/seccomp isolation requires Docker/gVisor.

---

## Version 1 Feedback, Bug Reports & Contributing

Because **this is Version 1**, real-world testing from users and contributors is essential. If you encounter:
- A broken tool, confusing schema error, or failing test on your OS/Python version,
- A platform path, encoding, or packaging snag,
- A capability gap you want implemented natively,

please open a GitHub Issue with your OS, Python version, the command you ran (including `omni doctor` output if relevant), and the error trace, or submit a PR following [CONTRIBUTING.md](CONTRIBUTING.md) and [TOOL_DEVELOPMENT_GUIDE.md](TOOL_DEVELOPMENT_GUIDE.md).

---

## Documentation & Obsidian Vault

- [ARCHITECTURE.md](ARCHITECTURE.md) — 18-layer architecture & data flows
- [ROADMAP.md](ROADMAP.md) — Phases 0–7 roadmap toward 50,000+ capabilities
- [DEVELOPMENT_STATUS.md](DEVELOPMENT_STATUS.md) — Latest verified counts & test metrics
- [RESEARCH_INDEX.md](RESEARCH_INDEX.md) — Ecosystem & algorithmic research synthesis
- [DECISIONS.md](DECISIONS.md) — Architectural Decision Records (`ADR-001` through `ADR-025`)
- [SECURITY.md](SECURITY.md) — Security policy, permissions, and audit verification
- [TESTING.md](TESTING.md) — Verification contract & test suite catalog
- [BENCHMARKS.md](BENCHMARKS.md) — Reproducible latency & scaling measurements
- [CHANGELOG.md](CHANGELOG.md) — Release history (`0.13.9` / Refinement Round 9)
- [Obsidian Vault](vault/00%20-%20Home%20MOC.md) — Full Markdown + Bases + `.canvas` architecture graph

## License

Apache License 2.0 — see [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
