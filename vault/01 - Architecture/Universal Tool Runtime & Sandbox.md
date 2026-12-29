---
title: Universal Tool Runtime & Sandbox
tags: [architecture, runtime, sandbox]
---

# Universal Tool Runtime & Sandbox

Back to [[00 - Home MOC]] | [[18-Layer System Architecture]]

## Execution Lifecycle (`core/runtime/engine.py`)

1. **Registry Lookup:** Resolves `ToolSpec` from `CapabilityRegistry`.
2. **Authorization Gate:** `PermissionPolicy.authorize_tool(spec)` checks `permissions`, `security_classification`, and `side_effects` independently of LLM outputs.
3. **Input Validation & Schema Hardening:** `_harden_input_schema` enforces non-whitespace (`pattern: \S`, `minLength >= 1`) on required non-raw strings, while `assert_valid_schema` checks Draft-7 bounds (`exclusiveMinimum`, `exclusiveMaximum`, `uniqueItems`, `minProperties`, `maxProperties`) and recursively rejects `NaN`/`Inf` floats.
4. **Universal Filesystem Path Confinement (`_confine_filesystem_args`):** Resolves all path strings and path arrays for all `filesystem:read` / `filesystem:write` tools within `active_policy.allowed_roots` before handler execution.
5. **Thread-Safe Idempotency & Bounded Cache:** Mutex-protected `_cache` (capped at `2,048` entries) honors `cache_policy` TTL and `idempotency_key`.
6. **Sandboxed Execution:** Runs callable via `run_callable_with_timeout` (daemon `Thread` + `Event`) or isolated worker via `run_python_worker_subprocess` (`build_scrubbed_env` blocks secret-key `extra_env` overrides, validates `module:attr` regex, enforces UTF-8 byte caps).
7. **Retry Backoff & Output Audit:** Handles transient retries per `retry_policy`, validates outputs recursively against `output_schema` + non-finite guards, writes `PERSIST`-mode `TelemetryStore` `ON CONFLICT` stats (`~4 ms` avg runtime overhead), and appends redacted entries to the mutex-synchronized SHA-256 `AuditLogger`.
