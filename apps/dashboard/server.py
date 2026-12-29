"""FastAPI backend serving the Project Omnicapability Workbench UI and real execution endpoints."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml
from fastapi import FastAPI, HTTPException, Query, Request, Response
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, Field

from integrations.mcp.connect import (
    build_connect_snippet,
    list_connect_targets,
    verify_mcp_connection,
)
from models.gateway.gateway import detect_hardware_profile
from sdk.client import OmniClient
from workflows.engine import WorkflowSpec


class ExecuteRequest(BaseModel):
    tool_id: str = Field(..., min_length=1)
    arguments: dict[str, Any] = Field(default_factory=dict)


class WorkflowExecuteRequest(BaseModel):
    workflow: dict[str, Any]
    inputs: dict[str, Any] = Field(default_factory=dict)
    approved_steps: list[str] = Field(default_factory=list)


class FeedbackRequest(BaseModel):
    tool_id: str = Field(..., min_length=1)
    query: str = ""
    rating: int = Field(..., ge=-1, le=1)
    note: str = ""


def create_app(workspace_root: Path | None = None) -> FastAPI:
    root = (workspace_root or Path(__file__).resolve().parents[2]).resolve()
    client = OmniClient(workspace_root=root, auto_sync=True)
    app = FastAPI(title="Project Omnicapability Workbench", version="0.1.0")
    static_dir = Path(__file__).resolve().parent / "static"

    @app.get("/", response_class=HTMLResponse)
    def index() -> str:
        html_path = static_dir / "index.html"
        return html_path.read_text(encoding="utf-8")

    @app.get("/api/stats")
    def get_stats() -> dict[str, Any]:
        stats = client.stats()
        tax_path = root / "registry" / "taxonomy" / "departments.yaml"
        departments = []
        if tax_path.exists():
            tax = yaml.safe_load(tax_path.read_text(encoding="utf-8")) or {}
            for d in tax.get("departments", []):
                did = d["id"]
                departments.append({
                    "id": did,
                    "name": d["name"],
                    "target": d["target"],
                    "registered": stats["by_department"].get(did, 0),
                    "verified": stats["by_department_verified"].get(did, 0),
                })
        return {"summary": stats, "departments": departments, "telemetry": client.telemetry.get_summary()}

    @app.get("/api/tools")
    def search_tools(
        q: str = Query(default=""),
        category: str | None = Query(default=None),
        verified_only: bool = Query(default=False),
        limit: int = Query(default=40, ge=1, le=200),
    ) -> dict[str, Any]:
        matches = client.discovery.search(
            q,
            limit=limit,
            category=category or None,
            verified_only=verified_only,
        )
        return {
            "count": len(matches),
            "tools": [
                {
                    "tool_id": m.spec.tool_id,
                    "name": m.spec.name,
                    "version": m.spec.version,
                    "category": m.spec.category,
                    "subcategory": m.spec.subcategory,
                    "description": m.spec.description,
                    "capability_type": m.spec.capability_type,
                    "implementation_status": m.spec.implementation_status,
                    "verification_status": m.spec.verification_status,
                    "verified_countable": m.spec.is_verified_countable(),
                    "cost_classification": m.spec.cost_classification,
                    "security_classification": m.spec.security_classification,
                    "permissions": m.spec.permissions,
                    "supported_platforms": m.spec.supported_platforms,
                    "input_schema": m.spec.input_schema,
                    "output_schema": m.spec.output_schema,
                    "known_limitations": m.spec.known_limitations,
                    "score": m.score,
                }
                for m in matches
            ],
        }

    @app.get("/api/tools/{tool_id}")
    def get_tool(tool_id: str) -> dict[str, Any]:
        spec = client.registry.get(tool_id)
        if spec is None:
            raise HTTPException(status_code=404, detail=f"Tool not found: {tool_id}")
        return json.loads(spec.model_dump_json())

    @app.post("/api/run")
    def run_tool(req: ExecuteRequest) -> dict[str, Any]:
        res = client.run(req.tool_id, req.arguments)
        return {
            "tool_id": res.tool_id,
            "status": res.status,
            "output": res.output,
            "error": res.error,
            "duration_ms": res.duration_ms,
            "cache_hit": res.cache_hit,
            "cost_classification": res.cost_classification,
            "trace_id": res.trace_id,
        }

    @app.post("/api/workflow/run")
    def run_workflow_api(req: WorkflowExecuteRequest) -> dict[str, Any]:
        try:
            spec = WorkflowSpec(**req.workflow)
            res = client.run_workflow(spec, req.inputs, approved_steps=set(req.approved_steps))
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return {
            "run_id": res.run_id,
            "workflow_id": res.workflow_id,
            "status": res.status,
            "step_statuses": res.step_statuses,
            "step_outputs": res.step_outputs,
            "error": res.error,
            "checkpoint_path": res.checkpoint_path,
        }

    @app.post("/api/feedback")
    def post_feedback(req: FeedbackRequest) -> dict[str, Any]:
        try:
            client.learning.record_feedback(req.tool_id, req.query, req.rating, req.note)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return {"recorded": True, "new_prior": client.learning.get_ranking_prior(req.tool_id)}

    @app.get("/api/traces")
    def get_traces(limit: int = Query(default=25, ge=1, le=100)) -> dict[str, Any]:
        return {"traces": client.telemetry.get_recent_traces(limit=limit)}

    @app.get("/api/audit")
    def get_audit() -> dict[str, Any]:
        valid, count = client.audit_logger.verify_chain()
        recent = []
        if client.audit_logger.log_path.exists():
            # Bounded 64 KB tail-read avoids loading multi-MB JSONL logs into RAM on every poll
            with client.audit_logger.log_path.open("rb") as fh:
                fh.seek(0, 2)
                size = fh.tell()
                fh.seek(max(0, size - 65536))
                tail_text = fh.read().decode("utf-8", errors="replace")
            lines = tail_text.splitlines()
            if size > 65536 and lines:
                lines = lines[1:]
            for ln in reversed(lines[-20:]):
                if ln.strip():
                    try:
                        recent.append(json.loads(ln))
                    except json.JSONDecodeError:
                        continue
        return {"chain_valid": valid, "total_entries": count, "recent": recent}

    @app.get("/api/doctor")
    def get_doctor() -> dict[str, Any]:
        hw = detect_hardware_profile()
        probe = client.run("computer.system.installed_tools_probe", {})
        return {
            "hardware": {
                "os": hw.os_name,
                "cpu_cores": hw.cpu_cores,
                "has_cuda_gpu": hw.has_cuda_gpu,
                "gpu_name": hw.gpu_name,
                "recommended_tier": hw.recommended_tier,
            },
            "toolchains": probe.output if probe.status == "success" else {},
            "providers": client.gateway.available_providers(),
        }

    @app.get("/api/bundles")
    def get_bundles() -> dict[str, Any]:
        from packages.manager import BundleManager

        mgr = BundleManager(root / "packages" / "bundles.yaml", client.registry)
        bundles = []
        for bid in mgr.list_bundles():
            r = mgr.resolve_bundle(bid)
            bundles.append({
                "bundle_id": r.bundle_id,
                "description": r.description,
                "departments": r.departments,
                "verified_tools": r.verified_tool_count,
                "missing_dependencies": r.missing_dependencies,
            })
        return {"bundles": bundles}

    @app.get("/api/plan")
    def get_plan(objective: str = Query(..., min_length=2), category: str | None = Query(default=None)) -> dict[str, Any]:
        plan = client.orchestrator.plan(objective, category_hint=category)
        return {
            "objective": plan.objective,
            "complexity": plan.complexity,
            "selected_tool_id": plan.selected_tool_id,
            "rationale": plan.rationale,
            "beam_candidates": plan.beam_candidates,
        }

    @app.get("/api/factory/gaps")
    def get_factory_gaps() -> dict[str, Any]:
        return {"gaps": client.factory.discover_taxonomy_gaps(root / "registry" / "taxonomy" / "departments.yaml")}

    @app.get("/api/factory/maintenance")
    def get_factory_maintenance() -> dict[str, Any]:
        return client.factory.run_maintenance_sweep()

    @app.get("/api/connect/clients")
    def get_connect_clients() -> dict[str, Any]:
        return {"clients": list_connect_targets()}

    @app.get("/api/connect/snippet")
    def get_connect_snippet(
        target: str = Query(default="claude-code"),
        transport: str = Query(default="stdio"),
        url: str = Query(default="http://127.0.0.1:8420/mcp"),
        portable: bool = Query(default=False),
    ) -> dict[str, Any]:
        try:
            return build_connect_snippet(
                target_id=target,
                workspace_root=root,
                transport=transport,
                http_url=url,
                portable=portable,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.post("/api/connect/verify")
    def post_connect_verify() -> dict[str, Any]:
        return verify_mcp_connection(client.mcp)

    @app.post("/mcp")
    async def mcp_http_endpoint(request: Request) -> Response:
        try:
            payload = await request.json()
        except Exception as exc:
            return JSONResponse(
                status_code=400,
                content={"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": f"Parse error: {exc}"}},
            )
        if isinstance(payload, list):
            if not payload:
                return JSONResponse(
                    status_code=400,
                    content={"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid Request: empty batch"}},
                )
            responses: list[dict[str, Any]] = []
            for item in payload:
                if not isinstance(item, dict):
                    responses.append({"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid Request"}})
                    continue
                resp = client.mcp.handle_request(item)
                if resp is not None:
                    responses.append(resp)
            if not responses:
                return Response(status_code=204)
            return JSONResponse(content=responses)
        if not isinstance(payload, dict):
            return JSONResponse(
                status_code=400,
                content={"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid Request: expected JSON object"}},
            )
        resp = client.mcp.handle_request(payload)
        if resp is None:
            return Response(status_code=204)
        return JSONResponse(content=resp)

    return app


app = create_app()
