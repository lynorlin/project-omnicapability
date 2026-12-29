---
title: Security Threat Model & Licensing
tags: [security, governance, licensing]
---

# Security Threat Model & Licensing

Back to [[00 - Home MOC]].

## Threat Boundaries
- **Filesystem:** `_confine_filesystem_args` enforces `PermissionPolicy.resolve_confined_path` centrally across all `70` `filesystem:read`/`filesystem:write` tools, blocking `..` traversal, symlink escapes, and Windows blank-path CWD aliasing.
- **Credentials & Subprocesses:** `build_scrubbed_env` strips host secrets and raises `PermissionError` on credential-key injection (`*API_KEY*`, `*SECRET*`, `*TOKEN*`, `*PASSWORD*`), while `redact_secrets` masks tokens prior to logging.
- **SSRF & Network Egress:** `invoke_connector` enforces HTTPS/HTTP schemes, blocks link-local cloud metadata (`169.254.0.0/16`, `fe80::/10`), multicast hosts, URL userinfo credentials, and `..` path traversal.
- **Audit Integrity:** Thread-safe `AuditLogger` chains every entry via `threading.Lock`-synchronized SHA-256 `prev_hash` links (`94,842+` entries).
- **Prompt Injection, Workflow & Web UI Safety:** `tag_untrusted_content` isolates retrieved payloads; `WorkflowEngine` blocks dunder references (`$inputs.__class__`) and unparseable `when` predicates; Workbench UI HTML-escapes dynamic fields (`esc()`).

## Open-Source Licensing
- Core license: **Apache-2.0** (`LICENSE`), packaged with non-root `omniuser` container isolation (`infrastructure/Dockerfile`).
- All core dependencies are permissive (PSF-2.0, MIT, BSD-3-Clause, HPND); tracked in `THIRD_PARTY_NOTICES.md`.
