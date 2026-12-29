"""Model Context Protocol (MCP) JSON-RPC 2.0 over stdio server exposing dynamic discovery and execution."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, TextIO

import yaml

from core.runtime.engine import ToolRuntime
from registry.discovery.engine import DiscoveryEngine
from registry.store import CapabilityRegistry


class OmniMCPServer:
    """MCP server exposing dynamic capability discovery & execution without blowing model context."""

    PROTOCOL_VERSION = "2024-11-05"

    def __init__(
        self,
        registry: CapabilityRegistry,
        discovery: DiscoveryEngine,
        runtime: ToolRuntime,
        taxonomy_path: Path | None = None,
    ):
        self.registry = registry
        self.discovery = discovery
        self.runtime = runtime
        self.taxonomy_path = taxonomy_path

    def _tool_definitions(self) -> list[dict[str, Any]]:
        return [
            {
                "name": "omni_discover",
                "description": (
                    "Search the Master Capability Registry using hybrid lexical + semantic ranking. "
                    "Returns top matching tool specifications and input schemas without loading all tools."
                ),
                "inputSchema": {
                    "type": "object",
                    "required": ["query"],
                    "properties": {
                        "query": {"type": "string", "description": "Natural language capability query"},
                        "category": {"type": "string", "description": "Optional department filter"},
                        "limit": {"type": "integer", "minimum": 1, "maximum": 25},
                        "verified_only": {"type": "boolean"},
                    },
                },
            },
            {
                "name": "omni_execute",
                "description": "Execute any registered Omnicapability tool by tool_id with schema validation and sandboxing.",
                "inputSchema": {
                    "type": "object",
                    "required": ["tool_id"],
                    "properties": {
                        "tool_id": {"type": "string"},
                        "arguments": {"type": "object"},
                    },
                },
            },
            {
                "name": "omni_registry_stats",
                "description": "Return verified, implemented, and discovered tool counts across all 20 departments.",
                "inputSchema": {"type": "object", "properties": {}},
            },
        ]

    def handle_request(self, req: dict[str, Any]) -> dict[str, Any] | None:
        req_id = req.get("id")
        method = req.get("method", "")
        params = req.get("params") or {}

        if method == "notifications/initialized":
            return None

        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": self.PROTOCOL_VERSION,
                    "capabilities": {"tools": {"listChanged": False}, "resources": {"subscribe": False}},
                    "serverInfo": {"name": "omnicapability-mcp", "version": "0.1.0"},
                },
            }

        if method == "ping":
            return {"jsonrpc": "2.0", "id": req_id, "result": {}}

        if method == "tools/list":
            return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": self._tool_definitions()}}

        if method == "tools/call":
            if not isinstance(params, dict):
                return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": "Invalid params: expected object"}}
            name = params.get("name")
            args = params.get("arguments")
            if args is None:
                args = {}
            if not isinstance(args, dict):
                return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": "Invalid arguments: expected JSON object"}}
            if name == "omni_discover":
                raw_limit = args.get("limit", 8)
                try:
                    limit_val = int(raw_limit)
                except (TypeError, ValueError):
                    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": f"Invalid limit: {raw_limit!r}"}}
                limit_val = max(1, min(25, limit_val))
                cat_val = args.get("category")
                if cat_val is not None and not isinstance(cat_val, str):
                    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": "Invalid category: expected string"}}
                matches = self.discovery.search(
                    query=str(args.get("query", "")),
                    limit=limit_val,
                    category=cat_val,
                    verified_only=bool(args.get("verified_only", False)),
                )
                payload = [
                    {
                        "tool_id": m.spec.tool_id,
                        "name": m.spec.name,
                        "category": m.spec.category,
                        "score": m.score,
                        "verified": m.spec.is_verified_countable(),
                        "cost_classification": m.spec.cost_classification,
                        "description": m.spec.description,
                        "input_schema": m.spec.input_schema,
                    }
                    for m in matches
                ]
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": json.dumps(payload, indent=2)}],
                        "structuredContent": {"matches": payload},
                        "isError": False,
                    },
                }

            if name == "omni_execute":
                raw_tid = args.get("tool_id")
                if not isinstance(raw_tid, str) or not raw_tid.strip():
                    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": "Missing or invalid tool_id"}}
                tool_args = args.get("arguments")
                if tool_args is None:
                    tool_args = {}
                if not isinstance(tool_args, dict):
                    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": "Tool arguments must be an object"}}
                res = self.runtime.execute(raw_tid, tool_args)
                is_err = res.status != "success"
                out_obj = {
                    "tool_id": res.tool_id,
                    "status": res.status,
                    "output": res.output,
                    "error": res.error,
                    "duration_ms": res.duration_ms,
                    "cost_classification": res.cost_classification,
                }
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": json.dumps(out_obj, indent=2)}],
                        "structuredContent": out_obj,
                        "isError": is_err,
                    },
                }

            if name == "omni_registry_stats":
                stats = self.registry.stats()
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": json.dumps(stats, indent=2)}],
                        "structuredContent": stats,
                        "isError": False,
                    },
                }

            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"Unknown tool: {name}"},
            }

        if method == "resources/list":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "resources": [
                        {
                            "uri": "omni://registry/stats",
                            "name": "Master Capability Registry Statistics",
                            "mimeType": "application/json",
                        },
                        {
                            "uri": "omni://taxonomy/departments",
                            "name": "20-Department Capability Taxonomy",
                            "mimeType": "application/json",
                        },
                    ]
                },
            }

        if method == "resources/read":
            uri = params.get("uri")
            if uri == "omni://registry/stats":
                text = json.dumps(self.registry.stats(), indent=2)
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {"contents": [{"uri": uri, "mimeType": "application/json", "text": text}]},
                }
            if uri == "omni://taxonomy/departments" and self.taxonomy_path and self.taxonomy_path.exists():
                tax = yaml.safe_load(self.taxonomy_path.read_text(encoding="utf-8"))
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "contents": [{"uri": uri, "mimeType": "application/json", "text": json.dumps(tax, indent=2)}]
                    },
                }
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": f"Unknown resource: {uri}"}}

        if req_id is not None:
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}
        return None

    def serve_stdio(self, stdin: TextIO | None = None, stdout: TextIO | None = None) -> None:
        in_stream = stdin or sys.stdin
        out_stream = stdout or sys.stdout
        for line in in_stream:
            raw = line.strip()
            if not raw:
                continue
            try:
                req = json.loads(raw)
                resp = self.handle_request(req)
            except Exception as exc:
                resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}
            if resp is not None:
                out_stream.write(json.dumps(resp, ensure_ascii=False) + "\n")
                out_stream.flush()
