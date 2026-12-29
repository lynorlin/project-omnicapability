"""GraphQL Schema Definition Language (SDL) to ToolSpec Connector Compiler."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from core.schema import ToolSpec
from registry.fingerprint import compute_capability_fingerprint


def _slug(text: str) -> str:
    return re.sub(r"[^a-zA-Z0-9]+", "_", text.lower()).strip("_") or "op"


def _gql_type_to_json_schema(gql_type: str) -> tuple[dict[str, Any], bool]:
    raw = gql_type.strip()
    required = raw.endswith("!")
    core = raw.rstrip("!").strip()
    if core.startswith("[") and core.endswith("]"):
        inner_schema, _ = _gql_type_to_json_schema(core[1:-1])
        return {"type": "array", "items": inner_schema}, required
    mapping = {
        "Int": {"type": "integer"},
        "Float": {"type": "number"},
        "String": {"type": "string"},
        "ID": {"type": "string"},
        "Boolean": {"type": "boolean"},
    }
    return mapping.get(core, {"type": "object"}), required


class GraphQLImporter:
    """Compile GraphQL SDL Query and Mutation fields into unverified connector ToolSpecs."""

    def load_sdl(self, source: str | Path) -> str:
        text = Path(source).read_text(encoding="utf-8")
        if "type " not in text:
            raise ValueError("Invalid GraphQL SDL: expected at least one 'type' block.")
        return text

    def compile_connectors(
        self,
        sdl_text: str,
        *,
        namespace: str,
        endpoint_url: str = "",
        requires_auth: bool = False,
        category: str = "automation",
        subcategory: str = "api_connectors",
    ) -> list[ToolSpec]:
        """Extract Query and Mutation operations from GraphQL SDL into connector ToolSpecs."""
        if not str(namespace).strip():
            raise ValueError("GraphQL importer requires a non-empty namespace.")
        ns = _slug(namespace)
        specs: list[ToolSpec] = []
        block_pat = re.compile(r"type\s+(Query|Mutation)\s*\{([^}]*)\}", re.DOTALL)
        field_pat = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)\s*(?:\(([^)]*)\))?\s*:\s*([^\n\r]+)")

        blocks = block_pat.findall(sdl_text)
        if not blocks:
            raise ValueError("No 'type Query' or 'type Mutation' operation blocks found in GraphQL SDL.")

        for op_kind, body in blocks:
            for line in body.splitlines():
                clean = line.split("#", 1)[0].strip()
                if not clean:
                    continue
                m = field_pat.match(clean)
                if not m:
                    continue
                field_name, args_raw, ret_type = m.groups()
                props: dict[str, Any] = {}
                required: list[str] = []
                if args_raw:
                    for arg_chunk in args_raw.split(","):
                        if ":" not in arg_chunk:
                            continue
                        aname, atype = arg_chunk.split(":", 1)
                        aname = aname.strip()
                        atype_clean = atype.split("=", 1)[0].strip()
                        jschema, is_req = _gql_type_to_json_schema(atype_clean)
                        props[aname] = jschema
                        if is_req:
                            required.append(aname)

                ret_schema, _ = _gql_type_to_json_schema(ret_type)
                spec = ToolSpec(
                    tool_id=f"connector.{ns}.gql_{op_kind.lower()}_{_slug(field_name)[:32]}",
                    name=f"{namespace} GraphQL {op_kind}: {field_name}",
                    version="0.1.0",
                    category=category,
                    subcategory=subcategory,
                    description=f"GraphQL {op_kind} connector for '{field_name}' returning {ret_type.strip()}.",
                    capability_type="connector",
                    implementation_status="specified",
                    verification_status="unverified",
                    source_references=[endpoint_url or f"graphql:{namespace}"],
                    implementation_path="integrations.openapi.executor:invoke_connector",
                    supported_platforms=["cross_platform"],
                    input_schema={"type": "object", "required": required, "properties": props},
                    output_schema={"type": "object", "properties": {"data": ret_schema}},
                    network_requirements={
                        "requires_network": True,
                        "base_url": endpoint_url,
                        "method": "POST",
                        "path": "/graphql",
                        "graphql_operation": op_kind.lower(),
                        "graphql_field": field_name,
                    },
                    authentication_requirements={"required": requires_auth},
                    permissions=["network:outbound"],
                    cost_classification="external_account_required" if requires_auth else "free_external",
                    license="Apache-2.0",
                    security_classification="network_egress",
                    known_limitations=[
                        "Generated from GraphQL SDL; unverified until integration-tested against an authorized endpoint."
                    ],
                )
                spec = spec.model_copy(update={"capability_fingerprint": compute_capability_fingerprint(spec)})
                specs.append(spec)
        return specs
