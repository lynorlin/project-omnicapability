"""Automated verification gate auditing registered tools for schema, fingerprint, and import integrity."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from core.runtime.engine import GLOBAL_TOOL_HANDLERS, load_handler_from_path
from core.schema import ToolSpec
from registry.fingerprint import compute_capability_fingerprint
from registry.store import CapabilityRegistry


@dataclass
class ToolVerificationReport:
    tool_id: str
    passed: bool
    countable_verified: bool
    checks: dict[str, bool]
    errors: list[str] = field(default_factory=list)


def verify_registered_tool(spec: ToolSpec, seen_fps: set[str] | None = None) -> ToolVerificationReport:
    """Validate a registered ToolSpec's schema, fingerprint, and implementation resolution."""
    errors: list[str] = []
    checks = {
        "schema_model_valid": False,
        "fingerprint_unique": False,
        "handler_resolvable": False,
        "cost_declared": bool(spec.cost_classification),
    }

    try:
        ToolSpec.model_validate(spec.model_dump())
        checks["schema_model_valid"] = True
    except Exception as exc:
        errors.append(f"Invalid ToolSpec: {exc}")

    fp = compute_capability_fingerprint(spec)
    if seen_fps is not None:
        if fp in seen_fps:
            errors.append(f"Duplicate capability fingerprint detected: {fp[:12]}")
        else:
            seen_fps.add(fp)
            checks["fingerprint_unique"] = True
    else:
        checks["fingerprint_unique"] = True

    if spec.capability_type == "native":
        handler = GLOBAL_TOOL_HANDLERS.get_handler(spec.tool_id)
        if handler is not None:
            checks["handler_resolvable"] = True
        else:
            try:
                load_handler_from_path(spec.implementation_path)
                checks["handler_resolvable"] = True
            except Exception as exc:
                errors.append(f"Unresolvable implementation '{spec.implementation_path}': {exc}")
    else:
        checks["handler_resolvable"] = bool(spec.implementation_path)

    passed = all(checks.values())
    return ToolVerificationReport(
        tool_id=spec.tool_id,
        passed=passed,
        countable_verified=spec.is_verified_countable(),
        checks=checks,
        errors=errors,
    )


def verify_registry(registry: CapabilityRegistry, *, category: str | None = None) -> dict[str, Any]:
    """Audit all tools in the registry (or a single department) and summarize verification health."""
    specs = registry.list_tools(category=category, limit=100000)
    seen_fps: set[str] = set()
    passed_count = 0
    failed_reports: list[dict[str, Any]] = []
    unverified_ids: list[str] = []

    for spec in specs:
        rep = verify_registered_tool(spec, seen_fps=seen_fps)
        if rep.passed:
            passed_count += 1
        else:
            failed_reports.append({"tool_id": rep.tool_id, "errors": rep.errors, "checks": rep.checks})
        if not rep.countable_verified:
            unverified_ids.append(spec.tool_id)

    return {
        "total_audited": len(specs),
        "integrity_passed": passed_count,
        "integrity_failed": len(failed_reports),
        "verified_countable": len(specs) - len(unverified_ids),
        "unverified_ids": unverified_ids,
        "failures": failed_reports,
    }
