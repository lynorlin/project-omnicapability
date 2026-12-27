"""Universal 20-Department Capstone Exercise & Comparative Analysis Studio.

Executes real verified capabilities spanning ALL 20 departments against Project
Omnicapability itself plus live media/spec fixtures, benchmarks dynamic discovery
versus static schema loading, and synthesizes:
  - showcase/UNIVERSAL_PROJECT_DOSSIER.json
  - showcase/COMPARATIVE_REPORT.md
  - showcase/charts/comparative_benchmark.png
"""

from __future__ import annotations

import json
import math
import struct
import sys
import tempfile
import time
import wave
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.verification.verifier import verify_registry
from packages.manager import BundleManager
from sdk.client import OmniClient
from security.permissions import PermissionPolicy


def _make_sample_wav(path: Path, seconds: float = 1.6, sample_rate: int = 8000) -> None:
    n = int(sample_rate * seconds)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        buf = bytearray()
        for i in range(n):
            t = i / sample_rate
            env = 0.25 + 0.65 * (0.5 * (1.0 + math.sin(2.0 * math.pi * 2.0 * t)))
            val = int(env * 32767 * math.sin(2.0 * math.pi * 440.0 * t))
            buf.extend(struct.pack("<h", val))
        wf.writeframes(bytes(buf))


def _make_sample_png(path: Path) -> None:
    from PIL import Image, ImageDraw

    im = Image.new("RGB", (96, 64), (251, 251, 250))
    draw = ImageDraw.Draw(im)
    draw.rectangle((8, 8, 88, 56), fill=(17, 17, 17))
    draw.rectangle((16, 16, 48, 48), fill=(52, 101, 56))
    im.save(path)


def run_universal_audit_and_compare(
    workspace_root: Path | None = None,
    output_dir: Path | None = None,
    repo_root: Path | None = None,
) -> dict[str, Any]:
    """Execute real tools across all 20 departments on workspace/repo + fixtures and compare metrics."""
    root = (workspace_root or ROOT).resolve()
    src_root = (repo_root or ROOT).resolve()
    out_dir = (output_dir or (root / "showcase")).resolve()
    charts_dir = out_dir / "charts"
    charts_dir.mkdir(parents=True, exist_ok=True)

    policy = PermissionPolicy.permissive_local(root)
    client = OmniClient(workspace_root=root, policy=policy, auto_sync=True)
    verify_rep = verify_registry(client.registry)
    reg_stats = client.stats()

    engine_src = (src_root / "core" / "runtime" / "engine.py").read_text(encoding="utf-8")
    readme_src = (src_root / "README.md").read_text(encoding="utf-8")

    # 1. Token & Latency Comparison: Static Full-Catalog Prompt vs Dynamic Hybrid Discovery
    all_verified = [s for s in client.registry.list_tools(limit=10000) if s.is_verified_countable()]
    full_schema_json = json.dumps(
        [{"name": s.tool_id, "description": s.description, "parameters": s.input_schema} for s in all_verified],
        separators=(",", ":"),
    )
    t_disc0 = time.perf_counter()
    top5 = client.search("ast nesting complexity security python", limit=5, verified_only=True)
    disc_ms = (time.perf_counter() - t_disc0) * 1000.0
    top5_schema_json = json.dumps(
        [{"name": m.spec.tool_id, "description": m.spec.description, "parameters": m.spec.input_schema} for m in top5],
        separators=(",", ":"),
    )
    static_tokens_est = len(full_schema_json) // 4
    dynamic_tokens_est = len(top5_schema_json) // 4
    token_reduction_pct = ((static_tokens_est - dynamic_tokens_est) / max(1, static_tokens_est)) * 100.0

    # 2. Negative Boundary Sweep Across ALL Verified Tools
    neg_blocked = 0
    neg_unexpected = 0
    t_neg0 = time.perf_counter()
    for sp in all_verified:
        for bad_inp in client.factory.synthesize_negative_cases(sp):
            r = client.run(sp.tool_id, bad_inp)
            if r.status == "success":
                neg_unexpected += 1
            else:
                neg_blocked += 1
    neg_sweep_ms = (time.perf_counter() - t_neg0) * 1000.0

    # 3. Live Multi-Tool Execution Spanning ALL 20 Departments
    dept_results: dict[str, dict[str, Any]] = {}
    with tempfile.TemporaryDirectory() as fix_tmp:
        fix_dir = Path(fix_tmp)
        wav_p = fix_dir / "tone.wav"
        png_p = fix_dir / "card.png"
        _make_sample_wav(wav_p)
        _make_sample_png(png_p)

        # Temporarily permit fixture dir inside policy for media/computer reads without polluting workspace
        old_roots = list(client.runtime.policy.allowed_roots)
        client.runtime.policy.allowed_roots.append(fix_dir.resolve())

        def _exec(dept: str, tool_id: str, args: dict[str, Any]) -> dict[str, Any]:
            res = client.run(tool_id, args)
            if res.status != "success":
                raise RuntimeError(f"Capstone step {dept}/{tool_id} failed: {res.error}")
            entry = {
                "tool_id": tool_id,
                "duration_ms": round(res.duration_ms, 3),
                "output": res.output,
            }
            dept_results[dept] = entry
            return res.output or {}

        try:
            # software
            _exec("software", "software.code.python_nesting_depth_audit", {"source": engine_src, "max_allowed": 5})
            # ai_ml
            _exec("ai_ml", "ai_ml.data.char_vocab_entropy", {"text": engine_src[:4000]})
            # agents
            _exec("agents", "agents.planning.dag_ready_frontier", {"steps": [{"id": "sync"}, {"id": "verify", "depends_on": ["sync"]}, {"id": "report", "depends_on": ["verify"]}], "completed_ids": ["sync"]})
            # automation
            _exec("automation", "automation.workflow.topo_wave_duration", {"waves": [["lint", "ast"], ["test"], ["package"]], "durations_s": {"lint": 1.2, "ast": 0.9, "test": 12.0, "package": 2.4}, "max_workers": 2})
            # business
            _exec("business", "business.finance.saas_quick_ratio", {"new_mrr": 18000, "expansion_mrr": 9000, "churned_mrr": 3000, "contraction_mrr": 1500})
            # communication
            _exec("communication", "communication.readability_clarity.flesch_reading_ease_grade", {"text": "Project Omnicapability builds local tools cleanly. Every module runs fast without paid APIs."})
            # computer
            _exec("computer", "computer.system.cpu_core_topology_probe", {"include_machine": True})
            # cybersecurity
            _exec("cybersecurity", "cybersecurity.static_secrets.weak_hash_call_ast_scan", {"source": engine_src})
            # data_science
            _exec("data_science", "data_science.statistics.iqr_fence_outlier_filter", {"values": [float(v) for v in reg_stats["by_department_verified"].values()]})
            # design
            _exec("design", "design.image_processing.image_histogram_entropy_pil", {"image_path": str(png_p)})
            # devops
            _exec("devops", "devops.cicd_observability.dora_metrics_tier_classify", {"deploys_per_day": 3.0, "lead_time_hours": 1.5, "change_failure_pct": 0.0, "mttr_hours": 0.4})
            # documents
            _exec("documents", "documents.text.reading_level_word_stats", {"markdown": readme_src[:6000]})
            # game_development
            _exec("game_development", "game.world_generation.bresenham_line_of_sight", {"x0": 0, "y0": 0, "x1": 6, "y1": 3, "blocked_cells": [[3, 1]]})
            # gaming
            _exec("gaming", "gaming.performance_telemetry.vram_frame_budget_split", {"total_vram_gb": 6.0, "width_px": 1920, "height_px": 1080})
            # mathematics
            _exec("mathematics", "math.linear_algebra.power_iteration_eigen", {"matrix": [[4.0, 1.0], [1.0, 3.0]]})
            # multimedia
            _exec("multimedia", "multimedia.audio_dsp.dynamic_range_crest_factor", {"wav_path": str(wav_p)})
            # productivity
            _exec("productivity", "productivity.writing.markdown_heading_slugs", {"markdown": readme_src[:4000]})
            # reasoning
            _exec("reasoning", "reasoning.search_graphs.kahns_cycle_witness_extract", {"nodes": ["discover", "plan", "execute", "verify"], "edges": [["discover", "plan"], ["plan", "execute"], ["execute", "verify"]]})
            # research
            _exec("research", "research.knowledge.tf_idf_cosine_pairs", {"documents": ["hybrid sqlite fts5 tool discovery", "hybrid dense vector capability ranking", "gpu vram texture pool budgeting"]})
            # web_development
            _exec("web_development", "web.perf.lcp_ttfb_budget_audit", {"ttfb_ms": 180, "load_delay_ms": 90, "load_duration_ms": 420, "render_delay_ms": 110})

            # 4. Generate Comparative Trajectory Chart using design.charts.matplotlib_render
            chart_path = charts_dir / "comparative_benchmark.png"
            chart_res = client.run(
                "design.charts.matplotlib_render",
                {
                    "chart_type": "bar",
                    "title": "Omnicapability Verified Capabilities Evolution (v0.1 -> v0.13)",
                    "labels": ["v0.1", "v0.3", "v0.4", "v0.5", "v0.6", "v0.7", "v0.8", "v0.9", "v0.10", "v0.11", "v0.12", "v0.13"],
                    "values": [148, 246, 300, 437, 502, 562, 642, 722, 802, 902, 1002, verify_rep["verified_countable"]],
                    "accent_hex": "#346538",
                    "output_path": str(chart_path),
                },
            )
            if chart_res.status != "success":
                raise RuntimeError(f"Chart render failed: {chart_res.error}")
        finally:
            client.runtime.policy.allowed_roots = old_roots

    bm = BundleManager(src_root / "packages" / "bundles.yaml", client.registry)
    bundles = {bid: bm.resolve_bundle(bid).verified_tool_count for bid in bm.list_bundles()}

    comparison = {
        "verified_countable_tools": verify_rep["verified_countable"],
        "total_registered": verify_rep["total_audited"],
        "completion_vs_50k_pct": round((verify_rep["verified_countable"] / 50000.0) * 100.0, 3),
        "departments_exercised": len(dept_results),
        "negative_cases_blocked": neg_blocked,
        "negative_unexpected_successes": neg_unexpected,
        "negative_sweep_ms": round(neg_sweep_ms, 2),
        "static_prompt_tokens_est": static_tokens_est,
        "dynamic_top5_tokens_est": dynamic_tokens_est,
        "token_savings_pct": round(token_reduction_pct, 2),
        "discovery_latency_ms": round(disc_ms, 2),
        "bundles_verified_counts": bundles,
        "milestone_progression": [
            {"version": "v0.1.0", "verified": 148, "dept_floor": 5},
            {"version": "v0.4.0", "verified": 300, "dept_floor": 14},
            {"version": "v0.5.0", "verified": 437, "dept_floor": 21},
            {"version": "v0.6.0", "verified": 502, "dept_floor": 25},
            {"version": "v0.7.0", "verified": 562, "dept_floor": 28},
            {"version": "v0.8.0", "verified": 642, "dept_floor": 32},
            {"version": "v0.9.0", "verified": 722, "dept_floor": 36},
            {"version": "v0.10.0", "verified": 802, "dept_floor": 40},
            {"version": "v0.11.0", "verified": 902, "dept_floor": 45},
            {"version": "v0.12.0", "verified": 1002, "dept_floor": 50},
            {"version": "v0.13.0", "verified": verify_rep["verified_countable"], "dept_floor": min(reg_stats["by_department_verified"].values())},
        ],
    }

    dossier = {"comparison": comparison, "department_executions": dept_results}
    (out_dir / "UNIVERSAL_PROJECT_DOSSIER.json").write_text(
        json.dumps(dossier, indent=2),
        encoding="utf-8",
    )

    md_lines = [
        "# Project Omnicapability — 20-Department Universal Execution & Comparative Report",
        "",
        "## Headline Comparison (Baseline v0.1.0 -> Refined v0.13.0)",
        "",
        f"- **Verified Countable Capabilities:** `148` -> **`{verify_rep['verified_countable']}`** (`{comparison['completion_vs_50k_pct']}%` of `50,000` target, `>={min(reg_stats['by_department_verified'].values())}` verified in every single department).",
        f"- **All-Tool Negative Boundary Sweep:** **`{neg_blocked}`** malformed/edge inputs cleanly rejected across all `{verify_rep['verified_countable']}` verified tools in `{comparison['negative_sweep_ms']} ms` (`{neg_unexpected}` leaks).",
        f"- **Context Token Efficiency (Dynamic Discovery vs Static Prompt):** Static `{verify_rep['verified_countable']}`-tool prompt consumes ~`{static_tokens_est:,}` tokens vs `{dynamic_tokens_est:,}` tokens for `top-5` hybrid discovery (**`{comparison['token_savings_pct']}%` token reduction** in `{comparison['discovery_latency_ms']} ms`).",
        f"- **Departments Live-Exercised in Single Run:** **`{len(dept_results)} / 20`** departments cleanly executed against real project artifacts and synthetic media fixtures.",
        "",
        "## Modular Bundle Verification Summary",
        "",
        "| Bundle ID | Verified Count |",
        "|---|---:|",
    ]
    for bid, bcnt in bundles.items():
        md_lines.append(f"| `{bid}` | {bcnt} |")
    md_lines.extend([
        "",
        "## Live 20-Department Execution Proof",
        "",
        "| Department | Executed Tool | Latency (ms) |",
        "|---|---|---:|",
    ])
    for d in sorted(dept_results):
        item = dept_results[d]
        md_lines.append(f"| `{d}` | `{item['tool_id']}` | {item['duration_ms']} |")
    md_lines.append("")
    (out_dir / "COMPARATIVE_REPORT.md").write_text("\n".join(md_lines), encoding="utf-8")

    return {"comparison": comparison, "departments_exercised": len(dept_results), "report": "showcase/COMPARATIVE_REPORT.md"}


if __name__ == "__main__":
    print(json.dumps(run_universal_audit_and_compare(), indent=2))
