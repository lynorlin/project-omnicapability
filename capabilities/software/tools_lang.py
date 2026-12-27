"""Multi-language code intelligence parsers (JS/TS, Rust, Go, SQL DDL, Bash/PowerShell, delimiter balance)."""

from __future__ import annotations

import re
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "software.multilang.js_ts_symbols",
    "name": "JavaScript / TypeScript Symbol Extractor",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "code_intelligence",
    "description": "Extract imports, classes, interfaces, types, and exported/named functions from JavaScript and TypeScript source code.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["ECMAScript / TypeScript lexical declaration grammar"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["source"],
        "properties": {"source": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["functions", "classes", "interfaces", "imports"],
        "properties": {
            "functions": {"type": "array"},
            "classes": {"type": "array"},
            "interfaces": {"type": "array"},
            "imports": {"type": "array"},
        },
    },
})
def js_ts_symbols(source: str) -> dict[str, Any]:
    funcs = re.findall(r"(?:export\s+)?(?:async\s+)?function\s+([A-Za-z_$][A-Za-z0-9_$]*)", source)
    arrows = re.findall(r"(?:export\s+)?(?:const|let)\s+([A-Za-z_$][A-Za-z0-9_$]*)\s*=\s*(?:async\s+)?\([^)]*\)\s*(?::[^=]+)?=>", source)
    classes = re.findall(r"(?:export\s+)?class\s+([A-Za-z_$][A-Za-z0-9_$]*)", source)
    interfaces = re.findall(r"(?:export\s+)?(?:interface|type)\s+([A-Za-z_$][A-Za-z0-9_$]*)", source)
    imports = re.findall(r"import\s+.*?\s+from\s+['\"]([^'\"]+)['\"]", source)
    return {
        "functions": sorted(set(funcs + arrows)),
        "classes": sorted(set(classes)),
        "interfaces": sorted(set(interfaces)),
        "imports": sorted(set(imports)),
    }


@capability_tool({
    "tool_id": "software.multilang.rust_symbols",
    "name": "Rust Source Symbol Extractor",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "code_intelligence",
    "description": "Extract use crates, structs, enums, traits, and functions from Rust (.rs) source files.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Rust Reference Item Grammar"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["source"],
        "properties": {"source": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["functions", "structs", "enums", "traits", "uses"],
        "properties": {
            "functions": {"type": "array"},
            "structs": {"type": "array"},
            "enums": {"type": "array"},
            "traits": {"type": "array"},
            "uses": {"type": "array"},
        },
    },
})
def rust_symbols(source: str) -> dict[str, Any]:
    return {
        "functions": sorted(set(re.findall(r"\b(?:pub\s+)?(?:async\s+)?fn\s+([a-zA-Z_][a-zA-Z0-9_]*)", source))),
        "structs": sorted(set(re.findall(r"\b(?:pub\s+)?struct\s+([a-zA-Z_][a-zA-Z0-9_]*)", source))),
        "enums": sorted(set(re.findall(r"\b(?:pub\s+)?enum\s+([a-zA-Z_][a-zA-Z0-9_]*)", source))),
        "traits": sorted(set(re.findall(r"\b(?:pub\s+)?trait\s+([a-zA-Z_][a-zA-Z0-9_]*)", source))),
        "uses": sorted(set(re.findall(r"\buse\s+([^;]+);", source))),
    }


@capability_tool({
    "tool_id": "software.multilang.go_symbols",
    "name": "Go Source Symbol Extractor",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "code_intelligence",
    "description": "Extract package name, imports, structs, interfaces, and functions/methods from Go (.go) source code.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Go Language Specification"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["source"],
        "properties": {"source": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["package", "functions", "structs", "interfaces"],
        "properties": {
            "package": {"type": "string"},
            "functions": {"type": "array"},
            "structs": {"type": "array"},
            "interfaces": {"type": "array"},
        },
    },
})
def go_symbols(source: str) -> dict[str, Any]:
    pkg_m = re.search(r"^\s*package\s+([a-zA-Z_][a-zA-Z0-9_]*)", source, re.MULTILINE)
    funcs = re.findall(r"\bfunc\s+(?:\([^)]+\)\s*)?([a-zA-Z_][a-zA-Z0-9_]*)\s*\(", source)
    structs = re.findall(r"\btype\s+([a-zA-Z_][a-zA-Z0-9_]*)\s+struct\b", source)
    interfaces = re.findall(r"\btype\s+([a-zA-Z_][a-zA-Z0-9_]*)\s+interface\b", source)
    return {
        "package": pkg_m.group(1) if pkg_m else "",
        "functions": sorted(set(funcs)),
        "structs": sorted(set(structs)),
        "interfaces": sorted(set(interfaces)),
    }


@capability_tool({
    "tool_id": "software.multilang.sql_ddl_inspect",
    "name": "SQL CREATE TABLE DDL Schema Inspector",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "code_intelligence",
    "description": "Parse SQL CREATE TABLE statements into structured table names, columns, data types, and constraints.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["ANSI SQL DDL Grammar"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["ddl_sql"],
        "properties": {"ddl_sql": {"type": "string", "minLength": 10}},
    },
    "output_schema": {
        "type": "object",
        "required": ["tables"],
        "properties": {"tables": {"type": "object"}},
    },
})
def sql_ddl_inspect(ddl_sql: str) -> dict[str, Any]:
    tables: dict[str, list[dict[str, str]]] = {}
    for m in re.finditer(
        r"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?[`\"']?([A-Za-z_][A-Za-z0-9_]*)[`\"']?\s*\((.*?)\);",
        ddl_sql,
        re.IGNORECASE | re.DOTALL,
    ):
        tname, body = m.group(1), m.group(2)
        cols = []
        for raw_col in body.split(","):
            line = " ".join(raw_col.strip().split())
            if not line or re.match(r"^(PRIMARY|FOREIGN|UNIQUE|CHECK|CONSTRAINT)\b", line, re.IGNORECASE):
                continue
            parts = line.split(" ", 2)
            if len(parts) >= 2:
                cols.append({"name": parts[0].strip('`"'), "type": parts[1], "constraints": parts[2] if len(parts) > 2 else ""})
        tables[tname] = cols
    return {"tables": tables}


@capability_tool({
    "tool_id": "software.multilang.bash_ps_lint",
    "name": "Bash & PowerShell Safety Linter",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "testing_debugging",
    "description": "Audit Bash or PowerShell scripts for dangerous patterns (rm -rf /, Invoke-Expression, missing strict mode, curl|sh).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["ShellCheck & PSScriptAnalyzer safety rules"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["script", "shell"],
        "properties": {
            "script": {"type": "string", "minLength": 2},
            "shell": {"type": "string", "enum": ["bash", "powershell"]},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["findings", "safe"],
        "properties": {"findings": {"type": "array"}, "safe": {"type": "boolean"}},
    },
})
def bash_ps_lint(script: str, shell: str) -> dict[str, Any]:
    findings: list[str] = []
    if re.search(r"curl\s+.*\|\s*(sh|bash)", script, re.IGNORECASE):
        findings.append("Avoid piping remote curl output directly into sh/bash.")
    if re.search(r"rm\s+-rf\s+/(\s|$)", script):
        findings.append("Critical: destructive 'rm -rf /' pattern detected.")
    if shell == "bash" and "set -e" not in script and "set -euo pipefail" not in script:
        findings.append("Add 'set -euo pipefail' for fail-fast Bash error handling.")
    if shell == "powershell" and re.search(r"\b(Invoke-Expression|iex)\b", script, re.IGNORECASE):
        findings.append("Avoid Invoke-Expression / iex due to command injection risk.")
    return {"findings": findings, "safe": len(findings) == 0}


@capability_tool({
    "tool_id": "software.code.brace_balance_check",
    "name": "String-Aware Delimiter Balance Checker",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "code_intelligence",
    "description": "Verify balanced (), [], and {} delimiters across C-family, Rust, Go, JS, TS, and Luau code ignoring string literals.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Pushdown delimiter stack verification"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["source"],
        "properties": {"source": {"type": "string"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["balanced", "error"],
        "properties": {"balanced": {"type": "boolean"}, "error": {"type": ["string", "null"]}},
    },
})
def brace_balance_check(source: str) -> dict[str, Any]:
    pairs = {")": "(", "]": "[", "}": "{"}
    opens = set(pairs.values())
    stack: list[tuple[str, int]] = []
    in_str: str | None = None
    escaped = False
    line = 1
    for ch in source:
        if ch == "\n":
            line += 1
        if in_str:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == in_str:
                in_str = None
            continue
        if ch in ('"', "'"):
            in_str = ch
            continue
        if ch in opens:
            stack.append((ch, line))
        elif ch in pairs:
            if not stack or stack[-1][0] != pairs[ch]:
                return {"balanced": False, "error": f"Unmatched '{ch}' at line {line}"}
            stack.pop()
    if stack:
        ch, ln = stack[-1]
        return {"balanced": False, "error": f"Unclosed '{ch}' opened at line {ln}"}
    return {"balanced": True, "error": None}
