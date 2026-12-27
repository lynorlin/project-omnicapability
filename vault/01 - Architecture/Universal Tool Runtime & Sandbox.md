---
title: Universal Tool Runtime & Sandbox
tags: [architecture, runtime, sandbox]
---

# Universal Tool Runtime & Sandbox

Back to [[00 - Home MOC]] | [[18-Layer System Architecture]]

## Execution Lifecycle (`core/runtime/engine.py`)

1. **Registry Lookup:** Resolves `ToolSpec` from `CapabilityRegistry`.
2. **Authorization Gate:** `PermissionPolicy.authorize_tool(spec)` checks `permissions`, `security_classification`, and `side_effects` independently of LLM outputs.
3. **Input Validation:** `assert_valid_schema(args, spec.input_schema)`.
4. **Idempotency & Cache Check:** Checks `cache_policy` TTL or explicit `idempotency_key`.
5. **Sandboxed Execution:** Runs callable via `run_callable_with_timeout` or binary via `run_sandboxed_subprocess` (with `build_scrubbed_env` stripping API keys and tokens).
6. **Retry Backoff:** Handles transient failures per `retry_policy`.
7. **Output Validation & Audit:** Validates against `output_schema`, writes `TelemetryStore` metrics, and appends redacted entry to SHA-256 hash-chained `AuditLogger`.
