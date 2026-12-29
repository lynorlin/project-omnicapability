# Architectural Decision Records (`DECISIONS.md`)

## ADR-001 — Python 3.12 Core Runtime with Optional Rust Native Acceleration
- **Status:** Accepted
- **Context:** The project must run locally cross-platform without mandatory commercial SDKs or heavy pre-build toolchains.
- **Decision:** Implement the core orchestration, registry, runtime, discovery, CLI, MCP server, and FastAPI workbench in Python 3.12 (`PyYAML`, `Pydantic`, `Click`, `FastAPI`, `Uvicorn`), while supporting compiled native binaries via `sandbox/runner.py` (with `crates/omni_native_hash` as our first Rust crate).
- **Consequences:** Core installs and runs offline in seconds. Native Rust compilation requires an external system linker (`link.exe` on Windows / `ld` on Unix), documented in `KNOWN_LIMITATIONS.md`.

## ADR-002 — SQLite + FTS5 Registry with Canonical Fingerprinting
- **Status:** Accepted
- **Context:** Managing 50,000+ tool specifications requires fast search, low memory overhead, and strict duplicate rejection without loading all definitions into an LLM context.
- **Decision:** Back `CapabilityRegistry` with SQLite WAL + FTS5 BM25 (`tools_fts`), combined with `registry/fingerprint.py` structural + semantic shingle similarity checks.
- **Consequences:** Sub-20ms dynamic discovery over 50,000 entries locally with zero external vector-DB daemon required.

## ADR-003 — Strict Verification Counting Gate
- **Status:** Accepted
- **Context:** Section 2 & Section 4 forbid inflating tool counts with aliases, stubs, or unverified API connectors.
- **Decision:** Only tools with `verification_status == "verified"` and `implementation_status in ("verified", "published")` increment `verified_countable`. OpenAPI-imported connectors and Tool Factory scaffolds remain `unverified` until verified by automated test suites.
- **Consequences:** Registry metrics are 100% auditable and never overstate completion.

## ADR-004 — Least-Privilege Capability Security Independent of LLM Decisions
- **Status:** Accepted
- **Context:** Prompt injection or model hallucination must never bypass filesystem, network, or process boundaries.
- **Decision:** `PermissionPolicy.authorize_tool` and `resolve_confined_path` run deterministically in `ToolRuntime` prior to tool execution, paired with `build_scrubbed_env` and SHA-256 hash-chained `AuditLogger`.
- **Consequences:** Security guarantees hold even under untrusted retrieved inputs.

## ADR-005 — Editorial Utilitarian Workbench UI (Zero AI-Slop)
- **Status:** Accepted
- **Context:** The web workbench must serve real operational data cleanly without decorative templates or mock buttons.
- **Decision:** Build a single-file responsive vanilla HTML/CSS/JS frontend served by FastAPI (`apps/dashboard/`) with warm bone `#FBFBFA` / `#FFFFFF` surfaces, `1px solid #EAEAEA` borders, serif/sans/mono typography, and direct bindings to `/api/stats`, `/api/tools`, `/api/run`, `/api/traces`, `/api/audit`, and `/api/doctor`.
- **Consequences:** Zero Node/npm build requirement and 100% live backend-backed UI.

## ADR-006 — Batched SQLite FTS5 Ingestion & Network-Gated OpenAPI Execution
- **Status:** Accepted
- **Context:** Row-by-row FTS5 updates scaled poorly at 50,000 entries (`460s`), and OpenAPI connectors needed a real HTTP executor without relaxing network security.
- **Decision:** Batch `CapabilityRegistry.bulk_register` via `executemany`, and execute OpenAPI connectors through `integrations/openapi/executor.py` strictly gated by `PermissionPolicy.allow_network` with `tag_untrusted_content` provenance wrapping.
- **Consequences:** 50k bulk ingest drops to `2.36s`, and external API payloads remain isolated as untrusted data.

## ADR-007 — Deterministic Dense Vector Projection & Process-Isolated Execution Mode
- **Status:** Accepted
- **Context:** Hybrid tool discovery needed lightweight semantic vector retrieval without forcing heavy PyTorch/HuggingFace embedding model downloads, and untrusted or resource-bounded Python capabilities needed optional OS-level process isolation.
- **Decision:** Add a 64-dimensional SQLite + NumPy `DenseVectorIndex` (`registry/discovery/vectors.py`) integrated into `DiscoveryEngine`, alongside `run_python_worker_subprocess` (`sandbox/runner.py`) with scrubbed environment variables (`SAFE_ENV_KEYS`) and process-level timeouts.
- **Consequences:** Zero-network hybrid lexical + semantic search runs locally in milliseconds, and high-risk Python tools can execute in isolated worker subprocesses with deterministic cleanup.

## ADR-008 — Phase 3 Intelligence Infrastructure, Bundle Management & Autonomous Showcase Synthesis
- **Status:** Accepted
- **Context:** Scaling toward 1,000–50,000 tools requires unified multi-step orchestration, model hardware-aware routing with structured output validation, modular bundle distribution, automated taxonomy gap/maintenance sweeps, and end-to-end self-hosting verification.
- **Decision:** Integrate `TaskPlanner`, `WorkflowEngine`, and `ReviewCoordinator` inside `CognitiveOrchestrator`; add streaming/structured/fallback execution to `ModelGateway`; add `BundleManager` (`packages/manager.py`); add Stage A gap discovery and Stage G maintenance sweeps to `ToolFactory`; and validate the full 18-layer stack by building `showcase/` via `examples/create_release_showcase.py`.
- **Consequences:** All architectural layers from Phases 0–7 (discovery, runtime, planning, workflows, memory, factory, maintenance, MCP, gateway, CI) operate cohesively on real workloads while maintaining zero fake verified tools (`437` verified / `50,000` long-term roadmap target).

## ADR-009 — GraphQL SDL Connector Compilation, OpenTelemetry Tracing & 500+ Verified Capability Floor
- **Status:** Accepted
- **Context:** Phase 4–7 completeness required GraphQL schema compilation alongside OpenAPI, distributed tracing spans via OpenTelemetry, Workbench API exposure for bundles/planning/factory sweeps, and raising every department to a uniform verified capability floor (>=25 per department).
- **Decision:** Implement `integrations/graphql/importer.py`, integrate `opentelemetry-api` span recording into `TelemetryStore`, expose `/api/bundles`, `/api/plan`, `/api/factory/*` routes, achieve 100% `synthesizable_negative_coverage` in `ToolFactory`, and expand all 20 departments to >=25 verified capabilities (`502` total).
- **Consequences:** Full architectural parity across all protocol layers and >=25 tested tools in every department without relaxing verification or security standards.

## ADR-010 — Workbench Planner/Factory UI Parity & 28-Tool Departmental Baseline (`562` Verified)
- **Status:** Accepted
- **Context:** Backend `/api/bundles`, `/api/plan`, and `/api/factory/*` routes lacked interactive frontend tabs in `apps/dashboard/static/index.html`, and ongoing Phase 2D/3 capability expansion targeted deeper algorithmic coverage across every department.
- **Decision:** Add live **Planner & Bundles** and **Factory & QA** Workbench tabs (scoping tab state strictly to `nav.tabs .tab-btn`), extend `benchmarks/run_benchmarks.py` with live orchestrator & maintenance timing measurements, and expand every department cleanly to >=28 verified tools (`562` total).
- **Consequences:** Full-stack human UI, CLI, and programmatic SDK parity is maintained at 1.124% (`562 / 50,000`) with zero regressions or unverified stubs.

## ADR-011 — Phase 6 Algorithmic Verification Expansion (`642` Verified / `>=32` per Department)
- **Status:** Accepted
- **Context:** Continuing Phase 2D–6 native capability scaling toward 1,000+ verified tools without duplicates or stubs across all 20 taxonomy departments.
- **Decision:** Add 80 genuinely distinct, unit+negative-tested native capabilities (`capabilities/*/tools_phase6.py`), validated against `registry/fingerprint.py`, `core/verification/verifier.py`, and `tests/test_phase6_ecosystem.py`, preserving strict separation from unverified Rust/connector items (`642` verified countable out of `643` registered).
- **Consequences:** Raises the uniform verified floor to `>=32` tools across every department (`1.284%` of 50,000) while keeping 100% negative-input test synthesis coverage.

## ADR-012 — Phase 7 Algorithmic Verification Expansion (`722` Verified / `>=36` per Department)
- **Status:** Accepted
- **Context:** Scaling genuine verified tooling past 700 toward 1,000+ across all 20 taxonomy departments while mapping directly onto `departments.yaml` subcategory IDs.
- **Decision:** Add 80 genuinely distinct, unit+negative-tested native capabilities (`capabilities/*/tools_phase7.py`), validated against `registry/fingerprint.py`, `core/verification/verifier.py`, and `tests/test_phase7_ecosystem.py`, maintaining strict unverified separation (`722` verified countable out of `723` registered).
- **Consequences:** Raises the uniform verified floor to `>=36` tools across every department (`1.444%` of 50,000) with zero semantic duplicates and 100% negative test synthesis coverage.

## ADR-013 — Phase 8 Expansion (`802` Verified / `>=40` per Dept), All-Tool Negative Sweep & Security Hardening
- **Status:** Accepted
- **Context:** End-to-end negative boundary sweeping across all verified tools revealed Windows whitespace path normalization into CWD inside `resolve_confined_path` and directory scanners, plus blank-string edge acceptance in hex/JSONL validators and missing `boolean`/`object`/`minItems` synthesis in `ToolFactory`.
- **Decision:** Expand verified tooling to `802` (`>=40` per department across all 20 departments via `tools_phase8.py`), harden `PermissionPolicy.resolve_confined_path` and boundary validators against whitespace/empty inputs, extend `ToolFactory.synthesize_negative_cases` across `3,770` negative cases, and add `examples/omni_universal_audit_studio.py` for repeatable 20-department capstone comparisons.
- **Consequences:** All `802` verified tools block `3,770 / 3,770` negative boundary checks (`0` leaks), hybrid discovery saves `99.52%` prompt tokens vs static 802-tool schema injection, and uniform coverage reaches `>=40` per department (`1.604%` of 50,000).

## ADR-014 — Phase 9 Hundred-Tool Departmental Expansion (`902` Verified / `>=45` per Dept)
- **Status:** Accepted
- **Context:** Accelerating verified native expansion smoothly toward the `1,000+` verified capability milestone across all 20 departments without duplicates or stub abstractions.
- **Decision:** Implement 100 genuinely distinct, unit+negative-tested native capabilities (`5` per department in `capabilities/*/tools_phase9.py`), validated against `registry/fingerprint.py`, `tests/test_phase9_ecosystem.py`, and the full all-tool negative sweep in `examples/omni_universal_audit_studio.py`.
- **Consequences:** Advances verified countable progress to `902` (`1.804%` of 50,000) with a uniform floor of `>=45` verified tools per department across all 20 departments.

## ADR-015 — Phase 10 Thousand-Tool Milestone (`1,002` Verified / `>=50` per Dept)
- **Status:** Accepted
- **Context:** Completing Phase 2D (`>=1,000` verified countable capabilities) with zero alias inflation, stubbing, or weakened negative-input guarantees across all 20 departments.
- **Decision:** Implement 100 additional native capabilities (`5` per department in `capabilities/*/tools_phase10.py`) backed by unit and negative-input assertions in `tests/test_phase10_ecosystem.py`, verified against `registry/fingerprint.py`, `core/verification/verifier.py`, and the 20-department `examples/omni_universal_audit_studio.py` sweep.
- **Consequences:** Crosses `1,000+` verified countable capabilities (`1,002` verified / `2.004%` of 50,000) with a minimum of `>=50` verified tools in every single department (`0` duplicates, `0` verification failures).

## ADR-016 — Draft-7 Schema Hardening & Phase 11 Expansion (`1,102` Verified / `>=55` per Dept)
- **Status:** Accepted
- **Context:** Manual boundary validation gaps discovered during Phase 10 testing showed `validate_json_schema` lacked `exclusiveMaximum`, `uniqueItems`, `minProperties`, and `maxProperties`, while `ToolFactory.synthesize_negative_cases` omitted `exclusiveMinimum`/`maximum`/`exclusiveMaximum` probes. Simultaneously, ongoing expansion required another 100 distinct non-duplicated capabilities across all 20 departments.
- **Decision:** Harden `core/schema.py` and `factory/pipeline.py` with Draft-7 numeric/collection/property bounds and implement 100 new distinct verified native tools (`capabilities/*/tools_phase11.py`), tested in `tests/test_phase11_ecosystem.py`.
- **Consequences:** Enforces stricter runtime schema boundaries automatically across the whole registry (`1,102` verified countable / `2.204%` of 50,000, uniform department floor `>=55` with `0` duplicates).

## ADR-017 — Refinement Round 1: Telemetry/Runner Latency, Cross-Subcategory Dedup & Input Boundary Hardening
- **Status:** Accepted
- **Context:** Systematic profiling and 1,102-tool boundary audits revealed: (1) per-call WAL `fsync` checkpoints in `TelemetryStore` and `ThreadPoolExecutor` teardown in `run_callable_with_timeout` slowed empty-compute executions to ~`97 ms` each; (2) `check_potential_duplicate` ignored cross-subcategory semantic overlaps within the same department, letting 16 overlapping pairs slip in; (3) `cookie_set_parse` crashed on `;`-only input while 130 required string tools accepted whitespace-only inputs (including direct `Path(dir).resolve()` calls resolving to CWD on Windows) and 30 collection tools accepted `{}`/`[]`.
- **Decision:** Keep the registry frozen at `1,102` verified tools during refinement while: optimizing `TelemetryStore` (`PERSIST + synchronous=OFF + UPSERT`) and `sandbox/runner.py`; hardening `registry/fingerprint.py` across subcategories and replacing all 16 redundant capabilities; hardening direct `Path(...).resolve()` entrypoints, adding `_harden_input_schema` (`pattern: \S`) in `core/runtime/engine.py`, tightening 30 collection schemas, and extending `ToolFactory.synthesize_negative_cases`.
- **Consequences:** Cuts 50-execution runtime from `4,844.21 ms` to `204.41 ms` (`23.70x` speedup), cuts 3-step parallel workflow execution from `301.01 ms` to `19.69 ms` (`15.29x` speedup), reduces whitespace leaks from `130` to `0` (outside explicit raw-byte digest tools), empty-collection leaks from `30` to `0`, unhandled crashes to `0`, and cross-subcategory similarity pairs (`>=0.55`) from `17` to `1`.

## ADR-018 — Refinement Round 2: Non-Finite Numeric Guard, Incremental Digest Sync, Vectorized Matrix Search & CLI/UI Hardening
- **Status:** Accepted
- **Context:** Round 2 diagnostic audits across all `1,102` verified tools surfaced four architectural gaps: (1) `validate_json_schema` allowed `float('nan')` and `float('inf')` on all 472 required numeric fields; (2) `OmniClient(auto_sync=True)` re-imported all 223 capability modules and re-synced SQLite/vectors on every CLI invocation (`3.83s` overhead); (3) `DenseVectorIndex.query_scores` ran per-row `np.dot()` in Python; and (4) `apps/cli/main.py` leaked tracebacks on bad JSON while `apps/dashboard/static/index.html` interpolated tool descriptions unescaped into `innerHTML`.
- **Decision:** Reject non-finite numbers by default in `core/schema.py` and synthesize `NaN`/`Inf`/`{}` probes in `factory/pipeline.py`; cache stat-based code digests in `.omni/.sync_digest.json` while keeping `sync_builtin_tools(force=True)` for `omni init`; vectorize `DenseVectorIndex.query_scores` with NumPy matrix multiplication; tighten multi-arg `minItems`/`minProperties` across verified capabilities; and escape DOM output in `index.html`.
- **Consequences:** Warm `OmniClient` startup drops from `3,832.80 ms` to `217.47 ms` (`17.62x` speedup), 50-query vector scoring drops from `246.14 ms` to `37.93 ms` (`6.49x`), 50-execution runtime stabilizes at `212.92 ms` (`22.75x` vs baseline), and `omni_universal_audit_studio.py` blocks `7,689` negative cases with `0` leaks while all `86` unittest suites pass.

## ADR-019 — Refinement Round 3: Universal Runtime Path Confinement, Batch Discovery Queries & MCP Parameter Validation
- **Status:** Accepted
- **Context:** Auditing all `70` `filesystem:read` / `filesystem:write` verified tools showed that most media/design/office handlers relied on raw `Path(...)` rather than calling `PermissionPolicy.resolve_confined_path`, risking path traversal or relative-path CWD leakage outside `allowed_roots`. Simultaneously, profiling `DiscoveryEngine.search` surfaced N+1 SQLite open/close queries against `TelemetryStore` and `OperationalLearningStore` per candidate plus a `LIMIT 250` fallback that skipped departments later in alphabetical order.
- **Decision:** Enforce `_confine_filesystem_args` centrally in `core/runtime/engine.py` for all `filesystem:*` tools; add batch `get_bulk_tool_stats` and `get_bulk_ranking_priors` queries plus cached doc vectors and full-catalog semantic fallback in `DiscoveryEngine.search`; validate `tools/call` arguments strictly with `-32602` in `OmniMCPServer`; and add 20-department latency (`p50`/`p95`) and `Recall@5`/`MRR@5` tracking to `benchmarks/run_benchmarks.py`.
- **Consequences:** All `70` filesystem tools share unified runtime workspace confinement without duplicating guard boilerplate across handlers; 50 live hybrid searches drop from `2,399.38 ms` to `526.23 ms` (`4.56x` speedup), 50k discovery drops to `11.66 ms` (`2.44x`), beam planning drops to `15.76 ms` (`3.82x`), `Recall@5` & `MRR@5` hit `1.0`, 20-department latency measures `p95 = 0.541 ms`, and `87 / 87` tests pass in `79.465s`.

## ADR-020 — Refinement Round 4: All-1,103-Tool Latency Profiler, 381x Hardware Probe Optimization, Workflow DAG & Nested Output Hardening
- **Status:** Accepted
- **Context:** Running a full-suite positive profiler across all `1,103` executed capabilities showed `computer.system.hardware_profile` took `2,686.93 ms` (cold `import torch` just to detect CUDA), `_eval_condition` in `workflows/engine.py` evaluated `"false"` or unparseable expressions as `True` without rejecting dunder references (`$inputs.__class__`), and untyped `array`/`object` schemas could still transmit nested `NaN`/`Inf` floats past top-level type checks.
- **Decision:** Replace cold PyTorch imports in `detect_hardware_profile` and `hardware_profile` with a cached `nvidia-smi` / loaded-`torch` CUDA probe (`_fast_cuda_probe`); harden `WorkflowEngine` condition parsing, empty DAG validation, depth bounds, and `$steps.<id>.status` references; and add `_find_non_finite_float` inside `assert_valid_schema` for recursive input/output enforcement.
- **Consequences:** `hardware_profile` drops from `2,686.93 ms` to `7.05 ms` (`381.1x` speedup), full-catalog `1,103`-tool latency measures `p50 = 5.742 ms` / `p95 = 11.095 ms`, `88 / 88` tests pass in `78.901s`, and `7,689` negative boundary probes complete in `13,912.47 ms` with `0` leaks.

## ADR-021 — Refinement Round 5: Thread-Safe Hash Chaining, Bounded Cache, FastAPI Validation & Vault Parity
- **Status:** Accepted
- **Context:** Under parallel `WorkflowEngine` execution (`ThreadPoolExecutor`) and multi-request FastAPI traffic, `AuditLogger.record`, `ToolHandlerRegistry`, `ToolRuntime._cache`, and `DenseVectorIndex._mem_cache` lacked mutex locks (`_last_hash` could race and corrupt the hash chain), `ToolRuntime._cache` grew unbounded, `/api/audit` loaded the entire multi-MB `audit.jsonl` into RAM, and Obsidian `vault/` overview notes still reflected earlier milestone snapshots.
- **Decision:** Synchronize `AuditLogger`, `ToolHandlerRegistry`, `ToolRuntime._cache` (bounded to `2,048` entries), and `DenseVectorIndex._mem_cache` with `threading.Lock` plus `5.0s` SQLite busy timeouts; tighten FastAPI request models (`min_length=1`, `ge=-1, le=1`, `approved_steps`) and 64 KB tail-seeking in `/api/audit`; and update Obsidian `vault/` MOC, Verification Matrix, Roadmap, and ADR Index.
- **Consequences:** Concurrent 8-thread `AuditLogger` writes preserve `verify_chain() == (True, 120)` cleanly, `/api/audit` stays constant-time past `71,480` entries, `89 / 89` tests pass in `86.408s`, `runtime_50_executions_ms` hits `204.46 ms` (`23.69x` speedup vs pre-R1), and negative sweep completes `7,689` probes in `13,103.44 ms` (`0` leaks).

## ADR-022 — Refinement Round 6: Connector SSRF Policy, Compiler Edge Cases, Gateway Parsing & TypeScript SDK Parity
- **Status:** Accepted
- **Context:** Inspecting integration & client layers surfaced: (1) `invoke_connector` allowed cloud-metadata `169.254.169.254`, URL credential smuggling (`user:pass@host`), and `..` path traversal; (2) `OpenAPIImporter` skipped `path_item["parameters"]` while `GraphQLImporter` misclassified `Int = 10` arguments as `"object"`; (3) `ModelGateway.generate_structured` failed on bare triple-backtick code fences or raw `JSONDecodeError`; and (4) `sdk/typescript/index.ts` omitted workflow/planner/bundle/feedback/audit REST bindings.
- **Decision:** Add `_validate_target_url` and traversal checks in `integrations/openapi/executor.py`; harden both OpenAPI and GraphQL compilers; add `_extract_json_block` and `SchemaValidationError` normalization in `ModelGateway`; and complete REST bindings in `sdk/typescript/index.ts`.
- **Consequences:** Connector SSRF/credential/traversal vectors are blocked while local loopback testing remains intact, GraphQL/OpenAPI schemas map cleanly, TypeScript SDK covers all Workbench endpoints, and `90 / 90` tests pass (`82.214s`) with `runtime_50_executions_ms` hitting `183.69 ms` (`26.37x` speedup vs baseline) and `dept_p95_ms = 0.406 ms`.

## ADR-023 — Refinement Round 7: MemoryStore TTL/SQL Hardening, Bundle Import Fix, Scheduler Concurrency & CI Parity
- **Status:** Accepted
- **Context:** Inspecting memory, package bundling, scheduling, and CI metadata uncovered: (1) `packages/manager.py` referenced `importlib.util.find_spec` without importing `importlib.util`; (2) `MemoryStore.put` returned ghost `deduplicated: True` IDs for expired TTL entries blocking re-insertion, while `query` treated `%`/`_` in keywords as SQLite wildcards; (3) `ExecutionScheduler` had no lock, duplicate `job_id` check, or cancellation; and (4) `pyproject.toml` (`0.1.0`) and `.github/workflows/ci.yml` trailed local verification gates (`omni factory maintenance`, `omni bundle list`).
- **Decision:** Add `import importlib.util`, harden `MemoryStore` TTL pruning & wildcard escaping with `5.0s` SQLite timeout, add mutex + `cancel()` to `ExecutionScheduler`, bump `pyproject.toml` to `0.13.7`, and align `.github/workflows/ci.yml`.
- **Consequences:** All `91 / 91` tests pass (`88.776s`), `7,689` negative boundary checks pass (`0` leaks), `audit_chain` validates cleanly (`87,056` entries), and CI mirrors local verification gates.

## ADR-024 — Refinement Round 8: Sandbox Secret Guard, Deterministic Consensus, CLI Exit Hygiene & Catalog Export Sync
- **Status:** Accepted
- **Context:** Auditing sandbox subprocess isolation, `ReviewCoordinator`, CLI importers, and serialized registry artifacts showed: (1) `build_scrubbed_env(extra_env)` allowed secret-named keys via caller override and sliced strings by characters instead of UTF-8 byte counts; (2) `ReviewCoordinator.cross_verify` reported `agreed=True` (`1.0`) when `compare_key` was missing (`None == None`) and broke ties via unordered `set()`; (3) CLI `workflow validate`, `openapi import`, and `graphql import` raised unhandled tracebacks on malformed files; and (4) `MASTER_CAPABILITY_REGISTRY.json` / `registry/catalog/*.yaml` pre-dated Round 2–7 schema hardenings.
- **Decision:** Harden `sandbox/runner.py`, fix `ReviewCoordinator`, return structured JSON exit code `2` across remaining CLI importers/validators, and re-export all `1,104` specs to JSON & YAML catalogs.
- **Consequences:** `92 / 92` tests pass (`87.293s`), live 50-query hybrid discovery hits `412.01 ms` (`8.24 ms`/q — `5.82x` speedup), 20-department sample measures `p95 = 0.410 ms`, `audit_chain` validates cleanly (`94,842` entries), and exported JSON/YAML specs match runtime schemas 100%.

## ADR-025 — Refinement Round 9: Non-Root Healthchecked Dockerfile, Telemetry Trace Retention Pruning, Desktop Readiness Probe & Deep Vault Parity
- **Status:** Accepted
- **Context:** Inspecting deployment packaging, long-running observability storage, desktop startup, and Obsidian architecture docs revealed: (1) `infrastructure/Dockerfile` omitted `packages/` and `benchmarks/` and ran as `root` with no `HEALTHCHECK`; (2) `observability/telemetry.py` grew `execution_traces` unboundedly while accepting unrestricted `get_recent_traces(limit)` sizes; (3) `apps/desktop/launcher.py` slept a fixed `0.6s` without validating the port or polling `/api/stats`; and (4) `vault/01 - Architecture/*` and `vault/05 - Security & Governance/*` still lacked Round 1–8 architecture and security refinements.
- **Decision:** Copy `packages/` and `benchmarks/`, switch to non-root `omniuser` (`10001`), and add `/api/stats` `HEALTHCHECK` in `infrastructure/Dockerfile`; implement `TelemetryStore.prune_traces` (preserving `tool_stats`) and `[1, 500]` query bounds; add `_wait_for_workbench` polling and `1..65535` validation in `apps/desktop/launcher.py`; and synchronize Obsidian architecture/security/verification notes.
- **Consequences:** `93 / 93` tests pass (`89.372s`), warm SDK startup hits `251.37 ms` (`15.25x` speedup), parallel 3-step DAG finishes in `23.94 ms` (`12.57x`), 50k discovery averages `13.12 ms` (`2.22x`), 20-department `p50` hits `0.278 ms`, `7,689` negative boundary inputs block with `0` leaks, and `audit_chain` validates cleanly (`102,630` entries).

## ADR-026 — Refinement Round 10: Universal Agent Connection Workflow, HTTP `/mcp` JSON-RPC Endpoint & Workbench UI Polish
- **Status:** Accepted
- **Context:** External AI clients (Claude Code, Claude Desktop, Antigravity, Cursor, Windsurf, VS Code, Codex CLI) lacked a built-in config/merge/verification workflow (`omni connect`) or HTTP JSON-RPC `/mcp` endpoint, and browser review of `apps/dashboard/static/index.html` revealed CSS Grid overflow clipping in **Traces & Audit** and shallow nested-array sample generation in **Tool Marketplace**.
- **Decision:** Add `integrations/mcp/connect.py`, portable repo-root `.mcp.json`, `omni connect` CLI subcommands, FastAPI `POST /mcp` + `/api/connect/*` endpoints, TypeScript SDK bindings, and the Workbench **Connect Agents** tab while fixing `.split-layout > *` `min-width: 0`, `.table-wrap`, clickable department rows, and recursive `sampleForSchemaDef`.
- **Consequences:** `94 / 94` unit & integration tests pass (`192.716s`), live browser review confirms zero console errors and zero horizontal overflow at `1280x800`, and `omni connect verify` passes end-to-end MCP discovery & execution in `1,290.14 ms`.
