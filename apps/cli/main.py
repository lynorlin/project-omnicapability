"""Project Omnicapability CLI (`omni`)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import click
import yaml

from core.verification.verifier import verify_registry
from models.gateway.gateway import detect_hardware_profile
from sdk.client import OmniClient
from workflows.engine import WorkflowSpec


def _client(workspace: str | None = None) -> OmniClient:
    root = Path(workspace).resolve() if workspace else Path.cwd().resolve()
    return OmniClient(workspace_root=root, auto_sync=True)


@click.group()
@click.option("--workspace", default=None, help="Path to Omnicapability workspace root.")
@click.pass_context
def cli(ctx: click.Context, workspace: str | None) -> None:
    """omni — Project Omnicapability Command-Line Interface."""
    ctx.ensure_object(dict)
    ctx.obj["workspace"] = workspace


@cli.command()
@click.pass_context
def init(ctx: click.Context) -> None:
    """Initialize local .omni workspace state and sync built-in verified capabilities."""
    client = _client(ctx.obj.get("workspace"))
    sync_res = client.sync_builtin_tools(force=True)
    stats = client.stats()
    click.echo(json.dumps({"initialized": True, "workspace": str(client.root), "sync": sync_res, "stats": stats}, indent=2))


@cli.command()
@click.argument("query")
@click.option("--category", default=None, help="Filter by department ID.")
@click.option("--limit", default=10, type=int, help="Max results.")
@click.option("--verified-only", is_flag=True, help="Only return verified countable tools.")
@click.option("--json-out", is_flag=True, help="Emit raw JSON.")
@click.pass_context
def search(ctx: click.Context, query: str, category: str | None, limit: int, verified_only: bool, json_out: bool) -> None:
    """Discover tools using hybrid lexical + semantic search."""
    client = _client(ctx.obj.get("workspace"))
    matches = client.search(query, limit=limit, category=category, verified_only=verified_only)
    if json_out:
        click.echo(
            json.dumps(
                [
                    {
                        "tool_id": m.spec.tool_id,
                        "name": m.spec.name,
                        "category": m.spec.category,
                        "score": m.score,
                        "verified": m.spec.is_verified_countable(),
                        "cost": m.spec.cost_classification,
                    }
                    for m in matches
                ],
                indent=2,
            )
        )
        return
    if not matches:
        click.echo("No matching tools found.")
        return
    for m in matches:
        flag = "VERIFIED" if m.spec.is_verified_countable() else m.spec.verification_status.upper()
        click.echo(f"[{flag}] {m.spec.tool_id} (score={m.score}, {m.spec.cost_classification}) — {m.spec.name}")
        click.echo(f"    {m.spec.description}")


@cli.command()
@click.argument("tool_id")
@click.pass_context
def info(ctx: click.Context, tool_id: str) -> None:
    """Print the full machine-readable specification for a tool."""
    client = _client(ctx.obj.get("workspace"))
    spec = client.registry.get(tool_id)
    if spec is None:
        click.echo(f"Tool not found: {tool_id}", err=True)
        sys.exit(1)
    click.echo(spec.model_dump_json(indent=2))


@cli.command()
@click.argument("tool_id")
@click.option("--input-json", default="{}", help="JSON arguments object.")
@click.option("--input-file", default=None, type=click.Path(exists=True), help="Path to JSON arguments file.")
@click.pass_context
def run(ctx: click.Context, tool_id: str, input_json: str, input_file: str | None) -> None:
    """Execute a registered tool with schema validation, permissions, and audit logging."""
    client = _client(ctx.obj.get("workspace"))
    try:
        args = json.loads(Path(input_file).read_text(encoding="utf-8")) if input_file else json.loads(input_json)
    except json.JSONDecodeError as exc:
        click.echo(json.dumps({"tool_id": tool_id, "status": "error", "error": f"Invalid JSON input: {exc}"}), err=True)
        sys.exit(2)
    res = client.run(tool_id, args)
    payload = {
        "tool_id": res.tool_id,
        "status": res.status,
        "output": res.output,
        "error": res.error,
        "duration_ms": res.duration_ms,
        "cost_classification": res.cost_classification,
        "trace_id": res.trace_id,
    }
    click.echo(json.dumps(payload, indent=2, ensure_ascii=False))
    if res.status != "success":
        sys.exit(1)


@cli.group()
def tools() -> None:
    """Inspect and verify registered tools."""


@tools.command("list")
@click.option("--category", default=None)
@click.option("--verified-only", is_flag=True)
@click.option("--limit", default=200, type=int)
@click.pass_context
def tools_list(ctx: click.Context, category: str | None, verified_only: bool, limit: int) -> None:
    client = _client(ctx.obj.get("workspace"))
    specs = client.registry.list_tools(
        category=category,
        verification_status="verified" if verified_only else None,
        limit=limit,
    )
    for s in specs:
        click.echo(f"{s.tool_id}\t{s.category}\t{s.implementation_status}/{s.verification_status}\t{s.cost_classification}")
    click.echo(f"Total listed: {len(specs)}")


@tools.command("verify")
@click.option("--category", default=None, help="Optional department filter.")
@click.pass_context
def tools_verify(ctx: click.Context, category: str | None) -> None:
    """Audit all registered tools for schema validity, fingerprint uniqueness, and handler resolution."""
    client = _client(ctx.obj.get("workspace"))
    report = verify_registry(client.registry, category=category)
    click.echo(json.dumps(report, indent=2))
    if report["integrity_failed"] > 0:
        sys.exit(1)


@cli.group()
def registry() -> None:
    """Inspect or export the Master Capability Registry."""


@registry.command("stats")
@click.pass_context
def registry_stats(ctx: click.Context) -> None:
    client = _client(ctx.obj.get("workspace"))
    click.echo(json.dumps(client.stats(), indent=2))


@registry.command("export")
@click.option("--output", default="MASTER_CAPABILITY_REGISTRY.json")
@click.pass_context
def registry_export(ctx: click.Context, output: str) -> None:
    client = _client(ctx.obj.get("workspace"))
    out_p = client.registry.export_catalog_json(Path(output))
    click.echo(f"Exported registry snapshot to {out_p}")


@cli.group()
def workflow() -> None:
    """Validate and execute typed DAG workflows."""


@workflow.command("validate")
@click.argument("workflow_file", type=click.Path(exists=True))
@click.pass_context
def workflow_validate(ctx: click.Context, workflow_file: str) -> None:
    client = _client(ctx.obj.get("workspace"))
    try:
        raw = yaml.safe_load(Path(workflow_file).read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            raise ValueError("Workflow YAML must decode to an object mapping.")
        spec = WorkflowSpec(**raw)
        waves = client.workflows.validate_dag(spec)
    except Exception as exc:
        click.echo(json.dumps({"valid": False, "error": str(exc)}), err=True)
        sys.exit(2)
    click.echo(json.dumps({"valid": True, "waves": [[s.id for s in w] for w in waves]}, indent=2))


@workflow.command("run")
@click.argument("workflow_file", type=click.Path(exists=True))
@click.option("--input-json", default="{}")
@click.pass_context
def workflow_run(ctx: click.Context, workflow_file: str, input_json: str) -> None:
    client = _client(ctx.obj.get("workspace"))
    try:
        raw = yaml.safe_load(Path(workflow_file).read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            raise ValueError("Workflow YAML must decode to an object mapping.")
        spec = WorkflowSpec(**raw)
        wf_inputs = json.loads(input_json)
    except Exception as exc:
        click.echo(json.dumps({"status": "error", "error": f"Invalid workflow or JSON input: {exc}"}), err=True)
        sys.exit(2)
    res = client.run_workflow(spec, wf_inputs)
    click.echo(json.dumps({
        "run_id": res.run_id,
        "status": res.status,
        "step_statuses": res.step_statuses,
        "step_outputs": res.step_outputs,
        "error": res.error,
        "checkpoint_path": res.checkpoint_path,
    }, indent=2))
    if res.status == "failed":
        sys.exit(1)


@cli.group()
def factory() -> None:
    """Autonomous Tool Factory scaffolding & pipeline commands."""


@factory.command("scaffold")
@click.argument("tool_id")
@click.option("--name", required=True)
@click.option("--category", required=True)
@click.option("--subcategory", required=True)
@click.option("--description", required=True)
@click.pass_context
def factory_scaffold(ctx: click.Context, tool_id: str, name: str, category: str, subcategory: str, description: str) -> None:
    client = _client(ctx.obj.get("workspace"))
    paths = client.factory.scaffold_tool(
        tool_id=tool_id,
        name=name,
        category=category,
        subcategory=subcategory,
        description=description,
    )
    click.echo(json.dumps({k: str(v) for k, v in paths.items()}, indent=2))


@cli.group()
def openapi() -> None:
    """Compile OpenAPI specifications into unverified connector specs."""


@openapi.command("import")
@click.argument("spec_path", type=click.Path(exists=True))
@click.option("--namespace", required=True)
@click.option("--register", is_flag=True, help="Register generated unverified connectors into the registry.")
@click.pass_context
def openapi_import(ctx: click.Context, spec_path: str, namespace: str, register: bool) -> None:
    client = _client(ctx.obj.get("workspace"))
    try:
        doc = client.openapi.load_spec(spec_path)
        specs = client.openapi.compile_connectors(doc, namespace=namespace)
    except Exception as exc:
        click.echo(json.dumps({"status": "error", "error": str(exc)}), err=True)
        sys.exit(2)
    if register:
        res = client.registry.bulk_register(specs, check_duplicates=True)
        click.echo(json.dumps({"compiled": len(specs), "registered": res}, indent=2))
    else:
        click.echo(json.dumps([{"tool_id": s.tool_id, "name": s.name, "status": s.verification_status} for s in specs], indent=2))


@cli.group()
def graphql() -> None:
    """Compile GraphQL SDL schemas into unverified connector specs."""


@graphql.command("import")
@click.argument("sdl_path", type=click.Path(exists=True))
@click.option("--namespace", required=True)
@click.option("--endpoint-url", default="")
@click.option("--register", is_flag=True, help="Register generated unverified connectors into the registry.")
@click.pass_context
def graphql_import(ctx: click.Context, sdl_path: str, namespace: str, endpoint_url: str, register: bool) -> None:
    client = _client(ctx.obj.get("workspace"))
    try:
        sdl = client.graphql.load_sdl(sdl_path)
        specs = client.graphql.compile_connectors(sdl, namespace=namespace, endpoint_url=endpoint_url)
    except Exception as exc:
        click.echo(json.dumps({"status": "error", "error": str(exc)}), err=True)
        sys.exit(2)
    if register:
        res = client.registry.bulk_register(specs, check_duplicates=True)
        click.echo(json.dumps({"compiled": len(specs), "registered": res}, indent=2))
    else:
        click.echo(json.dumps([{"tool_id": s.tool_id, "name": s.name, "status": s.verification_status} for s in specs], indent=2))


@cli.command()
@click.option("--mcp", is_flag=True, help="Serve Model Context Protocol (MCP) JSON-RPC 2.0 over stdio.")
@click.option("--web", is_flag=True, help="Serve FastAPI Web Workbench.")
@click.option("--host", default="127.0.0.1")
@click.option("--port", default=8420, type=int)
@click.pass_context
def serve(ctx: click.Context, mcp: bool, web: bool, host: str, port: int) -> None:
    """Start the MCP stdio server or FastAPI web dashboard."""
    client = _client(ctx.obj.get("workspace"))
    if mcp:
        client.mcp.serve_stdio()
        return
    if web:
        import uvicorn
        from apps.dashboard.server import create_app

        uvicorn.run(create_app(client.root), host=host, port=port)
        return
    click.echo("Specify either --mcp or --web.", err=True)
    sys.exit(2)


@cli.command()
@click.pass_context
def doctor(ctx: click.Context) -> None:
    """Run local environment, toolchain, audit-chain, and model-provider diagnostics."""
    client = _client(ctx.obj.get("workspace"))
    hw = detect_hardware_profile()
    probe = client.run("computer.system.installed_tools_probe", {})
    chain_ok, entries = client.audit_logger.verify_chain()
    report = {
        "workspace": str(client.root),
        "hardware": {
            "os": hw.os_name,
            "cpu_cores": hw.cpu_cores,
            "has_cuda_gpu": hw.has_cuda_gpu,
            "gpu_name": hw.gpu_name,
            "tier": hw.recommended_tier,
        },
        "toolchains": probe.output,
        "registry_stats": client.stats(),
        "audit_chain": {"valid": chain_ok, "entries": entries},
        "model_providers": client.gateway.available_providers(),
    }
    click.echo(json.dumps(report, indent=2))


@cli.command()
@click.argument("tool_id")
@click.argument("query")
@click.argument("rating", type=click.IntRange(-1, 1))
@click.option("--note", default="", help="Optional feedback note.")
@click.pass_context
def feedback(ctx: click.Context, tool_id: str, query: str, rating: int, note: str) -> None:
    """Record bounded (-1, 0, +1) operational feedback to tune discovery ranking."""
    client = _client(ctx.obj.get("workspace"))
    client.learning.record_feedback(tool_id, query, rating, note)
    click.echo(json.dumps({"tool_id": tool_id, "rating": rating, "new_prior": client.learning.get_ranking_prior(tool_id)}, indent=2))


@cli.command()
@click.pass_context
def benchmark(ctx: click.Context) -> None:
    """Run the reproducible discovery & runtime benchmark suite."""
    from benchmarks.run_benchmarks import run_all_benchmarks

    res = run_all_benchmarks(Path(ctx.obj.get("workspace") or Path.cwd()))
    click.echo(json.dumps(res, indent=2))


def _asset_file(client_root: Path, *parts: str) -> Path:
    local = client_root.joinpath(*parts)
    if local.exists():
        return local
    return Path(__file__).resolve().parents[2].joinpath(*parts)


@cli.group()
def bundle() -> None:
    """Inspect and export modular capability bundles."""


@bundle.command("list")
@click.pass_context
def bundle_list(ctx: click.Context) -> None:
    from packages.manager import BundleManager

    client = _client(ctx.obj.get("workspace"))
    mgr = BundleManager(_asset_file(client.root, "packages", "bundles.yaml"), client.registry)
    items = []
    for bid in mgr.list_bundles():
        r = mgr.resolve_bundle(bid)
        items.append({
            "bundle_id": r.bundle_id,
            "departments": r.departments,
            "verified_tools": r.verified_tool_count,
            "missing_dependencies": r.missing_dependencies,
        })
    click.echo(json.dumps(items, indent=2))


@bundle.command("inspect")
@click.argument("bundle_id")
@click.pass_context
def bundle_inspect(ctx: click.Context, bundle_id: str) -> None:
    from packages.manager import BundleManager

    client = _client(ctx.obj.get("workspace"))
    mgr = BundleManager(_asset_file(client.root, "packages", "bundles.yaml"), client.registry)
    r = mgr.resolve_bundle(bundle_id)
    click.echo(json.dumps({
        "bundle_id": r.bundle_id,
        "description": r.description,
        "chain": r.chain,
        "departments": r.departments,
        "dependencies": r.dependencies,
        "missing_dependencies": r.missing_dependencies,
        "tool_count": r.tool_count,
        "verified_tool_count": r.verified_tool_count,
    }, indent=2))


@bundle.command("export")
@click.argument("bundle_id")
@click.option("--output", required=True)
@click.pass_context
def bundle_export(ctx: click.Context, bundle_id: str, output: str) -> None:
    from packages.manager import BundleManager

    client = _client(ctx.obj.get("workspace"))
    mgr = BundleManager(_asset_file(client.root, "packages", "bundles.yaml"), client.registry)
    out = mgr.export_bundle_manifest(bundle_id, Path(output))
    click.echo(f"Exported bundle manifest to {out}")


@cli.command("plan")
@click.argument("objective")
@click.option("--category", default=None, help="Optional department hint.")
@click.option("--execute", is_flag=True, help="Execute a simple discovered top tool with empty args if valid.")
@click.pass_context
def plan_objective(ctx: click.Context, objective: str, category: str | None, execute: bool) -> None:
    """Plan an objective via CognitiveOrchestrator dynamic beam discovery."""
    client = _client(ctx.obj.get("workspace"))
    plan = client.orchestrator.plan(objective, category_hint=category)
    payload = {
        "objective": plan.objective,
        "complexity": plan.complexity,
        "selected_tool_id": plan.selected_tool_id,
        "rationale": plan.rationale,
        "beam_candidates": plan.beam_candidates,
    }
    if execute and plan.complexity == "simple":
        outcome = client.orchestrator.execute_objective(objective, {}, category_hint=category)
        payload["executed"] = outcome.verified
        payload["evidence"] = outcome.evidence
    click.echo(json.dumps(payload, indent=2))


@cli.group()
def gateway() -> None:
    """Inspect model providers, local inference servers, and hardware profile."""


@gateway.command("status")
@click.pass_context
def gateway_status(ctx: click.Context) -> None:
    client = _client(ctx.obj.get("workspace"))
    click.echo(json.dumps({
        "hardware_recommendation": client.gateway.hardware_aware_recommendation(),
        "local_servers": client.gateway.discover_local_servers(),
        "providers": client.gateway.available_providers(),
    }, indent=2))


@factory.command("gaps")
@click.pass_context
def factory_gaps(ctx: click.Context) -> None:
    """Discover prioritized taxonomy capability gaps against target allocations."""
    client = _client(ctx.obj.get("workspace"))
    gaps = client.factory.discover_taxonomy_gaps(_asset_file(client.root, "registry", "taxonomy", "departments.yaml"))
    click.echo(json.dumps(gaps, indent=2))


@factory.command("maintenance")
@click.option("--category", default=None)
@click.pass_context
def factory_maintenance(ctx: click.Context, category: str | None) -> None:
    """Run Stage G / Phase 7 continuous integrity & test-coverage sweep."""
    client = _client(ctx.obj.get("workspace"))
    rep = client.factory.run_maintenance_sweep(category=category)
    click.echo(json.dumps(rep, indent=2))


@cli.group()
def connect() -> None:
    """Generate, install, and verify MCP/HTTP connections for Claude, Antigravity, Cursor, Codex & other agents."""


@connect.command("list")
def connect_list() -> None:
    """List supported AI agent & IDE connection targets."""
    from integrations.mcp.connect import list_connect_targets

    click.echo(json.dumps(list_connect_targets(), indent=2))


@connect.command("show")
@click.argument("target")
@click.option("--transport", default="stdio", type=click.Choice(["stdio", "http"]))
@click.option("--url", default="http://127.0.0.1:8420/mcp", help="HTTP JSON-RPC /mcp URL for http transport.")
@click.option("--portable", is_flag=True, help="Omit machine-specific --workspace path for shareable project configs.")
@click.pass_context
def connect_show(ctx: click.Context, target: str, transport: str, url: str, portable: bool) -> None:
    """Render ready-to-use MCP/HTTP config snippet and setup commands for TARGET."""
    from integrations.mcp.connect import build_connect_snippet

    client = _client(ctx.obj.get("workspace"))
    try:
        snippet = build_connect_snippet(target, client.root, transport=transport, http_url=url, portable=portable)
    except ValueError as exc:
        click.echo(json.dumps({"status": "error", "error": str(exc)}), err=True)
        sys.exit(2)
    click.echo(json.dumps(snippet, indent=2))


@connect.command("install")
@click.argument("target")
@click.option("--transport", default="stdio", type=click.Choice(["stdio", "http"]))
@click.option("--url", default="http://127.0.0.1:8420/mcp")
@click.option("--output", default=None, help="Explicit config file path to write/merge instead of client default.")
@click.option("--portable", is_flag=True, help="Omit machine-specific --workspace path.")
@click.pass_context
def connect_install(ctx: click.Context, target: str, transport: str, url: str, output: str | None, portable: bool) -> None:
    """Non-destructively write or merge `omnicapability` MCP entry for TARGET."""
    from integrations.mcp.connect import install_connect_config

    client = _client(ctx.obj.get("workspace"))
    try:
        res = install_connect_config(
            target_id=target,
            workspace_root=client.root,
            output_path=Path(output) if output else None,
            transport=transport,
            http_url=url,
            portable=portable,
        )
    except Exception as exc:
        click.echo(json.dumps({"status": "error", "error": str(exc)}), err=True)
        sys.exit(2)
    click.echo(json.dumps(res, indent=2))


@connect.command("verify")
@click.pass_context
def connect_verify(ctx: click.Context) -> None:
    """Run live MCP handshake, tool discovery, and sample execution verification."""
    from integrations.mcp.connect import verify_mcp_connection

    client = _client(ctx.obj.get("workspace"))
    try:
        rep = verify_mcp_connection(client.mcp)
    except Exception as exc:
        click.echo(json.dumps({"connected": False, "error": str(exc)}), err=True)
        sys.exit(1)
    click.echo(json.dumps(rep, indent=2))


if __name__ == "__main__":
    cli()
