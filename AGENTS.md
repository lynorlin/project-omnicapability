# Agent & Contributor Instructions (`AGENTS.md`)

This repository implements **Project Omnicapability**. Any human or AI coding agent working in this repository MUST follow these invariants:

1. **Never Fake Capabilities:** Do not create stub tools that return placeholder/mock data and mark them `verified`.
2. **Respect Verification Gates:** Only mark a tool `implementation_status: "verified"` and `verification_status: "verified"` after passing functional and negative-input tests in `tests/`.
3. **Preserve Security Boundaries:** Never weaken `PermissionPolicy`, path confinement, `build_scrubbed_env`, or `AuditLogger` hash chaining.
4. **Prevent Duplicates:** Always register tools with `check_duplicates=True` so `registry/fingerprint.py` rejects semantic/structural duplicates.
5. **Maintain Obsidian Vault Parity:** When adding departments, ADRs, research notes, or major modules, update `vault/` so the Obsidian knowledge graph remains synchronized with the codebase.
6. **Verify After Edits:** Run `python -m unittest discover -s tests -v` after any code change before updating `DEVELOPMENT_STATUS.md`.
