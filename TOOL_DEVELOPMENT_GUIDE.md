# Tool Development Guide

## Canonical Tool Contract

Every tool in `capabilities/<department>/tools.py` uses the `@capability_tool({...})` decorator matching `registry/schemas/tool_spec.schema.json`.

### Required Fields Checklist

- `tool_id`: Dot-delimited stable ID (`<dept>.<subcat>.<action>`).
- `name`: Human-readable descriptive title.
- `version`: Semantic version (`1.0.0`).
- `category` & `subcategory`: Must align with `registry/taxonomy/departments.yaml`.
- `description`: Clear statement of exact operation and outputs.
- `cost_classification`: `local_free`, `free_external`, `external_account_required`, `hardware_intensive`, or `optional_commercial_provider`.
- `permissions`: Explicit list from `none`, `filesystem:read`, `filesystem:write`, `network:outbound`, `process:exec`, `system:inspect`, `ai:model`.
- `security_classification`: `safe_read_only`, `local_compute`, `workspace_write`, `network_egress`, or `system_privileged`.
- `input_schema` & `output_schema`: Complete JSON Schema objects enforced automatically by `ToolRuntime`.

### Example

```python
from core.runtime.engine import capability_tool

@capability_tool({
    "tool_id": "mathematics.units.example_tool",
    "name": "Example Deterministic Tool",
    "version": "1.0.0",
    "category": "mathematics",
    "subcategory": "engineering_units",
    "description": "Compute a deterministic physical conversion.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {"type": "object", "required": ["x"], "properties": {"x": {"type": "number"}}},
    "output_schema": {"type": "object", "required": ["y"], "properties": {"y": {"type": "number"}}},
})
def example_tool(x: float) -> dict[str, float]:
    return {"y": x * 2.0}
```
