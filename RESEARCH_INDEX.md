# Comprehensive Ecosystem Research Index (`RESEARCH_INDEX.md`)

This document tracks structured research across all mandatory domains (Master Engineering Directive Section 3.1–3.6), recording source ecosystems, core problems solved, open-source implementation strategies, hardware/external constraints, and security implications.

## 3.1 AI Tool & Integration Ecosystems

| Source Ecosystem | Core Capability / Action Pattern | Free Open-Source Strategy | Constraints & Cost Classification |
|---|---|---|---|
| **Zapier / Make / IFTTT** | Trigger-action connectors, webhooks, schedules, branching | `workflows/engine.py` + `capabilities/automation/` (cron, HMAC webhooks, DAG waves) | External SaaS connectors require user accounts (`external_account_required`) |
| **n8n / Activepieces / Pipedream** | Self-hosted visual node workflows, retries, checkpoints | Typed YAML/JSON DAG workflows + checkpointing + retry backoff | Browser UI triggers/OAuth apps require external credentials |
| **Composio / Arcade / Nango / Smithery** | Managed tool auth, OAuth token broker, MCP tool hosting | `integrations/mcp/server.py` + `integrations/openapi/importer.py` | Third-party OAuth still subject to external provider quotas |
| **Apify / Firecrawl / Exa** | Web crawling, structured extraction, semantic search | Local HTML/XML/Markdown parsers + untrusted isolation; optional local Playwright/fetch | Remote web scraping constrained by robots/TOS & network egress |
| **APIs.guru / OpenAPI / MCP Registries** | Machine-readable API catalogs & dynamic tool schemas | `OpenAPIImporter` + `CapabilityRegistry` (SQLite FTS5 + semantic discovery) | Generated connectors stay `unverified` until tested |

## 3.2 AI Development & Agent Frameworks

| Source Ecosystem | Core Capability | Omnicapability Implementation | Constraints |
|---|---|---|---|
| **LangChain / LlamaIndex / Haystack** | Document chunking, RAG retrieval, evaluation metrics | `ai_ml.eval.retrieval_metrics`, `research.summary.extractive_tfidf`, `memory/store.py` | Full embedding models require local weights/GPU (`hardware_intensive`) |
| **LangGraph / CrewAI / AutoGen / OpenHands** | Stateful multi-agent graphs, consensus, sandboxed execution | `workflows/engine.py`, `core/cognition/`, `capabilities/agents/`, `sandbox/runner.py` | Multi-agent loops capped by explicit step/token budgets |
| **LiteLLM / Ollama / llama.cpp / vLLM** | Provider-agnostic model routing & local inference | `models/gateway/gateway.py` (Ollama, OpenAI-compatible, offline deterministic) | Large local weights require RAM/VRAM; cloud APIs require user keys |
| **PyTorch / Transformers / PEFT / TRL / Unsloth / ONNX** | Fine-tuning, LoRA/QLoRA, quantization, hardware sizing | `ai_ml.model.lora_vram_estimate`, `dataset_split`, `contamination_check`, `calibration_ece` | Actual training requires GPU compute |
| **DSPy / PydanticAI / FastMCP** | Typed schemas, structured verification, MCP servers | `core/schema.py` (Pydantic + JSON Schema), `integrations/mcp/server.py` | Strict schema validation enforced at runtime |

## 3.3 Software Engineering Ecosystems

| Source Ecosystem | Core Capability | Omnicapability Implementation | Constraints |
|---|---|---|---|
| **Tree-sitter / LSP / Serena** | Multi-language AST symbols, complexity, unused imports, dep graphs | `capabilities/software/` (Python `ast` native; Tree-sitter planned for multi-lang) | Non-Python AST parsers require grammar bindings |
| **GitHub / GitLab / CI** | Diff analysis, SemVer, changelogs, GHA workflow linting | `software.repo.*`, `software.test.unified_diff`, `devops.cicd.gha_workflow_audit` | Remote PR operations require user git tokens |
| **Cursor / Windsurf / Claude Code / Aider / Cline / Continue** | Repo mapping, semantic code search, safe diff patching | `DiscoveryEngine`, `software.code.*`, `sandbox/runner.py` | Autonomous edits require workspace write authorization |
| **Context7** | Up-to-date library docs & reference grounding | `research.citations.*`, `documents.markdown.*` | Live external doc fetch requires network egress |

## 3.4 Gaming & Game Development Ecosystems

| Source Ecosystem | Core Capability | Omnicapability Implementation | Constraints |
|---|---|---|---|
| **Roblox Studio / Rojo / Creator Store** | Luau static analysis, RemoteEvent validation, UI scale checks | `game.roblox.luau_audit`, `game.roblox.ui_scale_check` | Studio live bridge requires Roblox Studio plugin/MCP |
| **Unity / Unreal / Godot / Blender** | Procedural BSP dungeons, terrain noise, OBJ mesh bounds, easing, economy sim | `game.world.*`, `game.assets.obj_mesh_analyze`, `game.economy.*`, `game.vfx.*` | Heavy 3D rendering requires Blender/engine binaries |
| **PresentMon / Mod Managers** | Frame-time 1% low stats, bottlenecking, mod load-order topo sort | `gaming.perf.*`, `gaming.mods.load_order_resolve`, `gaming.input.*` | Live hardware sensor hooks are OS-specific |

## 3.5 Creative, Productivity & Research Ecosystems

| Source Ecosystem | Core Capability | Omnicapability Implementation | Constraints |
|---|---|---|---|
| **Figma / Canva / Adobe** | WCAG 2.2 contrast, CVD simulation, palettes, SVG optimize, Pillow resize | `capabilities/design/` (Pillow + pure-Python color math) | Proprietary `.fig`/`.psd` cloud formats not directly mirrored |
| **Obsidian / Notion / Office** | Markdown TOC, YAML frontmatter, iCal, budgets, ATS match, invoices | `capabilities/documents/`, `capabilities/productivity/`, `vault/` Obsidian graph | Rich `.docx`/`.pdf` editing requires optional libraries |
| **FFmpeg / Audacity / Subtitles** | Real 16-bit PCM WAV synthesis/dBFS/silence, SRT/VTT sync, video bitrates | `capabilities/multimedia/` (`wave`/`struct` native; FFmpeg probe in `doctor`) | Compressed MP4/H.264 transcoding requires external `ffmpeg` binary |

## 3.6 Open-Source Research & Algorithmic Foundations

- **PyPI / npm / crates.io / arXiv / SymPy / SciPy / NumPy / Z3 / NetworkX:** Real deterministic solvers in `capabilities/mathematics/` and `capabilities/reasoning/` (A*, Dijkstra, DPLL SAT, MRV CSP, 0/1 Knapsack DP, HiGHS Linear Programming, Bayesian update, Pareto frontier).
