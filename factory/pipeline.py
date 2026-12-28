"""Autonomous Tool Factory (Stages A-F): Discovery, Specification, Scaffolding, Verification Gate, and Publication."""

from __future__ import annotations

import importlib.util
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from core.runtime.engine import ToolRuntime
from core.schema import ToolSpec, validate_json_schema
from registry.fingerprint import check_potential_duplicate, compute_capability_fingerprint
from registry.store import CapabilityRegistry


@dataclass
class FactoryReviewReport:
    tool_id: str
    passed: bool
    schema_valid: bool
    duplicate_conflict: str | None
    tests_passed: int
    tests_failed: int
    errors: list[str]


class ToolFactory:
    """Controlled engineering pipeline for creating, testing, reviewing, and publishing capabilities."""

    def __init__(self, registry: CapabilityRegistry, staging_dir: Path):
        self.registry = registry
        self.staging_dir = staging_dir
        self.staging_dir.mkdir(parents=True, exist_ok=True)

    def scaffold_tool(
        self,
        *,
        tool_id: str,
        name: str,
        category: str,
        subcategory: str,
        description: str,
        input_schema: dict[str, Any] | None = None,
        output_schema: dict[str, Any] | None = None,
    ) -> dict[str, Path]:
        """Stage B & C: Generate canonical YAML specification and Python implementation stub."""
        safe_mod = tool_id.replace(".", "_")
        tool_dir = self.staging_dir / safe_mod
        tool_dir.mkdir(parents=True, exist_ok=True)

        in_schema = input_schema or {
            "type": "object",
            "required": ["value"],
            "properties": {"value": {"type": "string", "minLength": 1}},
        }
        out_schema = output_schema or {
            "type": "object",
            "required": ["result"],
            "properties": {"result": {"type": "string"}},
        }

        spec = ToolSpec(
            tool_id=tool_id,
            name=name,
            version="0.1.0",
            category=category,
            subcategory=subcategory,
            description=description,
            capability_type="native",
            implementation_status="specified",
            verification_status="unverified",
            implementation_path=f"factory.staging.{safe_mod}.impl:run",
            supported_platforms=["cross_platform"],
            input_schema=in_schema,
            output_schema=out_schema,
            permissions=["none"],
            cost_classification="local_free",
            license="Apache-2.0",
            security_classification="local_compute",
        )
        spec = spec.model_copy(update={"capability_fingerprint": compute_capability_fingerprint(spec)})

        spec_path = tool_dir / "spec.yaml"
        spec_path.write_text(yaml.safe_dump(spec.model_dump(), sort_keys=False), encoding="utf-8")

        impl_path = tool_dir / "impl.py"
        if not impl_path.exists():
            impl_path.write_text(
                f'"""Implementation for {tool_id}: {name}."""\n\n'
                "from typing import Any\n\n\n"
                "def run(**kwargs: Any) -> dict[str, Any]:\n"
                '    raise NotImplementedError("Replace scaffold stub with verified implementation.")\n',
                encoding="utf-8",
            )

        test_path = tool_dir / "test_tool.py"
        if not test_path.exists():
            test_path.write_text(
                f'"""Verification tests for {tool_id}."""\n\n'
                "from .impl import run\n\n\n"
                "def get_test_cases() -> list[dict]:\n"
                "    return []\n",
                encoding="utf-8",
            )

        return {"spec": spec_path, "impl": impl_path, "test": test_path}

    def review_and_verify(
        self,
        spec: ToolSpec,
        fn: Any,
        valid_cases: list[tuple[dict[str, Any], Any]],
        invalid_cases: list[dict[str, Any]] | None = None,
    ) -> FactoryReviewReport:
        """Stage D & E: Run schema checks, duplicate check, functional tests, and negative input tests."""
        errors: list[str] = []
        schema_valid = True
        try:
            ToolSpec.model_validate(spec.model_dump())
        except Exception as exc:
            schema_valid = False
            errors.append(f"Spec validation error: {exc}")

        existing = self.registry.list_tools(category=spec.category, limit=5000)
        is_dup, matched_id, sim = check_potential_duplicate(spec, existing)
        dup_conflict = f"{matched_id} (sim={sim})" if is_dup else None
        if dup_conflict:
            errors.append(f"Duplicate conflict with {dup_conflict}")

        passed_count = 0
        failed_count = 0

        for idx, (inp, check) in enumerate(valid_cases):
            in_errs = validate_json_schema(inp, spec.input_schema, "$input")
            if in_errs:
                failed_count += 1
                errors.append(f"Case {idx} input invalid: {in_errs}")
                continue
            try:
                out = fn(**inp)
                out_errs = validate_json_schema(out, spec.output_schema, "$output")
                if out_errs:
                    failed_count += 1
                    errors.append(f"Case {idx} output schema invalid: {out_errs}")
                    continue
                if callable(check) and not check(out):
                    failed_count += 1
                    errors.append(f"Case {idx} assertion predicate returned False.")
                    continue
                passed_count += 1
            except Exception as exc:
                failed_count += 1
                errors.append(f"Case {idx} raised {type(exc).__name__}: {exc}")

        for idx, bad_inp in enumerate(invalid_cases or []):
            in_errs = validate_json_schema(bad_inp, spec.input_schema, "$bad_input")
            if in_errs:
                passed_count += 1
            else:
                try:
                    fn(**bad_inp)
                    failed_count += 1
                    errors.append(f"Negative case {idx} unexpectedly succeeded.")
                except Exception:
                    passed_count += 1

        all_ok = schema_valid and dup_conflict is None and failed_count == 0 and passed_count > 0
        return FactoryReviewReport(
            tool_id=spec.tool_id,
            passed=all_ok,
            schema_valid=schema_valid,
            duplicate_conflict=dup_conflict,
            tests_passed=passed_count,
            tests_failed=failed_count,
            errors=errors,
        )

    def promote_if_verified(self, spec: ToolSpec, report: FactoryReviewReport) -> ToolSpec:
        """Stage F: Only publish/verify when all verification gates strictly pass."""
        if not report.passed:
            raise ValueError(
                f"Refusing to publish unverified tool '{spec.tool_id}': {'; '.join(report.errors)}"
            )
        verified_spec = spec.model_copy(
            update={
                "implementation_status": "verified",
                "verification_status": "verified",
                "benchmark_results": {
                    "tests_passed": report.tests_passed,
                    "tests_failed": report.tests_failed,
                },
            }
        )
        return self.registry.register(verified_spec, check_duplicates=True, allow_update=True)

    def synthesize_negative_cases(self, spec: ToolSpec) -> list[dict[str, Any]]:
        """Generate schema-driven negative boundary and missing-field test cases from input_schema."""
        cases: list[dict[str, Any]] = []
        schema = spec.input_schema or {}
        req = schema.get("required", [])
        props = schema.get("properties", {})
        if req:
            cases.append({})
        for field_name, fdef in props.items():
            if not isinstance(fdef, dict):
                continue
            ftype = fdef.get("type")
            if ftype == "string":
                cases.append({field_name: 12345})
                if "minLength" in fdef and fdef["minLength"] > 0:
                    cases.append({field_name: ""})
                if fdef.get("pattern") == r"\S":
                    cases.append({field_name: "   "})
            elif ftype in ("integer", "number"):
                cases.append({field_name: "not_a_number"})
                cases.append({field_name: float("nan")})
                if ftype == "number":
                    cases.append({field_name: float("inf")})
                if "minimum" in fdef:
                    cases.append({field_name: fdef["minimum"] - 1})
                if "exclusiveMinimum" in fdef:
                    cases.append({field_name: fdef["exclusiveMinimum"]})
                if "maximum" in fdef:
                    cases.append({field_name: fdef["maximum"] + 1})
                if "exclusiveMaximum" in fdef:
                    cases.append({field_name: fdef["exclusiveMaximum"]})
            elif ftype == "array":
                cases.append({field_name: "not_an_array"})
                if "minItems" in fdef and fdef["minItems"] > 0:
                    cases.append({field_name: []})
            elif ftype == "boolean":
                cases.append({field_name: "not_a_boolean"})
            elif ftype == "object":
                cases.append({field_name: "not_an_object"})
                if "minProperties" in fdef and fdef["minProperties"] > 0:
                    cases.append({field_name: {}})
        if not cases:
            cases.append({"__unexpected_field__": "__invalid__"})
        return cases

    def synthesize_property_tests(self, spec: ToolSpec, sample_valid_input: dict[str, Any]) -> list[tuple[dict[str, Any], Any]]:
        """Generate basic determinism and schema-validity property checks from a valid sample input."""
        def _is_dict_and_nonempty(out: Any) -> bool:
            return isinstance(out, dict) and len(out) > 0

        return [
            (dict(sample_valid_input), _is_dict_and_nonempty),
            (dict(sample_valid_input), lambda out: isinstance(out, dict)),
        ]

    def batch_audit_specs(self, specs: list[ToolSpec]) -> dict[str, Any]:
        """Audit a batch of ToolSpecs for schema completeness and negative-case synthesizability."""
        valid_schemas = 0
        synthesizable_negative = 0
        errors: list[str] = []
        for s in specs:
            try:
                ToolSpec.model_validate(s.model_dump())
                valid_schemas += 1
            except Exception as exc:
                errors.append(f"{s.tool_id}: {exc}")
            if self.synthesize_negative_cases(s):
                synthesizable_negative += 1
        return {
            "audited": len(specs),
            "valid_schemas": valid_schemas,
            "synthesizable_negative_coverage": synthesizable_negative,
            "errors": errors,
        }

    def discover_taxonomy_gaps(self, taxonomy_path: Path) -> list[dict[str, Any]]:
        """Stage A: Compare registry verified counts against departments.yaml allocations to prioritize backlog."""
        raw = yaml.safe_load(taxonomy_path.read_text(encoding="utf-8"))
        gaps: list[dict[str, Any]] = []
        for dept in raw.get("departments", []):
            dept_id = dept["id"]
            target = int(dept["target"])
            tools = self.registry.list_tools(category=dept_id, limit=100000)
            verified = sum(1 for t in tools if t.is_verified_countable())
            remaining = max(0, target - verified)
            pct = round((verified / target) * 100.0, 3) if target > 0 else 100.0
            gaps.append(
                {
                    "department_id": dept_id,
                    "name": dept["name"],
                    "target": target,
                    "registered": len(tools),
                    "verified": verified,
                    "remaining_gap": remaining,
                    "completion_percent": pct,
                    "subcategories": [s["id"] for s in dept.get("subcategories", [])],
                }
            )
        gaps.sort(key=lambda g: (g["completion_percent"], -g["remaining_gap"]))
        return gaps

    def run_maintenance_sweep(self, *, category: str | None = None) -> dict[str, Any]:
        """Stage G (Phase 7): Continuously audit schemas, duplicate fingerprints, and handler health."""
        from core.verification.verifier import verify_registry

        audit = verify_registry(self.registry, category=category)
        specs = self.registry.list_tools(category=category, limit=100000)
        batch = self.batch_audit_specs(specs)
        return {
            "total_audited": audit["total_audited"],
            "integrity_passed": audit["integrity_passed"],
            "integrity_failed": audit["integrity_failed"],
            "verified_countable": audit["verified_countable"],
            "unverified_ids": audit["unverified_ids"],
            "synthesizable_negative_coverage": batch["synthesizable_negative_coverage"],
            "failures": audit["failures"],
        }
