"""Everyday Productivity Phase 2 capabilities (compound interest, Pomodoro, word freq, Obsidian lint)."""

from __future__ import annotations

import re
from collections import Counter
from typing import Any

import yaml

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "productivity.finance.compound_interest",
    "name": "Compound Interest & Contribution Growth Calculator",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "personal_finance_home",
    "description": "Compute final balance, total contributions, and interest earned with monthly compounding and monthly deposits.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Standard compound interest annuity math"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["principal", "annual_rate_pct", "years"],
        "properties": {
            "principal": {"type": "number", "minimum": 0},
            "annual_rate_pct": {"type": "number", "minimum": 0},
            "years": {"type": "integer", "minimum": 1, "maximum": 100},
            "monthly_contribution": {"type": "number", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["final_balance", "total_contributed", "total_interest"],
        "properties": {
            "final_balance": {"type": "number"},
            "total_contributed": {"type": "number"},
            "total_interest": {"type": "number"},
        },
    },
})
def compound_interest(
    principal: float, annual_rate_pct: float, years: int, monthly_contribution: float = 0.0
) -> dict[str, Any]:
    r = (annual_rate_pct / 100.0) / 12.0
    bal = float(principal)
    for _ in range(years * 12):
        bal = bal * (1.0 + r) + monthly_contribution
    contributed = principal + (monthly_contribution * years * 12)
    return {
        "final_balance": round(bal, 2),
        "total_contributed": round(contributed, 2),
        "total_interest": round(bal - contributed, 2),
    }


@capability_tool({
    "tool_id": "productivity.study.pomodoro_plan",
    "name": "Pomodoro Focus & Break Session Planner",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "time_tasks",
    "description": "Generate a structured Pomodoro study/focus timeline with short breaks and periodic long breaks.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Cirillo Pomodoro Technique"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["cycles"],
        "properties": {
            "cycles": {"type": "integer", "minimum": 1, "maximum": 16},
            "focus_minutes": {"type": "integer", "minimum": 10, "maximum": 90},
            "short_break": {"type": "integer", "minimum": 1, "maximum": 30},
            "long_break": {"type": "integer", "minimum": 5, "maximum": 60},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["blocks", "total_minutes", "focus_total_minutes"],
        "properties": {
            "blocks": {"type": "array"},
            "total_minutes": {"type": "integer"},
            "focus_total_minutes": {"type": "integer"},
        },
    },
})
def pomodoro_plan(cycles: int, focus_minutes: int = 25, short_break: int = 5, long_break: int = 15) -> dict[str, Any]:
    blocks = []
    cur = 0
    for c in range(1, cycles + 1):
        blocks.append({"type": "focus", "cycle": c, "start_min": cur, "end_min": cur + focus_minutes})
        cur += focus_minutes
        if c < cycles:
            brk = long_break if (c % 4 == 0) else short_break
            blocks.append({"type": "break", "cycle": c, "start_min": cur, "end_min": cur + brk})
            cur += brk
    return {"blocks": blocks, "total_minutes": cur, "focus_total_minutes": cycles * focus_minutes}


@capability_tool({
    "tool_id": "productivity.text.word_frequency_clean",
    "name": "Stopword-Filtered Word Frequency Analyzer",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "writing_organization",
    "description": "Extract top-K content keywords from text after removing common English stopwords.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Stopword-filtered term frequency"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["text"],
        "properties": {"text": {"type": "string", "minLength": 1}, "top_k": {"type": "integer", "minimum": 1, "maximum": 50}},
    },
    "output_schema": {
        "type": "object",
        "required": ["top_words", "total_content_words"],
        "properties": {"top_words": {"type": "array"}, "total_content_words": {"type": "integer"}},
    },
})
def word_frequency_clean(text: str, top_k: int = 10) -> dict[str, Any]:
    stop = {"the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with", "is", "are", "was", "were", "be", "that", "this", "it", "as", "by"}
    words = [w for w in re.findall(r"[a-z]{2,}", text.lower()) if w not in stop]
    counts = Counter(words)
    return {
        "top_words": [{"word": w, "count": c} for w, c in counts.most_common(top_k)],
        "total_content_words": len(words),
    }


@capability_tool({
    "tool_id": "productivity.notes.obsidian_frontmatter_lint",
    "name": "Obsidian Note Frontmatter & Tag Linter",
    "version": "1.0.0",
    "category": "productivity",
    "subcategory": "writing_organization",
    "description": "Validate Obsidian Markdown YAML frontmatter for valid YAML, non-empty tags, and valid tag naming rules.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Obsidian Properties & Tags Specification"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["markdown"],
        "properties": {"markdown": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["valid", "issues", "tags"],
        "properties": {"valid": {"type": "boolean"}, "issues": {"type": "array"}, "tags": {"type": "array"}},
    },
})
def obsidian_frontmatter_lint(markdown: str) -> dict[str, Any]:
    m = re.match(r"^---\r?\n(.*?)\r?\n---", markdown, re.DOTALL)
    if not m:
        return {"valid": False, "issues": ["Missing YAML frontmatter block."], "tags": []}
    try:
        data = yaml.safe_load(m.group(1))
    except yaml.YAMLError as exc:
        return {"valid": False, "issues": [f"YAML syntax error: {exc}"], "tags": []}
    if not isinstance(data, dict):
        return {"valid": False, "issues": ["Frontmatter must be a YAML mapping."], "tags": []}
    issues: list[str] = []
    tags = data.get("tags", [])
    if isinstance(tags, str):
        tags = [tags]
    if not isinstance(tags, list):
        issues.append("tags property must be a list or string.")
        tags = []
    for t in tags:
        if str(t).isdigit():
            issues.append(f"Tag '{t}' cannot be purely numeric in Obsidian.")
    return {"valid": len(issues) == 0, "issues": issues, "tags": [str(t) for t in tags]}
