"""Core infrastructure tests: registry, dedup, permissions, sandbox, audit, workflows, factory, MCP, API, CLI."""

from __future__ import annotations

import asyncio
import json
import os
import tempfile
import time
import unittest
from pathlib import Path

from click.testing import CliRunner

from apps.cli.main import cli
from apps.dashboard.server import create_app
from core.runtime.engine import ToolRuntime, capability_tool
from core.schema import ToolSpec, validate_json_schema
from factory.pipeline import ToolFactory
from integrations.mcp.server import OmniMCPServer
from integrations.openapi.importer import OpenAPIImporter
from memory.store import MemoryStore
from observability.telemetry import TelemetryStore
from registry.discovery.engine import DiscoveryEngine
from registry.store import CapabilityRegistry, DuplicateToolError
from sandbox.runner import SandboxTimeoutError, build_scrubbed_env, run_callable_with_timeout
from sdk.client import OmniClient
from security.permissions import AuditLogger, PermissionDeniedError, PermissionPolicy, redact_secrets
from workflows.engine import WorkflowEngine, WorkflowSpec


class TestCoreInfrastructure(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_schema_validation_and_negative_cases(self) -> None:
        schema = {
            "type": "object",
            "required": ["x", "mode"],
            "additionalProperties": False,
            "properties": {
                "x": {"type": "integer", "minimum": 1, "maximum": 10},
                "mode": {"type": "string", "enum": ["fast", "exact"]},
            },
        }
        self.assertEqual(validate_json_schema({"x": 5, "mode": "fast"}, schema), [])
        errs = validate_json_schema({"x": 99, "mode": "bad", "extra": 1}, schema)
        self.assertGreaterEqual(len(errs), 3)

    def test_registry_duplicate_rejection_and_counts(self) -> None:
        reg = CapabilityRegistry(self.root / "reg.db")
        s1 = ToolSpec(
            tool_id="software.test.alpha",
            name="Alpha Analyzer",
            category="software",
            subcategory="code_intelligence",
            description="Analyze Python syntax trees for alpha metrics.",
            implementation_status="verified",
            verification_status="verified",
            input_schema={"type": "object", "properties": {"source": {"type": "string"}}},
            output_schema={"type": "object", "properties": {"count": {"type": "integer"}}},
        )
        reg.register(s1)
        dup = s1.model_copy(update={"tool_id": "software.test.alpha_alias"})
        with self.assertRaises(DuplicateToolError):
            reg.register(dup, check_duplicates=True)
        stats = reg.stats()
        self.assertEqual(stats["verified_countable"], 1)
        self.assertEqual(stats["duplicates_rejected"], 1)

    def test_permissions_confinement_and_audit_chain(self) -> None:
        strict = PermissionPolicy.strict_readonly(self.root)
        write_spec = ToolSpec(
            tool_id="documents.files.write_demo",
            name="Write Demo",
            category="documents",
            subcategory="archives_hashing",
            description="Write output artifact into local workspace.",
            permissions=["filesystem:write"],
            security_classification="workspace_write",
        )
        with self.assertRaises(PermissionDeniedError):
            strict.authorize_tool(write_spec)

        with self.assertRaises(PermissionDeniedError):
            strict.resolve_confined_path("../outside_secret.txt")

        audit = AuditLogger(self.root / "audit.jsonl")
        entry = audit.record(
            "tool_execute",
            "test.tool",
            "success",
            {"api_key": "sk-1234567890abcdef1234567890", "note": "Bearer secret.jwt.token"},
        )
        self.assertEqual(entry["details"]["api_key"], "[REDACTED]")
        self.assertIn("[REDACTED_SECRET]", entry["details"]["note"])
        ok, count = audit.verify_chain()
        self.assertTrue(ok)
        self.assertEqual(count, 1)

        # Tamper detection
        raw = (self.root / "audit.jsonl").read_text(encoding="utf-8").replace("test.tool", "evil.tool")
        (self.root / "audit.jsonl").write_text(raw, encoding="utf-8")
        ok_after, _ = audit.verify_chain()
        self.assertFalse(ok_after)

    def test_sandbox_env_scrubbing_and_timeout(self) -> None:
        os.environ["OPENAI_API_KEY"] = "sk-test-should-not-leak-1234567890"
        try:
            scrubbed = build_scrubbed_env()
            self.assertNotIn("OPENAI_API_KEY", scrubbed)
        finally:
            del os.environ["OPENAI_API_KEY"]

        def slow_fn() -> int:
            time.sleep(2.0)
            return 1

        with self.assertRaises(SandboxTimeoutError):
            run_callable_with_timeout(slow_fn, {}, timeout_seconds=1)

    def test_workflow_dag_cycle_and_parallel_execution(self) -> None:
        client = OmniClient(workspace_root=self.root, auto_sync=True)
        bad_wf = WorkflowSpec(
            workflow_id="bad_cycle",
            name="Cycle",
            steps=[
                {"id": "a", "tool_id": "math.geometry.polygon_metrics", "depends_on": ["b"]},
                {"id": "b", "tool_id": "math.geometry.polygon_metrics", "depends_on": ["a"]},
            ],
        )
        with self.assertRaises(ValueError):
            client.workflows.validate_dag(bad_wf)

        good_wf = WorkflowSpec(
            workflow_id="code_audit_demo",
            name="Code Audit",
            steps=[
                {
                    "id": "symbols",
                    "tool_id": "software.code.ast_symbols",
                    "inputs": {"source": "$inputs.code"},
                },
                {
                    "id": "complexity",
                    "tool_id": "software.code.cyclomatic_complexity",
                    "inputs": {"source": "$inputs.code"},
                },
                {
                    "id": "diff",
                    "tool_id": "software.test.unified_diff",
                    "depends_on": ["symbols", "complexity"],
                    "when": "$steps.complexity.output.max_complexity >= 1",
                    "inputs": {"before": "$inputs.code", "after": "$inputs.code", "filename": "demo.py"},
                },
            ],
        )
        res = client.run_workflow(good_wf, {"code": "def add(a, b):\n    return a + b\n"})
        self.assertEqual(res.status, "completed")
        self.assertEqual(res.step_statuses["diff"], "completed")
        self.assertTrue(Path(res.checkpoint_path).exists())

        # Approval gate test
        gated_wf = WorkflowSpec(
            workflow_id="gated",
            name="Gated",
            steps=[{"id": "step1", "tool_id": "design.color.wcag_contrast", "requires_approval": True, "inputs": {"foreground": "#000000", "background": "#FFFFFF"}}],
        )
        halted = client.run_workflow(gated_wf)
        self.assertEqual(halted.status, "awaiting_approval")
        approved = client.run_workflow(gated_wf, approved_steps={"step1"})
        self.assertEqual(approved.status, "completed")

    def test_memory_isolation_and_dedup(self) -> None:
        mem = MemoryStore(self.root / "mem.db")
        r1 = mem.put("ws_a", "semantic", "Omni uses SQLite FTS5", tags=["arch"])
        r2 = mem.put("ws_a", "semantic", "Omni uses SQLite FTS5", tags=["arch"])
        self.assertFalse(r1["deduplicated"])
        self.assertTrue(r2["deduplicated"])
        self.assertEqual(len(mem.query("ws_b", keyword="SQLite")), 0)
        self.assertEqual(len(mem.query("ws_a", keyword="SQLite")), 1)
        self.assertTrue(mem.delete("ws_a", r1["memory_id"]))

    def test_factory_and_openapi_importer(self) -> None:
        client = OmniClient(workspace_root=self.root, auto_sync=True)
        paths = client.factory.scaffold_tool(
            tool_id="software.factory.sample_demo",
            name="Factory Sample Demo",
            category="software",
            subcategory="code_intelligence",
            description="Sample scaffolded capability for factory pipeline testing.",
        )
        self.assertTrue(paths["spec"].exists())
        spec = ToolSpec(
            tool_id="software.factory.sample_demo",
            name="Factory Sample Demo",
            category="software",
            subcategory="code_intelligence",
            description="Reverses input strings deterministically for factory gate test.",
            input_schema={"type": "object", "required": ["text"], "properties": {"text": {"type": "string", "minLength": 1}}},
            output_schema={"type": "object", "required": ["reversed"], "properties": {"reversed": {"type": "string"}}},
        )
        # Failing verification must refuse publication
        bad_report = client.factory.review_and_verify(
            spec,
            lambda text: {"wrong_key": text},
            [({"text": "abc"}, lambda o: o["reversed"] == "cba")],
        )
        self.assertFalse(bad_report.passed)
        with self.assertRaises(ValueError):
            client.factory.promote_if_verified(spec, bad_report)

        good_report = client.factory.review_and_verify(
            spec,
            lambda text: {"reversed": text[::-1]},
            [({"text": "abc"}, lambda o: o["reversed"] == "cba")],
            invalid_cases=[{"text": ""}],
        )
        self.assertTrue(good_report.passed)
        promoted = client.factory.promote_if_verified(spec, good_report)
        self.assertTrue(promoted.is_verified_countable())

        # OpenAPI compilation must keep connectors unverified
        openapi_doc = {
            "openapi": "3.0.0",
            "servers": [{"url": "https://api.example.org"}],
            "components": {"securitySchemes": {"bearerAuth": {"type": "http", "scheme": "bearer"}}},
            "paths": {
                "/items": {
                    "get": {
                        "operationId": "listItems",
                        "summary": "List remote items from external service",
                        "parameters": [{"name": "limit", "in": "query", "schema": {"type": "integer"}}],
                    }
                }
            },
        }
        connectors = client.openapi.compile_connectors(openapi_doc, namespace="example")
        self.assertEqual(len(connectors), 1)
        self.assertEqual(connectors[0].verification_status, "unverified")
        self.assertEqual(connectors[0].cost_classification, "external_account_required")
        self.assertFalse(connectors[0].is_verified_countable())

    def test_mcp_server_protocol_and_api_and_cli(self) -> None:
        client = OmniClient(workspace_root=self.root, auto_sync=True)
        init_resp = client.mcp.handle_request({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
        self.assertEqual(init_resp["result"]["serverInfo"]["name"], "omnicapability-mcp")

        tools_resp = client.mcp.handle_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
        tool_names = [t["name"] for t in tools_resp["result"]["tools"]]
        self.assertIn("omni_discover", tool_names)
        self.assertIn("omni_execute", tool_names)

        exec_resp = client.mcp.handle_request({
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "omni_execute",
                "arguments": {
                    "tool_id": "design.color.wcag_contrast",
                    "arguments": {"foreground": "#111111", "background": "#FFFFFF"},
                },
            },
        })
        self.assertFalse(exec_resp["result"]["isError"])
        self.assertTrue(exec_resp["result"]["structuredContent"]["output"]["aaa_normal"])

        # FastAPI dashboard ASGI end-to-end tests without external httpx dependency
        app = create_app(workspace_root=Path(__file__).resolve().parents[1])

        def asgi_call(method: str, path: str, body_obj: dict | None = None) -> tuple[int, bytes]:
            raw_body = json.dumps(body_obj).encode("utf-8") if body_obj is not None else b""
            headers = [(b"content-type", b"application/json")] if body_obj is not None else []
            scope = {
                "type": "http",
                "asgi": {"version": "3.0"},
                "http_version": "1.1",
                "method": method,
                "scheme": "http",
                "path": path,
                "raw_path": path.encode("ascii"),
                "query_string": b"",
                "headers": headers,
                "client": ("127.0.0.1", 50000),
                "server": ("127.0.0.1", 8420),
            }
            sent_body = False
            status_code = 500
            chunks: list[bytes] = []

            async def receive() -> dict:
                nonlocal sent_body
                if not sent_body:
                    sent_body = True
                    return {"type": "http.request", "body": raw_body, "more_body": False}
                return {"type": "http.disconnect"}

            async def send(msg: dict) -> None:
                nonlocal status_code
                if msg["type"] == "http.response.start":
                    status_code = msg["status"]
                elif msg["type"] == "http.response.body":
                    chunks.append(msg.get("body", b""))

            asyncio.run(app(scope, receive, send))
            return status_code, b"".join(chunks)

        st_home, body_home = asgi_call("GET", "/")
        self.assertEqual(st_home, 200)
        self.assertIn(b"Project Omnicapability", body_home)

        st_stats, body_stats = asgi_call("GET", "/api/stats")
        self.assertEqual(st_stats, 200)
        self.assertEqual(len(json.loads(body_stats)["departments"]), 20)

        st_run, body_run = asgi_call("POST", "/api/run", {
            "tool_id": "reasoning.optimization.knapsack_dp",
            "arguments": {"capacity": 5, "items": [{"id": "x", "weight": 2, "value": 6}, {"id": "y", "weight": 3, "value": 9}]},
        })
        self.assertEqual(st_run, 200)
        self.assertEqual(json.loads(body_run)["output"]["max_value"], 15.0)

        # CLI runner
        runner = CliRunner()
        r_stats = runner.invoke(cli, ["--workspace", str(self.root), "registry", "stats"])
        self.assertEqual(r_stats.exit_code, 0)
        parsed = json.loads(r_stats.output)
        self.assertGreaterEqual(parsed["verified_countable"], 140)
