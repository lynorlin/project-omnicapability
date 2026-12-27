---
title: Security Threat Model & Licensing
tags: [security, governance, licensing]
---

# Security Threat Model & Licensing

Back to [[00 - Home MOC]].

## Threat Boundaries
- **Filesystem:** `PermissionPolicy.resolve_confined_path` prevents `..` and symlink traversal outside workspace roots.
- **Credentials:** `build_scrubbed_env` strips host secrets from subprocesses; `redact_secrets` masks tokens before logging.
- **Audit Integrity:** `AuditLogger` chains every entry via SHA-256 `prev_hash`.
- **Prompt Injection:** `tag_untrusted_content` + `agents.security.prompt_injection_scan` isolate retrieved text from privilege escalation.

## Open-Source Licensing
- Core license: **Apache-2.0** (`LICENSE`).
- All core dependencies are permissive (PSF-2.0, MIT, BSD-3-Clause, HPND); tracked in `THIRD_PARTY_NOTICES.md`.
