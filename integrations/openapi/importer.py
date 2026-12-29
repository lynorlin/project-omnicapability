"""OpenAPI 3.x / Swagger API-to-Tool Connector Compiler (strictly marks generated tools unverified)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import yaml

from core.schema import ToolSpec
from registry.fingerprint import compute_capability_fingerprint


def _slug(text: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "_", text.lower()).strip("_")
    return cleaned or "op"


class OpenAPIImporter:
    """Parse OpenAPI specifications into machine-readable connector ToolSpecs."""

    def load_spec(self, source: str | Path) -> dict[str, Any]:
        p = Path(source)
        raw = p.read_text(encoding="utf-8")
        if p.suffix.lower() in (".yaml", ".yml"):
            data = yaml.safe_load(raw)
        else:
            data = json.loads(raw)
        if not isinstance(data, dict) or ("paths" not in data):
            raise ValueError("Invalid OpenAPI specification: missing 'paths' object.")
        return data

    def compile_connectors(
        self,
        openapi_doc: dict[str, Any],
        *,
        namespace: str,
        category: str = "automation",
        subcategory: str = "api_connectors",
    ) -> list[ToolSpec]:
        """Compile OpenAPI operations into unverified connector ToolSpecs with explicit cost/auth disclosure."""
        if not str(namespace).strip():
            raise ValueError("OpenAPI importer requires a non-empty namespace.")
        ns = _slug(namespace)
        servers = openapi_doc.get("servers", [])
        base_url = servers[0].get("url", "") if servers and isinstance(servers[0], dict) else ""
        has_security = bool(openapi_doc.get("components", {}).get("securitySchemes") or openapi_doc.get("security"))

        specs: list[ToolSpec] = []
        paths = openapi_doc.get("paths", {})
        if not isinstance(paths, dict) or not paths:
            raise ValueError("Invalid OpenAPI specification: 'paths' must be a non-empty mapping.")
        for path_str, path_item in paths.items():
            if not isinstance(path_item, dict):
                continue
            shared_params = [p for p in path_item.get("parameters", []) if isinstance(p, dict) and "name" in p]
            for method in ("get", "post", "put", "patch", "delete"):
                op = path_item.get(method)
                if not isinstance(op, dict):
                    continue
                op_id = op.get("operationId") or f"{method}_{_slug(path_str)}"
                tool_id = f"connector.{ns}.{_slug(op_id)[:40]}"
                summary = op.get("summary") or op.get("description") or f"{method.upper()} {path_str}"
                if len(summary) < 10:
                    summary = f"API connector for {method.upper()} {path_str}"

                props: dict[str, Any] = {}
                required: list[str] = []
                merged_params: dict[str, dict[str, Any]] = {p["name"]: p for p in shared_params}
                for param in op.get("parameters", []):
                    if isinstance(param, dict) and "name" in param:
                        merged_params[param["name"]] = param
                for pname, param in merged_params.items():
                    pschema = param.get("schema", {"type": "string"})
                    props[pname] = pschema if isinstance(pschema, dict) else {"type": "string"}
                    if param.get("required") and pname not in required:
                        required.append(pname)

                req_body = op.get("requestBody", {})
                if isinstance(req_body, dict):
                    content = req_body.get("content", {})
                    json_media = content.get("application/json", {})
                    body_schema = json_media.get("schema")
                    if isinstance(body_schema, dict):
                        props["body"] = body_schema
                        if req_body.get("required"):
                            required.append("body")

                spec = ToolSpec(
                    tool_id=tool_id,
                    name=f"{namespace}: {op.get('summary') or op_id}",
                    version="0.1.0",
                    category=category,
                    subcategory=subcategory,
                    description=summary.strip(),
                    capability_type="connector",
                    implementation_status="specified",
                    verification_status="unverified",
                    source_references=[base_url or f"openapi:{namespace}"],
                    implementation_path="integrations.openapi.executor:invoke_connector",
                    supported_platforms=["cross_platform"],
                    input_schema={"type": "object", "required": required, "properties": props},
                    output_schema={
                        "type": "object",
                        "properties": {
                            "status_code": {"type": "integer"},
                            "body": {"type": ["object", "array", "string", "null"]},
                        },
                    },
                    network_requirements={"requires_network": True, "base_url": base_url, "method": method.upper(), "path": path_str},
                    authentication_requirements={"required": has_security},
                    permissions=["network:outbound"],
                    cost_classification="external_account_required" if has_security else "free_external",
                    license="Apache-2.0",
                    security_classification="network_egress",
                    known_limitations=[
                        "Generated from OpenAPI specification; unverified until integration-tested against an authorized target."
                    ],
                )
                spec = spec.model_copy(update={"capability_fingerprint": compute_capability_fingerprint(spec)})
                specs.append(spec)
        return specs
