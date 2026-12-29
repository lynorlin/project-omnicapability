"""Agent connection config generation, non-destructive setup, and MCP loopback verification."""

from __future__ import annotations

import json
import platform
import time
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from integrations.mcp.server import OmniMCPServer

CONNECT_TARGETS: dict[str, dict[str, Any]] = {
    "claude-code": {
        "name": "Claude Code (Claude CLI / IDE)",
        "config_key": "mcpServers",
        "format": "json",
        "scope": "workspace",
        "relative_path": ".mcp.json",
        "transports": ("stdio", "http"),
        "notes": "Drop-in project .mcp.json or `claude mcp add` registration for Claude Code.",
    },
    "claude-desktop": {
        "name": "Claude Desktop",
        "config_key": "mcpServers",
        "format": "json",
        "scope": "user",
        "relative_path": "claude_desktop_config.json",
        "transports": ("stdio",),
        "notes": "Local stdio MCP server entry for Claude Desktop's configuration file.",
    },
    "antigravity": {
        "name": "Antigravity",
        "config_key": "mcpServers",
        "format": "json",
        "scope": "user",
        "relative_path": ".gemini/antigravity/mcp_config.json",
        "transports": ("stdio", "http"),
        "notes": "MCP server config for Antigravity agent sessions (local stdio or /mcp HTTP).",
    },
    "cursor": {
        "name": "Cursor",
        "config_key": "mcpServers",
        "format": "json",
        "scope": "workspace",
        "relative_path": ".cursor/mcp.json",
        "transports": ("stdio", "http"),
        "notes": "Workspace or global Cursor MCP server definition.",
    },
    "windsurf": {
        "name": "Windsurf",
        "config_key": "mcpServers",
        "format": "json",
        "scope": "user",
        "relative_path": ".codeium/windsurf/mcp_config.json",
        "transports": ("stdio", "http"),
        "notes": "Windsurf Cascade MCP server configuration.",
    },
    "vscode": {
        "name": "VS Code Copilot / Agent Mode",
        "config_key": "servers",
        "format": "json",
        "scope": "workspace",
        "relative_path": ".vscode/mcp.json",
        "transports": ("stdio", "http"),
        "notes": "Workspace .vscode/mcp.json using VS Code's `servers` schema.",
    },
    "codex": {
        "name": "OpenAI Codex CLI",
        "config_key": "mcp_servers",
        "format": "toml",
        "scope": "user",
        "relative_path": ".codex/config.toml",
        "transports": ("stdio", "http"),
        "notes": "TOML `[mcp_servers.omnicapability]` block for Codex CLI.",
    },
    "http": {
        "name": "HTTP JSON-RPC 2.0 & REST Agents",
        "config_key": "endpoints",
        "format": "json",
        "scope": "network",
        "relative_path": None,
        "transports": ("http",),
        "notes": "Direct JSON-RPC MCP (`POST /mcp`) and FastAPI REST (`/api/*`) endpoints.",
    },
}


def _validate_http_url(raw_url: str) -> str:
    url = str(raw_url or "").strip()
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError(f"Invalid HTTP MCP URL (expected http:// or https:// with host): {raw_url!r}")
    if parsed.username or parsed.password:
        raise ValueError("HTTP MCP URL must not embed credentials.")
    return url


def list_connect_targets() -> list[dict[str, Any]]:
    """Return metadata for all supported agent connection targets."""
    return [
        {
            "target_id": tid,
            "name": meta["name"],
            "format": meta["format"],
            "scope": meta["scope"],
            "relative_path": meta["relative_path"],
            "transports": list(meta["transports"]),
            "notes": meta["notes"],
        }
        for tid, meta in CONNECT_TARGETS.items()
    ]


def resolve_default_config_path(target_id: str, workspace_root: Path) -> Path | None:
    """Resolve the default config path for a supported target on the current OS."""
    if target_id not in CONNECT_TARGETS:
        raise ValueError(f"Unknown connection target: {target_id!r}. Valid targets: {', '.join(CONNECT_TARGETS)}")
    meta = CONNECT_TARGETS[target_id]
    rel = meta["relative_path"]
    if rel is None:
        return None
    if meta["scope"] == "workspace":
        return (workspace_root / rel).resolve()
    if target_id == "claude-desktop":
        system = platform.system().lower()
        home = Path.home()
        if system == "windows":
            appdata = Path.home() / "AppData" / "Roaming"
            return appdata / "Claude" / "claude_desktop_config.json"
        if system == "darwin":
            return home / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json"
        return home / ".config" / "Claude" / "claude_desktop_config.json"
    return (Path.home() / rel).resolve()


def _server_entry(
    target_id: str,
    workspace_root: Path,
    transport: str,
    http_url: str,
    portable: bool,
) -> dict[str, Any]:
    if transport == "stdio":
        args = ["-m", "apps.cli.main", "serve", "--mcp"] if portable else [
            "-m",
            "apps.cli.main",
            "--workspace",
            str(workspace_root.resolve()),
            "serve",
            "--mcp",
        ]
        entry: dict[str, Any] = {"command": "python", "args": args}
        if target_id == "vscode":
            entry["type"] = "stdio"
        return entry
    validated = _validate_http_url(http_url)
    if target_id in ("antigravity",):
        return {"serverUrl": validated}
    return {"type": "http", "url": validated}


def _render_toml_entry(entry: dict[str, Any]) -> str:
    lines = ["[mcp_servers.omnicapability]"]
    if "command" in entry:
        lines.append(f'command = {json.dumps(entry["command"])}')
        args_rendered = ", ".join(json.dumps(a) for a in entry["args"])
        lines.append(f"args = [{args_rendered}]")
    elif "url" in entry:
        lines.append(f'url = {json.dumps(entry["url"])}')
    return "\n".join(lines) + "\n"


def build_connect_snippet(
    target_id: str,
    workspace_root: Path,
    transport: str = "stdio",
    http_url: str = "http://127.0.0.1:8420/mcp",
    portable: bool = False,
) -> dict[str, Any]:
    """Generate a ready-to-use configuration snippet and CLI instructions for an agent client."""
    if target_id not in CONNECT_TARGETS:
        raise ValueError(f"Unknown connection target: {target_id!r}. Valid targets: {', '.join(CONNECT_TARGETS)}")
    meta = CONNECT_TARGETS[target_id]
    if transport not in meta["transports"]:
        supported = ", ".join(meta["transports"])
        raise ValueError(f"Target {target_id!r} supports transport(s) [{supported}], got {transport!r}.")

    default_path = resolve_default_config_path(target_id, workspace_root)
    if target_id == "http":
        validated = _validate_http_url(http_url)
        base_url = validated.removesuffix("/mcp")
        config_obj: dict[str, Any] = {
            "mcp_jsonrpc": validated,
            "rest_api": {
                "stats": f"{base_url}/api/stats",
                "search": f"{base_url}/api/tools?q=dpll",
                "execute": f"{base_url}/api/run",
                "workflow": f"{base_url}/api/workflow/run",
                "plan": f"{base_url}/api/plan?objective=...",
            },
        }
        rendered = json.dumps(config_obj, indent=2)
        cli_cmds = [
            f"omni serve --web --port 8420",
            f"omni connect verify",
        ]
    else:
        entry = _server_entry(target_id, workspace_root, transport, http_url, portable)
        key = meta["config_key"]
        config_obj = {key: {"omnicapability": entry}}
        rendered = _render_toml_entry(entry) if meta["format"] == "toml" else json.dumps(config_obj, indent=2)
        cli_cmds = [f"omni connect install {target_id} --transport {transport}"]
        if target_id == "claude-code":
            if transport == "stdio":
                cli_cmds.append(
                    "claude mcp add omnicapability -- python -m apps.cli.main serve --mcp"
                    if portable
                    else f'claude mcp add omnicapability -- python -m apps.cli.main --workspace "{workspace_root.resolve()}" serve --mcp'
                )
            else:
                cli_cmds.append(f"claude mcp add --transport http omnicapability {_validate_http_url(http_url)}")

    return {
        "target_id": target_id,
        "name": meta["name"],
        "transport": transport,
        "format": meta["format"],
        "default_path": str(default_path) if default_path is not None else None,
        "config_object": config_obj,
        "rendered_snippet": rendered,
        "cli_commands": cli_cmds,
        "notes": meta["notes"],
    }


def install_connect_config(
    target_id: str,
    workspace_root: Path,
    output_path: Path | None = None,
    transport: str = "stdio",
    http_url: str = "http://127.0.0.1:8420/mcp",
    portable: bool = False,
) -> dict[str, Any]:
    """Non-destructively write or merge the `omnicapability` MCP entry into a target config file."""
    if target_id == "http":
        raise ValueError("Target 'http' does not use a local config file; start `omni serve --web --port 8420`.")
    snippet = build_connect_snippet(
        target_id=target_id,
        workspace_root=workspace_root,
        transport=transport,
        http_url=http_url,
        portable=portable,
    )
    meta = CONNECT_TARGETS[target_id]
    dest = Path(output_path).resolve() if output_path is not None else resolve_default_config_path(target_id, workspace_root)
    if dest is None:
        raise ValueError(f"No output path resolved for target {target_id!r}.")
    dest.parent.mkdir(parents=True, exist_ok=True)

    merged_existing = False
    if meta["format"] == "toml":
        block = snippet["rendered_snippet"].strip()
        if dest.exists():
            existing = dest.read_text(encoding="utf-8")
            merged_existing = True
            header = "[mcp_servers.omnicapability]"
            if header in existing:
                lines = existing.splitlines()
                out_lines: list[str] = []
                skipping = False
                for ln in lines:
                    stripped = ln.strip()
                    if stripped == header:
                        skipping = True
                        out_lines.extend(block.splitlines())
                        continue
                    if skipping and stripped.startswith("["):
                        skipping = False
                    if not skipping:
                        out_lines.append(ln)
                new_text = "\n".join(out_lines).rstrip() + "\n"
            else:
                new_text = existing.rstrip() + ("\n\n" if existing.strip() else "") + block + "\n"
        else:
            new_text = block + "\n"
        dest.write_text(new_text, encoding="utf-8")
    else:
        key = meta["config_key"]
        base_doc: dict[str, Any] = {}
        if dest.exists():
            raw_text = dest.read_text(encoding="utf-8").strip()
            if raw_text:
                parsed = json.loads(raw_text)
                if not isinstance(parsed, dict):
                    raise ValueError(f"Existing config file {dest} must contain a JSON object.")
                base_doc = parsed
                merged_existing = True
        servers_map = base_doc.get(key)
        if servers_map is None:
            servers_map = {}
        if not isinstance(servers_map, dict):
            raise ValueError(f"Existing config field '{key}' in {dest} must be a JSON object.")
        servers_map["omnicapability"] = snippet["config_object"][key]["omnicapability"]
        base_doc[key] = servers_map
        dest.write_text(json.dumps(base_doc, indent=2) + "\n", encoding="utf-8")

    return {
        "target_id": target_id,
        "written_path": str(dest),
        "merged_existing": merged_existing,
        "transport": transport,
        "server_name": "omnicapability",
    }


def verify_mcp_connection(mcp_server: OmniMCPServer) -> dict[str, Any]:
    """Run an end-to-end MCP JSON-RPC 2.0 loopback verification against OmniMCPServer."""
    t0 = time.perf_counter()

    init_resp = mcp_server.handle_request({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
    assert init_resp and "result" in init_resp, f"initialize failed: {init_resp}"

    notif_resp = mcp_server.handle_request({"jsonrpc": "2.0", "method": "notifications/initialized"})
    assert notif_resp is None

    tools_resp = mcp_server.handle_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    tools = [t["name"] for t in tools_resp["result"]["tools"]]

    res_resp = mcp_server.handle_request({"jsonrpc": "2.0", "id": 3, "method": "resources/list"})
    resources = [r["uri"] for r in res_resp["result"]["resources"]]

    stats_resp = mcp_server.handle_request(
        {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "omni_registry_stats", "arguments": {}}}
    )
    stats_obj = stats_resp["result"]["structuredContent"]

    disc_resp = mcp_server.handle_request(
        {
            "jsonrpc": "2.0",
            "id": 5,
            "method": "tools/call",
            "params": {"name": "omni_discover", "arguments": {"query": "dpll sat solver", "limit": 3, "verified_only": True}},
        }
    )
    matches = disc_resp["result"]["structuredContent"]["matches"]

    exec_resp = mcp_server.handle_request(
        {
            "jsonrpc": "2.0",
            "id": 6,
            "method": "tools/call",
            "params": {
                "name": "omni_execute",
                "arguments": {
                    "tool_id": "math.geometry.polygon_metrics",
                    "arguments": {"vertices": [[0, 0], [4, 0], [4, 3], [0, 3]]},
                },
            },
        }
    )
    exec_obj = exec_resp["result"]["structuredContent"]
    if exec_obj.get("status") != "success":
        raise RuntimeError(f"Sample MCP execution failed: {exec_obj}")

    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    return {
        "connected": True,
        "protocol_version": init_resp["result"]["protocolVersion"],
        "server_info": init_resp["result"]["serverInfo"],
        "tools_exposed": tools,
        "resources_exposed": resources,
        "verified_countable": stats_obj.get("verified_countable"),
        "sample_discovery_top": matches[0]["tool_id"] if matches else None,
        "sample_execution_area": exec_obj["output"]["area"],
        "duration_ms": elapsed_ms,
    }
