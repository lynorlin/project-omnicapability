"""Phase 6 expanded verified capabilities for Research & Education."""

from __future__ import annotations

from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "research.stats.rank_biserial_u_effect",
    "name": "Mann-Whitney Rank-Biserial Effect Size Estimator",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "research_eval",
    "description": "Compute exact Mann-Whitney U statistic, p-value, and non-parametric rank-biserial correlation effect size r.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Wendt (1972) Rank-Biserial Correlation for Mann-Whitney U"],
    "dependencies": ["scipy"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["group_a", "group_b"],
        "properties": {
            "group_a": {"type": "array", "minItems": 2, "items": {"type": "number"}},
            "group_b": {"type": "array", "minItems": 2, "items": {"type": "number"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["u_statistic", "p_value", "rank_biserial_r"],
        "properties": {"u_statistic": {"type": "number"}, "p_value": {"type": "number"}, "rank_biserial_r": {"type": "number"}},
    },
})
def rank_biserial_u_effect(group_a: list[float], group_b: list[float]) -> dict[str, Any]:
    """Compute Mann-Whitney U and rank-biserial non-parametric effect size."""
    from scipy.stats import mannwhitneyu

    res = mannwhitneyu(group_a, group_b, alternative="two-sided")
    n1, n2 = len(group_a), len(group_b)
    r_rb = 1.0 - (2.0 * float(res.statistic)) / (n1 * n2)
    return {
        "u_statistic": round(float(res.statistic), 4),
        "p_value": round(float(res.pvalue), 6),
        "rank_biserial_r": round(r_rb, 4),
    }


@capability_tool({
    "tool_id": "research.evidence.sample_attrition_rate",
    "name": "Longitudinal Study Attrition & Differential Dropout Auditor",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "literature_review",
    "description": "Measure overall and per-arm longitudinal dropout rates and flag differential attrition bias (>10pp gap).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["What Works Clearinghouse Attrition Standards"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["control_start", "control_end", "treat_start", "treat_end"],
        "properties": {
            "control_start": {"type": "integer", "minimum": 1},
            "control_end": {"type": "integer", "minimum": 0},
            "treat_start": {"type": "integer", "minimum": 1},
            "treat_end": {"type": "integer", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["overall_attrition_pct", "differential_pp", "high_attrition_risk"],
        "properties": {"overall_attrition_pct": {"type": "number"}, "differential_pp": {"type": "number"}, "high_attrition_risk": {"type": "boolean"}},
    },
})
def sample_attrition_rate(
    control_start: int, control_end: int, treat_start: int, treat_end: int
) -> dict[str, Any]:
    """Evaluate trial overall and differential arm attrition bias."""
    if control_end > control_start or treat_end > treat_start:
        raise ValueError("End counts cannot exceed starting cohort counts.")
    c_drop = ((control_start - control_end) / control_start) * 100.0
    t_drop = ((treat_start - treat_end) / treat_start) * 100.0
    overall = ((control_start + treat_start - control_end - treat_end) / (control_start + treat_start)) * 100.0
    diff = abs(c_drop - t_drop)
    return {
        "overall_attrition_pct": round(overall, 2),
        "differential_pp": round(diff, 2),
        "high_attrition_risk": overall > 25.0 or diff > 10.0,
    }


@capability_tool({
    "tool_id": "research.learning.distractor_discrimination",
    "name": "Assessment Question Item Difficulty & Distractor Auditor",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "learning_pedagogy",
    "description": "Compute psychometric p-value difficulty index and flag non-functioning zero-selection quiz distractors.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Classical Test Theory Item Difficulty & Distractor Analysis"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["correct_option", "response_counts"],
        "properties": {"correct_option": {"type": "string", "minLength": 1}, "response_counts": {"type": "object"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["difficulty_p", "dead_distractors", "difficulty_band"],
        "properties": {"difficulty_p": {"type": "number"}, "dead_distractors": {"type": "array"}, "difficulty_band": {"type": "string"}},
    },
})
def distractor_discrimination(correct_option: str, response_counts: dict[str, int]) -> dict[str, Any]:
    """Audit multiple-choice item difficulty and unused distractors."""
    tot = sum(max(0, int(v)) for v in response_counts.values())
    if tot <= 0 or correct_option not in response_counts:
        raise ValueError("Invalid response_counts or missing correct_option key.")
    p = response_counts[correct_option] / tot
    dead = [opt for opt, cnt in sorted(response_counts.items()) if opt != correct_option and int(cnt) == 0]
    band = "too_easy" if p > 0.85 else ("too_hard" if p < 0.25 else "optimal")
    return {"difficulty_p": round(p, 4), "dead_distractors": dead, "difficulty_band": band}


@capability_tool({
    "tool_id": "research.citation.ris_export_format",
    "name": "RIS Reference Manager Record Serializer",
    "version": "1.0.0",
    "category": "research",
    "subcategory": "citations",
    "description": "Format paper metadata dictionaries into standard tagged RIS (.ris) bibliographic import records.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Thomson Reuters RIS Format Specification"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["records"],
        "properties": {
            "records": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["title", "author", "year"]}}
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["ris_text", "record_count"],
        "properties": {"ris_text": {"type": "string"}, "record_count": {"type": "integer"}},
    },
})
def ris_export_format(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Serialize structured citations into standard RIS tagged text."""
    chunks = []
    for r in records:
        lines = ["TY  - JOUR", f"TI  - {r['title']}", f"AU  - {r['author']}", f"PY  - {r['year']}"]
        if r.get("doi"):
            lines.append(f"DO  - {r['doi']}")
        lines.append("ER  - ")
        chunks.append("\n".join(lines))
    return {"ris_text": "\n".join(chunks) + "\n", "record_count": len(records)}
