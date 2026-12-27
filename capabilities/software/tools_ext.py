"""Software Development Phase 2 capabilities (docstrings, Halstead complexity, SPDX, JSON Schema inference)."""

from __future__ import annotations

import ast
import math
import re
from collections import Counter
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "software.code.docstring_coverage",
    "name": "Python Docstring Coverage Analyzer",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "code_intelligence",
    "description": "Compute docstring coverage across modules, classes, and functions in Python source code via AST.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["PEP 257 Docstring Conventions"],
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
        "required": ["total_items", "documented", "coverage_pct", "missing"],
        "properties": {
            "total_items": {"type": "integer"},
            "documented": {"type": "integer"},
            "coverage_pct": {"type": "number"},
            "missing": {"type": "array"},
        },
    },
})
def docstring_coverage(source: str) -> dict[str, Any]:
    tree = ast.parse(source)
    total = 0
    documented = 0
    missing: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            total += 1
            if ast.get_docstring(node):
                documented += 1
            else:
                missing.append(f"{type(node).__name__}:{node.name}@L{node.lineno}")
    pct = round((documented / total) * 100.0, 2) if total else 100.0
    return {"total_items": total, "documented": documented, "coverage_pct": pct, "missing": missing}


@capability_tool({
    "tool_id": "software.code.halstead_metrics",
    "name": "Halstead Software Complexity Calculator",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "code_intelligence",
    "description": "Calculate Halstead vocabulary, length, volume, difficulty, and effort from Python AST operators and operands.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Halstead 1977 Elements of Software Science"],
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
        "required": ["vocabulary", "length", "volume", "difficulty", "effort"],
        "properties": {
            "vocabulary": {"type": "integer"},
            "length": {"type": "integer"},
            "volume": {"type": "number"},
            "difficulty": {"type": "number"},
            "effort": {"type": "number"},
        },
    },
})
def halstead_metrics(source: str) -> dict[str, Any]:
    tree = ast.parse(source)
    operators: list[str] = []
    operands: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.BinOp, ast.UnaryOp, ast.BoolOp, ast.Compare)):
            operators.append(type(getattr(node, "op", None) or (node.ops[0] if hasattr(node, "ops") else node)).__name__)
        elif isinstance(node, (ast.If, ast.For, ast.While, ast.Return, ast.Assign, ast.Call)):
            operators.append(type(node).__name__)
        elif isinstance(node, ast.Name):
            operands.append(node.id)
        elif isinstance(node, ast.Constant):
            operands.append(repr(node.value))
    n1 = len(set(operators))
    n2 = len(set(operands))
    cap_n1 = len(operators)
    cap_n2 = len(operands)
    vocab = n1 + n2
    length = cap_n1 + cap_n2
    volume = length * math.log2(vocab) if vocab > 0 else 0.0
    difficulty = ((n1 / 2.0) * (cap_n2 / n2)) if n2 > 0 else 0.0
    effort = volume * difficulty
    return {
        "vocabulary": vocab,
        "length": length,
        "volume": round(volume, 2),
        "difficulty": round(difficulty, 2),
        "effort": round(effort, 2),
    }


@capability_tool({
    "tool_id": "software.repo.license_spdx_identify",
    "name": "SPDX License Text Identifier",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "repository_management",
    "description": "Identify common open-source licenses (Apache-2.0, MIT, BSD-3-Clause, GPL-3.0, ISC) from LICENSE file text.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["SPDX License List"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["license_text"],
        "properties": {"license_text": {"type": "string", "minLength": 10}},
    },
    "output_schema": {
        "type": "object",
        "required": ["spdx_id", "confidence"],
        "properties": {"spdx_id": {"type": "string"}, "confidence": {"type": "number"}},
    },
})
def license_spdx_identify(license_text: str) -> dict[str, Any]:
    low = " ".join(license_text.lower().split())
    signatures = [
        ("Apache-2.0", ["apache license", "version 2.0, january 2004", "grant of patent license"]),
        ("MIT", ["permission is hereby granted, free of charge", "without restriction", "the software is provided \"as is\""]),
        ("BSD-3-Clause", ["redistribution and use in source and binary forms", "neither the name of", "specific prior written permission"]),
        ("GPL-3.0-or-later", ["gnu general public license", "version 3, 29 june 2007", "free software foundation"]),
        ("ISC", ["permission to use, copy, modify, and/or distribute this software", "isc"]),
    ]
    best_id = "UNKNOWN"
    best_score = 0.0
    for spdx, markers in signatures:
        hits = sum(1 for m in markers if m in low)
        score = hits / len(markers)
        if score > best_score:
            best_score = score
            best_id = spdx
    if best_score < 0.5:
        best_id = "UNKNOWN"
    return {"spdx_id": best_id, "confidence": round(best_score, 3)}


@capability_tool({
    "tool_id": "software.test.json_schema_infer",
    "name": "JSON Schema Sample Inference",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "development_generation",
    "description": "Infer a JSON Schema object with property types and required fields from a list of sample JSON objects.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["JSON Schema Draft 2020-12"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["samples"],
        "properties": {"samples": {"type": "array", "items": {"type": "object"}, "minItems": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["schema"],
        "properties": {"schema": {"type": "object"}},
    },
})
def json_schema_infer(samples: list[dict[str, Any]]) -> dict[str, Any]:
    def jtype(v: Any) -> str:
        if isinstance(v, bool):
            return "boolean"
        if isinstance(v, int):
            return "integer"
        if isinstance(v, float):
            return "number"
        if isinstance(v, str):
            return "string"
        if isinstance(v, list):
            return "array"
        if isinstance(v, dict):
            return "object"
        return "null"

    key_types: dict[str, set[str]] = {}
    key_counts: Counter[str] = Counter()
    for obj in samples:
        for k, v in obj.items():
            key_counts[k] += 1
            key_types.setdefault(k, set()).add(jtype(v))

    props = {}
    for k, ts in sorted(key_types.items()):
        t_list = sorted(ts)
        props[k] = {"type": t_list[0] if len(t_list) == 1 else t_list}
    required = sorted(k for k, cnt in key_counts.items() if cnt == len(samples))
    return {"schema": {"type": "object", "required": required, "properties": props}}


@capability_tool({
    "tool_id": "software.cli.help_flag_extract",
    "name": "CLI Help Flag & Option Parser",
    "version": "1.0.0",
    "category": "software",
    "subcategory": "development_generation",
    "description": "Parse standard CLI --help output text to extract short/long flags and descriptions into structured metadata.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["POSIX / GNU CLI Help Conventions"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["help_text"],
        "properties": {"help_text": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["options", "option_count"],
        "properties": {"options": {"type": "array"}, "option_count": {"type": "integer"}},
    },
})
def cli_help_flag_extract(help_text: str) -> dict[str, Any]:
    options = []
    for ln in help_text.splitlines():
        m = re.match(r"^\s*((?:-[a-zA-Z0-9],\s*)?--[a-zA-Z0-9][a-zA-Z0-9_-]*(?:\s+[A-Z0-9_<>]+)?)\s{2,}(.+)$", ln)
        if m:
            options.append({"flag": m.group(1).strip(), "description": m.group(2).strip()})
    return {"options": options, "option_count": len(options)}
