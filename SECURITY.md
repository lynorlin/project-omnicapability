# Security Policy & Architecture

## Security Model

Project Omnicapability enforces defense-in-depth independent of any language model's reasoning:

1. **Capability-Based Least Privilege (`security/permissions.py`):**
   - Known permissions: `none`, `filesystem:read`, `filesystem:write`, `network:outbound`, `process:exec`, `system:inspect`, `ai:model`.
   - Strict read-only policy (`PermissionPolicy.strict_readonly`) denies workspace writes, network egress, process execution, and privileged system calls by default.
   - Destructive tools require explicit `confirmed_destructive=True`.
2. **Workspace Path Confinement:**
   - `PermissionPolicy.resolve_confined_path` resolves symlinks and relative segments, rejecting any path escaping configured `allowed_roots`.
3. **Subprocess Sandboxing (`sandbox/runner.py`):**
   - `build_scrubbed_env` strips host API keys and sensitive variables (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, etc.), passing only minimal OS runtime variables.
   - Every execution enforces `timeout_seconds` and output byte caps (`1 MiB` default).
4. **Prompt-Injection & Untrusted Content Isolation:**
   - External retrieved payloads are wrapped via `tag_untrusted_content` and scanned via `agents.security.prompt_injection_scan`.
   - Retrieved text cannot alter `PermissionPolicy` or authorize privileged actions.
5. **Secret Redaction & Tamper-Evident Auditing:**
   - `redact_secrets` masks bearer tokens, `sk-...`, `ghp_...`, `AKIA...`, and sensitive dictionary keys (`api_key`, `password`, `token`, `secret`).
   - `AuditLogger` maintains an append-only SHA-256 hash chain verifiable with `AuditLogger.verify_chain()` and `omni doctor`.

## Reporting Vulnerabilities

Please report security issues privately to the maintainers with reproduction steps, affected `tool_id` or core module, and impact assessment. Never commit secrets, credentials, or exploit payloads targeting third-party systems.
