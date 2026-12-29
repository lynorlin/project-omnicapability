# Testing & Verification Contract (`TESTING.md`)

## Verification Requirements

Every countable tool in `MASTER_CAPABILITY_REGISTRY` must satisfy:
1. Valid canonical `ToolSpec` conforming to `registry/schemas/tool_spec.schema.json`.
2. Non-duplicate `capability_fingerprint` validated by `registry/fingerprint.py`.
3. Validated `input_schema` and `output_schema` enforced at runtime by `core/schema.py`.
4. Passing functional tests and negative/invalid-input tests in `tests/`.

## Running the Test Suite

```bash
python -m unittest discover -s tests -v
```

## Running Benchmarks

```bash
python -m benchmarks.run_benchmarks
# or via CLI:
omni benchmark
```

## Test Coverage Areas

- `tests/test_core_infrastructure.py`: Schema validation, duplicate rejection, permission confinement, secret redaction, hash-chain tamper detection, sandbox env scrubbing & timeout, DAG cycle detection, parallel workflows & approval gates, memory isolation, Tool Factory gates, OpenAPI importer, MCP JSON-RPC 2.0 server, FastAPI ASGI endpoints, and Click CLI.
- `tests/test_all_20_departments.py`: Initial baseline functional and error tests across all 20 departments (`software` through `reasoning`).
- `tests/test_phase2_expansion.py` & `tests/test_phase2_batch2.py`: Phase 2 hybrid ranking learning priors, live OpenAPI HTTP connector gating, subprocess worker isolation, Workbench workflow/feedback APIs, and 98 additional multi-department tools.
- `tests/test_phase2_complete.py`: TaskPlanner, ExecutionScheduler, ReviewCoordinator, 64-dim dense vectors, multi-language AST parsers, NetworkX graphs, PyTorch/SciPy/SymPy/Office/XML tools (300 verified milestone).
- `tests/test_phase3_ecosystem.py`: Phase 3 ModelGateway streaming/structured schemas/server probes, CognitiveOrchestrator beam planning & compound workflows, BundleManager, end-to-end `examples/create_release_showcase.py`, and 139 verified tools with negative-input tests.
- `tests/test_phase4_ecosystem.py`: GraphQL SDL connector compiler, Dashboard `/api/bundles`, `/api/plan`, `/api/factory/*` routes, OpenTelemetry instrumentation, and `>=25` verified tools per department across all 20 departments.
- `tests/test_phase5_ecosystem.py`: Workbench UI **Planner & Bundles** / **Factory & QA** panels, live 500+ tool orchestrator & maintenance benchmarks, and `>=28` verified tools per department (`562` total verified countable).
- `tests/test_phase6_ecosystem.py`: Functional and negative-input verification for 80 new algorithmic capabilities (`capabilities/*/tools_phase6.py`) raising every department to `>=32` verified tools (`642` total verified countable).
- `tests/test_phase7_ecosystem.py`: Functional and negative-input verification for 80 new algorithmic capabilities (`capabilities/*/tools_phase7.py`) raising every department to `>=36` verified tools (`722` total verified countable).
- `tests/test_phase8_ecosystem.py`: Functional and negative-input verification for 80 new algorithmic capabilities (`capabilities/*/tools_phase8.py`, `802` total verified countable, `>=40` per dept), security/boundary regression checks, and end-to-end 20-department `examples/omni_universal_audit_studio.py` comparative synthesis (`3,770` negative cases blocked).
- `tests/test_phase9_ecosystem.py`: Functional and negative-input verification for 100 new algorithmic capabilities (`capabilities/*/tools_phase9.py`) raising every department to `>=45` verified tools (`902` total verified countable).
- `tests/test_phase10_ecosystem.py`: Functional and negative-input verification for 100 new algorithmic capabilities (`capabilities/*/tools_phase10.py`) crossing the `1,000+` verified milestone (`1,002` total verified countable, `>=50` per department).
- `tests/test_phase11_ecosystem.py`: Functional and negative-input verification for Draft-7 schema hardening (`core/schema.py` & `factory/pipeline.py`), 100 new algorithmic capabilities (`capabilities/*/tools_phase11.py`, `1,102` total verified countable, `>=55` per department), **Refinement Round 1** security/boundary/dedup guards (`test_round1_refinements_security_dedup_and_guards`), **Refinement Round 2** non-finite float (`NaN`/`Inf`), multi-arg bounds, digest-gated lazy sync, vectorized scoring, CLI error handling, and Workbench XSS escaping checks (`test_round2_refinements_nan_inf_lazy_sync_vector_cli_ui`), **Refinement Round 3** universal runtime filesystem path confinement, batch discovery/telemetry optimization, and MCP `-32602` validation checks (`test_round3_refinements_runtime_confinement_discovery_mcp`), and **Refinement Round 4** workflow DAG hardening, nested `NaN`/`Inf` output guards, and fast GPU probe checks (`test_round4_refinements_workflow_hardening_and_fast_hw_probe`), and **Refinement Round 5** concurrent `AuditLogger` hash-chain thread safety, bounded runtime cache eviction, and FastAPI REST validation & tail-read `/api/audit` checks (`test_round5_refinements_thread_safety_audit_cache_and_fastapi_api`), and **Refinement Round 6** connector SSRF protection, OpenAPI/GraphQL parser hardening, ModelGateway fence parsing, TypeScript SDK surface parity, and file-confined cross-department DAG pipeline checks (`test_round6_refinements_ssrf_connectors_gateway_and_cross_dept_dag`), and **Refinement Round 7** MemoryStore TTL/LIKE hardening, BundleManager missing-package probe fix, ExecutionScheduler locking & cancellation, and CI/packaging parity (`test_round7_refinements_memory_ttl_bundle_scheduler_and_packaging`), and **Refinement Round 8** sandbox credential/UTF-8 truncation hardening, deterministic ReviewCoordinator missing-key guards, CLI malformed YAML/OpenAPI/GraphQL error exit codes, and synced registry JSON/YAML exports (`test_round8_refinements_sandbox_coordinator_cli_and_catalog_sync`), and **Refinement Round 9** `TelemetryStore.prune_traces` bounded trace retention, Dockerfile non-root/healthcheck/bundle copy hardening, and Desktop launcher port validation & readiness polling (`test_round9_refinements_telemetry_prune_docker_and_desktop_wait`), and **Refinement Round 10** universal AI agent connection workflow (`omni connect`, `integrations/mcp/connect.py`, `POST /mcp`, `.mcp.json`, TypeScript MCP methods) and Web Workbench **Connect Agents** tab + UI layout/schema prefill fixes (`test_round10_refinements_agent_connect_workflow_http_mcp_and_ui`).
