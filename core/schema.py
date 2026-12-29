"""Canonical tool specification models and JSON Schema validation."""

from __future__ import annotations

import math
import re
from typing import Any, Literal

from pydantic import BaseModel, Field

CostClassification = Literal[
    "local_free",
    "free_external",
    "external_account_required",
    "hardware_intensive",
    "optional_commercial_provider",
]

ImplementationStatus = Literal[
    "discovered",
    "researched",
    "specified",
    "in_development",
    "implemented",
    "unit_tested",
    "integration_tested",
    "security_reviewed",
    "benchmark_tested",
    "verified",
    "published",
    "deprecated",
    "broken",
]

VerificationStatus = Literal["unverified", "partial", "verified", "failed"]
CapabilityType = Literal["native", "connector", "composite"]
SecurityClassification = Literal[
    "safe_read_only",
    "local_compute",
    "workspace_write",
    "network_egress",
    "system_privileged",
]


class ToolSpec(BaseModel):
    """Machine-readable tool specification aligned with Master Directive Section 4."""

    tool_id: str = Field(..., pattern=r"^[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*){1,4}$")
    name: str = Field(..., min_length=2)
    version: str = Field(default="1.0.0", pattern=r"^\d+\.\d+\.\d+$")
    category: str = Field(..., min_length=2)
    subcategory: str = Field(..., min_length=2)
    description: str = Field(..., min_length=10)
    capability_type: CapabilityType = "native"
    implementation_status: ImplementationStatus = "specified"
    verification_status: VerificationStatus = "unverified"
    source_references: list[str] = Field(default_factory=list)
    implementation_path: str = ""
    supported_platforms: list[str] = Field(default_factory=lambda: ["cross_platform"])
    input_schema: dict[str, Any] = Field(default_factory=lambda: {"type": "object", "properties": {}})
    output_schema: dict[str, Any] = Field(default_factory=lambda: {"type": "object", "properties": {}})
    dependencies: list[str] = Field(default_factory=list)
    hardware_requirements: dict[str, Any] = Field(default_factory=dict)
    network_requirements: dict[str, Any] = Field(default_factory=lambda: {"requires_network": False})
    authentication_requirements: dict[str, Any] = Field(default_factory=lambda: {"required": False})
    permissions: list[str] = Field(default_factory=lambda: ["none"])
    side_effects: list[str] = Field(default_factory=list)
    cost_classification: CostClassification = "local_free"
    license: str = "Apache-2.0"
    security_classification: SecurityClassification = "local_compute"
    execution_mode: Literal["in_process", "subprocess"] = "in_process"
    timeout_seconds: int = Field(default=30, ge=1, le=3600)
    retry_policy: dict[str, Any] = Field(default_factory=lambda: {"max_retries": 0, "backoff_seconds": 0.5})
    cache_policy: dict[str, Any] = Field(default_factory=lambda: {"cacheable": False, "ttl_seconds": 0})
    concurrency_policy: dict[str, Any] = Field(default_factory=lambda: {"max_concurrent": 8, "thread_safe": True})
    test_cases: list[dict[str, Any]] = Field(default_factory=list)
    benchmark_results: dict[str, Any] = Field(default_factory=dict)
    known_limitations: list[str] = Field(default_factory=list)
    maintainer: str = "omnicapability-core"
    documentation_path: str = ""
    capability_fingerprint: str = ""

    def is_verified_countable(self) -> bool:
        """Only tools meeting published verification criteria count toward the 50,000 objective."""
        return (
            self.verification_status == "verified"
            and self.implementation_status in ("verified", "published")
        )


class SchemaValidationError(ValueError):
    """Raised when input or output data violates a tool's JSON Schema."""

    def __init__(self, errors: list[str]):
        self.errors = errors
        super().__init__("; ".join(errors))


def _check_type(value: Any, expected: str) -> bool:
    if expected == "string":
        return isinstance(value, str)
    if expected == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if expected == "boolean":
        return isinstance(value, bool)
    if expected == "array":
        return isinstance(value, list)
    if expected == "object":
        return isinstance(value, dict)
    if expected == "null":
        return value is None
    return True


def validate_json_schema(data: Any, schema: dict[str, Any], path: str = "$") -> list[str]:
    """Validate Python data against a JSON Schema subset deterministically without external deps."""
    errors: list[str] = []
    if not schema:
        return errors

    if "anyOf" in schema:
        if not any(len(validate_json_schema(data, sub, path)) == 0 for sub in schema["anyOf"]):
            errors.append(f"{path}: value does not match any allowed schema in anyOf")
        return errors

    if "oneOf" in schema:
        matches = sum(1 for sub in schema["oneOf"] if len(validate_json_schema(data, sub, path)) == 0)
        if matches != 1:
            errors.append(f"{path}: value must match exactly one schema in oneOf (matched {matches})")
        return errors

    expected_type = schema.get("type")
    if expected_type is not None:
        if isinstance(expected_type, list):
            if not any(_check_type(data, t) for t in expected_type):
                errors.append(f"{path}: expected one of {expected_type}, got {type(data).__name__}")
                return errors
        elif not _check_type(data, expected_type):
            errors.append(f"{path}: expected {expected_type}, got {type(data).__name__}")
            return errors

    if "enum" in schema and data not in schema["enum"]:
        errors.append(f"{path}: value {data!r} not in enum {schema['enum']}")

    if isinstance(data, str):
        if "minLength" in schema and len(data) < schema["minLength"]:
            errors.append(f"{path}: string length {len(data)} < minLength {schema['minLength']}")
        if "maxLength" in schema and len(data) > schema["maxLength"]:
            errors.append(f"{path}: string length {len(data)} > maxLength {schema['maxLength']}")
        if "pattern" in schema and not re.search(schema["pattern"], data):
            errors.append(f"{path}: string does not match pattern {schema['pattern']!r}")

    if isinstance(data, (int, float)) and not isinstance(data, bool):
        if not math.isfinite(data) and not schema.get("allow_non_finite", False):
            errors.append(f"{path}: non-finite number {data!r} is not allowed")
            return errors
        if "minimum" in schema and data < schema["minimum"]:
            errors.append(f"{path}: {data} < minimum {schema['minimum']}")
        if "maximum" in schema and data > schema["maximum"]:
            errors.append(f"{path}: {data} > maximum {schema['maximum']}")
        if "exclusiveMinimum" in schema and data <= schema["exclusiveMinimum"]:
            errors.append(f"{path}: {data} <= exclusiveMinimum {schema['exclusiveMinimum']}")
        if "exclusiveMaximum" in schema and data >= schema["exclusiveMaximum"]:
            errors.append(f"{path}: {data} >= exclusiveMaximum {schema['exclusiveMaximum']}")

    if isinstance(data, list):
        if "minItems" in schema and len(data) < schema["minItems"]:
            errors.append(f"{path}: array length {len(data)} < minItems {schema['minItems']}")
        if "maxItems" in schema and len(data) > schema["maxItems"]:
            errors.append(f"{path}: array length {len(data)} > maxItems {schema['maxItems']}")
        if schema.get("uniqueItems"):
            seen_serialized: set[str] = set()
            for item in data:
                sig = repr(item)
                if sig in seen_serialized:
                    errors.append(f"{path}: duplicate item in uniqueItems array")
                    break
                seen_serialized.add(sig)
        item_schema = schema.get("items")
        if isinstance(item_schema, dict):
            for idx, item in enumerate(data):
                errors.extend(validate_json_schema(item, item_schema, f"{path}[{idx}]"))

    if isinstance(data, dict):
        if "minProperties" in schema and len(data) < schema["minProperties"]:
            errors.append(f"{path}: object properties {len(data)} < minProperties {schema['minProperties']}")
        if "maxProperties" in schema and len(data) > schema["maxProperties"]:
            errors.append(f"{path}: object properties {len(data)} > maxProperties {schema['maxProperties']}")
        props = schema.get("properties", {})
        for req_key in schema.get("required", []):
            if req_key not in data:
                errors.append(f"{path}: missing required property {req_key!r}")
        for key, val in data.items():
            if key in props:
                errors.extend(validate_json_schema(val, props[key], f"{path}.{key}"))
            elif schema.get("additionalProperties") is False:
                errors.append(f"{path}: unexpected property {key!r}")
            elif isinstance(schema.get("additionalProperties"), dict):
                errors.extend(validate_json_schema(val, schema["additionalProperties"], f"{path}.{key}"))

    return errors


def _find_non_finite_float(data: Any, path: str) -> list[str]:
    """Recursively reject NaN/Inf floats even inside untyped object/array subtrees."""
    if isinstance(data, float) and not math.isfinite(data):
        return [f"{path}: non-finite number {data!r} is not allowed"]
    if isinstance(data, list):
        errs: list[str] = []
        for idx, item in enumerate(data):
            errs.extend(_find_non_finite_float(item, f"{path}[{idx}]"))
        return errs
    if isinstance(data, dict):
        errs = []
        for k, v in data.items():
            errs.extend(_find_non_finite_float(v, f"{path}.{k}"))
        return errs
    return []


def assert_valid_schema(data: Any, schema: dict[str, Any], label: str = "payload") -> None:
    """Raise SchemaValidationError if data fails JSON Schema validation."""
    errors = validate_json_schema(data, schema, path=f"${label}")
    if not errors and not (schema or {}).get("allow_non_finite", False):
        errors.extend(_find_non_finite_float(data, f"${label}"))
    if errors:
        raise SchemaValidationError(errors)
