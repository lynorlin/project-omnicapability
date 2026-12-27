# Governance Policy

## Mission & Independence

Project Omnicapability is maintained as open-source public digital infrastructure under the Apache License 2.0. No single commercial AI provider, cloud vendor, or proprietary middleware is permitted to become a mandatory dependency of the core runtime or registry.

## Quality & Counting Rules

1. **Strict Counting Rule:** Only tools with `verification_status == "verified"` and `implementation_status in ("verified", "published")` are counted toward the 50,000-capability milestone.
2. **Anti-Inflation Rule:** Trivial aliases, parameter permutations, or empty stubs are rejected at registration time by `registry/fingerprint.py` and during code review.
3. **Cost Transparency:** Every capability must accurately declare one of `local_free`, `free_external`, `external_account_required`, `hardware_intensive`, or `optional_commercial_provider`.
4. **Decision Authority:** Architectural decisions are documented as immutable numbered records in `DECISIONS.md` and mirrored in `vault/04 - Decisions (ADRs)/`.
