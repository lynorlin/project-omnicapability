"""Phase 5 expanded verified capabilities for Computer & Operating Systems."""

from __future__ import annotations

import platform
import re
import struct
import sys
from pathlib import Path
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "computer.sys.endianness_wordsize_info",
    "name": "CPU Byte-Order, Pointer Word-Size & ABI Inspector",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "sys_diagnostics",
    "description": "Report native CPU byteorder ('little'/'big'), pointer bit width, and platform ABI triple.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["POSIX / Python sys ABI Introspection"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {"type": "object", "properties": {}},
    "output_schema": {
        "type": "object",
        "required": ["byteorder", "pointer_bits", "machine", "maxsize"],
        "properties": {"byteorder": {"type": "string"}, "pointer_bits": {"type": "integer"}, "machine": {"type": "string"}, "maxsize": {"type": "integer"}},
    },
})
def endianness_wordsize_info() -> dict[str, Any]:
    """Inspect host CPU endianness and pointer word size."""
    return {
        "byteorder": sys.byteorder,
        "pointer_bits": struct.calcsize("P") * 8,
        "machine": platform.machine(),
        "maxsize": int(sys.maxsize),
    }


@capability_tool({
    "tool_id": "computer.fs.hidden_dotfiles_audit",
    "name": "Workspace Hidden Dotfiles & Config Inventory",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "files_storage",
    "description": "Read-only scan of top-level hidden dotfiles and directories inside a target workspace directory.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Workspace Config & Dotfile Auditing"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["root_path"],
        "properties": {"root_path": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["dotfiles", "dotdirs"],
        "properties": {"dotfiles": {"type": "array", "items": {"type": "string"}}, "dotdirs": {"type": "array", "items": {"type": "string"}}},
    },
})
def hidden_dotfiles_audit(root_path: str) -> dict[str, Any]:
    """List top-level hidden dotfiles and dotdirs cleanly."""
    root = Path(root_path)
    if not root.is_dir():
        raise FileNotFoundError(f"Directory not found: {root_path}")
    dotfiles = sorted(p.name for p in root.iterdir() if p.is_file() and p.name.startswith("."))
    dotdirs = sorted(p.name for p in root.iterdir() if p.is_dir() and p.name.startswith("."))
    return {"dotfiles": dotfiles, "dotdirs": dotdirs}


@capability_tool({
    "tool_id": "computer.diagnostics.env_var_resolve_expand",
    "name": "Sandboxed Configuration ${VAR} Template Expander",
    "version": "1.0.0",
    "category": "computer",
    "subcategory": "sys_diagnostics",
    "description": "Expand ${VAR} placeholders inside a config string against an explicit isolated variable dictionary.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Isolated Environment Template Substitution"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["template", "variables"],
        "properties": {"template": {"type": "string", "minLength": 1}, "variables": {"type": "object"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["expanded", "unresolved"],
        "properties": {"expanded": {"type": "string"}, "unresolved": {"type": "array", "items": {"type": "string"}}},
    },
})
def env_var_resolve_expand(template: str, variables: dict[str, str]) -> dict[str, Any]:
    """Safely expand ${KEY} placeholders without accessing OS environ secrets."""
    unresolved: list[str] = []

    def _rep(match: re.Match[str]) -> str:
        key = match.group(1)
        if key in variables:
            return str(variables[key])
        unresolved.append(key)
        return match.group(0)

    expanded = re.sub(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}", _rep, template)
    return {"expanded": expanded, "unresolved": sorted(set(unresolved))}
