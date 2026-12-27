"""Phase 8 tests: 80 new verified native capabilities (802 verified countable, >=40/dept)."""

from __future__ import annotations

import math
import struct
import tempfile
import unittest
import wave
from pathlib import Path

from core.verification.verifier import verify_registry
from sdk.client import OmniClient


def _write_test_wav(path: Path, sample_rate: int = 8000, seconds: float = 1.6) -> None:
    """Create a 1.6s amplitude-modulated WAV tone (~120 BPM = 2Hz pulses) for DSP tests."""
    n = int(sample_rate * seconds)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        buf = bytearray()
        for i in range(n):
            t = i / sample_rate
            env = 0.2 + 0.7 * (0.5 * (1.0 + math.sin(2.0 * math.pi * 2.0 * t)))
            v = int(env * 32767 * math.sin(2.0 * math.pi * 440.0 * t))
            buf.extend(struct.pack("<h", v))
        wf.writeframes(bytes(buf))


def _write_test_png(path: Path) -> None:
    from PIL import Image, ImageDraw

    im = Image.new("RGB", (48, 48), (245, 244, 240))
    draw = ImageDraw.Draw(im)
    draw.rectangle((6, 6, 42, 42), fill=(25, 45, 80))
    draw.ellipse((14, 14, 34, 34), fill=(200, 120, 40))
    im.save(path)


class TestPhase8Ecosystem(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls._tmp.name)
        cls.client = OmniClient(workspace_root=cls.root, auto_sync=True)

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp.cleanup()

    def _ok(self, tool_id: str, args: dict) -> dict:
        res = self.client.run(tool_id, args)
        self.assertEqual(res.status, "success", msg=f"{tool_id} failed: {res.error}")
        self.assertIsNotNone(res.output)
        return res.output

    def _neg(self, tool_id: str, bad_args: dict) -> None:
        res = self.client.run(tool_id, bad_args)
        self.assertNotEqual(res.status, "success", msg=f"{tool_id} unexpectedly succeeded with {bad_args}")

    def test_phase8_all_80_tools_and_negatives(self) -> None:
        # 1. Software
        mn = self._ok("software.code.python_magic_number_scan", {"source": "def calc(x):\n    return x * 86400 + 1\n"})
        self.assertFalse(mn["clean"])
        self.assertEqual(mn["findings"][0]["value"], 86400)
        self._neg("software.code.python_magic_number_scan", {"source": "x"})

        rt = self._ok(
            "software.development_generation.openapi_stub_router_gen",
            {"prefix": "/v1", "routes": [{"method": "get", "path": "/health", "name": "health_check"}]},
        )
        self.assertTrue(rt["ast_valid"])
        self.assertIn("async def health_check()", rt["python_code"])
        self._neg("software.development_generation.openapi_stub_router_gen", {"prefix": "/", "routes": [{"method": "trace", "path": "/", "name": "bad"}]})

        st = self._ok(
            "software.testing_debugging.stacktrace_frame_extract",
            {"traceback_text": 'Traceback (most recent call last):\n  File "app.py", line 42, in run\n    x = 1 / 0\nZeroDivisionError: division by zero\n'},
        )
        self.assertEqual(st["exception_type"], "ZeroDivisionError")
        self.assertEqual(st["frames"][0]["line"], 42)
        self._neg("software.testing_debugging.stacktrace_frame_extract", {"traceback_text": "no stacktrace lines here"})

        bsa = self._ok(
            "software.repository_management.branch_stale_age_audit",
            {"branches": [{"name": "main", "last_commit_epoch": 1000, "merged": False}, {"name": "feat/old", "last_commit_epoch": 1000, "merged": False}, {"name": "fix/done", "last_commit_epoch": 9000000, "merged": True}], "now_epoch": 10000000, "stale_days": 30},
        )
        self.assertEqual(bsa["merged_prune"], ["fix/done"])
        self.assertEqual(bsa["stale_unmerged"], ["feat/old"])
        self._neg("software.repository_management.branch_stale_age_audit", {"branches": [], "now_epoch": 10, "stale_days": 1})

        # 2. AI/ML
        sm = self._ok(
            "ai_ml.data_engineering.synthetic_minority_oversample",
            {"vectors": [[0.0, 0.0], [0.2, 0.1], [0.3, 0.2], [5.0, 5.0]], "labels": ["maj", "maj", "maj", "min"]},
        )
        self.assertEqual(sm["synthetic_added"], 2)
        self._neg("ai_ml.data_engineering.synthetic_minority_oversample", {"vectors": [[1.0]], "labels": ["a", "b"]})

        clr = self._ok("ai_ml.model_development.cosine_lr_warmup_schedule", {"max_lr": 0.001, "min_lr": 0.0001, "warmup_steps": 2, "total_steps": 6})
        self.assertEqual(len(clr["lr_schedule"]), 6)
        self.assertAlmostEqual(clr["final_lr"], 0.0001)
        self._neg("ai_ml.model_development.cosine_lr_warmup_schedule", {"max_lr": 0.001, "min_lr": 0.01, "warmup_steps": 2, "total_steps": 5})

        bmw = self._ok(
            "ai_ml.evaluation.bootstrap_model_winrate",
            {"scores_a": [0.2, 0.3, 0.1, 0.4, 0.2], "scores_b": [0.8, 0.9, 0.85, 0.95, 0.88], "resamples": 200},
        )
        self.assertGreater(bmw["b_win_rate"], 0.95)
        self._neg("ai_ml.evaluation.bootstrap_model_winrate", {"scores_a": [1, 2], "scores_b": [1, 2, 3]})

        adm = self._ok(
            "ai_ml.ai_research.ablation_delta_matrix",
            {"full_score": 0.92, "ablations": [{"component_removed": "dense_vec", "score": 0.81}, {"component_removed": "rerank", "score": 0.89}]},
        )
        self.assertEqual(adm["most_critical_component"], "dense_vec")
        self._neg("ai_ml.ai_research.ablation_delta_matrix", {"full_score": 1.0, "ablations": []})

        # 3. Agents
        tpc = self._ok("agents.agent_construction.tool_permission_subset_check", {"requested_permissions": ["fs:read", "net:egress"], "granted_ceiling": ["fs:read"]})
        self.assertFalse(tpc["authorized"])
        self.assertEqual(tpc["denied_permissions"], ["net:egress"])
        self._neg("agents.agent_construction.tool_permission_subset_check", {"requested_permissions": [], "granted_ceiling": []})

        pcd = self._ok("agents.agent_reasoning.plan_critique_diff_audit", {"initial_steps": ["plan", "edit", "test"], "revised_steps": ["plan", "verify", "test"]})
        self.assertEqual(pcd["added"], ["verify"])
        self.assertEqual(pcd["removed"], ["edit"])
        self._neg("agents.agent_reasoning.plan_critique_diff_audit", {"initial_steps": [], "revised_steps": []})

        vbq = self._ok("agents.agent_collaboration.voting_borda_quorum", {"panel_size": 4, "ballots": [["A", "B"], ["A", "B"], ["B", "A"]], "min_quorum_ratio": 0.5})
        self.assertTrue(vbq["quorum_met"])
        self.assertEqual(vbq["winner"], "A")
        self._neg("agents.agent_collaboration.voting_borda_quorum", {"panel_size": 0, "ballots": [], "min_quorum_ratio": 0.5})

        edh = self._ok("agents.agent_memory_exec.episodic_decay_half_life", {"memories": [{"id": "old", "base_score": 1.0, "age_hours": 48}, {"id": "new", "base_score": 0.9, "age_hours": 1}], "half_life_hours": 12.0})
        self.assertEqual(edh["top_memory_id"], "new")
        self._neg("agents.agent_memory_exec.episodic_decay_half_life", {"memories": [], "half_life_hours": 0})

        # 4. Automation
        rqs = self._ok("automation.triggers_schedules.rate_quota_sliding_window", {"event_epochs": [100, 110, 120], "now_epoch": 130, "window_seconds": 60, "max_events": 3})
        self.assertFalse(rqs["allowed"])
        self.assertEqual(rqs["remaining_quota"], 0)
        self._neg("automation.triggers_schedules.rate_quota_sliding_window", {"event_epochs": [], "now_epoch": 0, "window_seconds": 0, "max_events": 0})

        dwf = self._ok("automation.workflow_orchestration.deadlock_wait_for_cycle", {"wait_edges": [["j1", "j2"], ["j2", "j1"]]})
        self.assertTrue(dwf["deadlocked"])
        self._neg("automation.workflow_orchestration.deadlock_wait_for_cycle", {"wait_edges": []})

        bpb = self._ok("automation.workflow_orchestration.batch_partition_binpack", {"items": [{"id": "a", "weight": 6}, {"id": "b", "weight": 5}, {"id": "c", "weight": 4}], "bin_capacity": 10})
        self.assertEqual(bpb["bin_count"], 2)
        self._neg("automation.workflow_orchestration.batch_partition_binpack", {"items": [{"id": "big", "weight": 20}], "bin_capacity": 10})

        ads = self._ok("automation.reporting_notifications.alert_dedup_suppress", {"alerts": [{"service": "api", "rule": "5xx", "epoch": 10}, {"service": "api", "rule": "5xx", "epoch": 25}, {"service": "api", "rule": "5xx", "epoch": 100}], "cooldown_seconds": 60})
        self.assertEqual(ads["emitted_count"], 2)
        self.assertEqual(ads["suppressed_count"], 1)
        self._neg("automation.reporting_notifications.alert_dedup_suppress", {"alerts": [], "cooldown_seconds": 0})

        # 5. Business
        r72 = self._ok("business.financial_modeling.rule_of_72_compound_double", {"annual_rate_pct": 8.0})
        self.assertAlmostEqual(r72["rule_72_years"], 9.0)
        self._neg("business.financial_modeling.rule_of_72_compound_double", {"annual_rate_pct": 0.0})

        bem = self._ok("business.financial_modeling.break_even_multiproduct_mix", {"fixed_costs": 100000, "products": [{"price": 100, "variable_cost": 60, "revenue_share": 0.5}, {"price": 200, "variable_cost": 80, "revenue_share": 0.5}]})
        self.assertAlmostEqual(bem["weighted_cm_ratio"], 0.5)
        self.assertAlmostEqual(bem["breakeven_revenue"], 200000.0)
        self._neg("business.financial_modeling.break_even_multiproduct_mix", {"fixed_costs": 0, "products": []})

        psd = self._ok("business.invoicing_ops.prorated_subscription_delta", {"old_price": 30.0, "new_price": 90.0, "days_remaining": 10, "cycle_days": 30})
        self.assertAlmostEqual(psd["net_adjustment"], 20.0)
        self._neg("business.invoicing_ops.prorated_subscription_delta", {"old_price": 30, "new_price": 90, "days_remaining": 40, "cycle_days": 30})

        lcs = self._ok("business.planning_analytics.cohort_ltv_cac_sensitivity", {"monthly_gm_arpa": 100, "churn_pcts": [2.0, 5.0], "cac_values": [500, 2000]})
        self.assertEqual(lcs["healthy_cell_count"], 2)
        self._neg("business.planning_analytics.cohort_ltv_cac_sensitivity", {"monthly_gm_arpa": 0, "churn_pcts": [1], "cac_values": [100]})

        # 6. Communication
        fre = self._ok("communication.readability_clarity.flesch_reading_ease_grade", {"text": "The cat sat on the warm mat. Dogs run fast in open parks."})
        self.assertGreater(fre["reading_ease"], 75.0)
        self._neg("communication.readability_clarity.flesch_reading_ease_grade", {"text": "short"})

        jaf = self._ok("communication.readability_clarity.jargon_acronym_first_use", {"text": "Our Application Programming Interface (API) uses RBAC policies."})
        self.assertEqual(jaf["defined_acronyms"], ["API"])
        self.assertEqual(jaf["undefined_acronyms"], ["RBAC"])
        self._neg("communication.readability_clarity.jargon_acronym_first_use", {"text": "no uppercase acronyms anywhere here"})

        ida = self._ok("communication.accessibility_structure.img_decorative_alt_audit", {"html": "<img src='a.png' alt='Logo'><img src='b.png' alt=''><img src='c.png'>"})
        self.assertFalse(ida["compliant"])
        self.assertEqual(ida["missing_alt_srcs"], ["c.png"])
        self._neg("communication.accessibility_structure.img_decorative_alt_audit", {"html": "<p>no img</p>"})

        vct = self._ok("communication.accessibility_structure.video_caption_track_check", {"html": "<video><track kind='captions' src='en.vtt'></video><video></video>"})
        self.assertFalse(vct["compliant"])
        self.assertEqual(vct["uncaptioned_count"], 1)
        self._neg("communication.accessibility_structure.video_caption_track_check", {"html": "<div>no video</div>"})

        # 7. Computer
        pvs = self._ok("computer.system_inspection.python_venv_site_check", {"include_paths": True})
        self.assertIn("python_version", pvs)
        self._neg("computer.system_inspection.python_venv_site_check", {"include_paths": "bad"})

        deep_dir = self.root / "d1" / "d2" / "d3"
        deep_dir.mkdir(parents=True, exist_ok=True)
        (deep_dir / "x.tmp").write_bytes(b"abc")
        pdl = self._ok("computer.filesystem_utilities.path_depth_limit_audit", {"root_path": str(self.root / "d1"), "max_depth": 2})
        self.assertFalse(pdl["within_limit"])
        self._neg("computer.filesystem_utilities.path_depth_limit_audit", {"root_path": str(self.root / "no_dir"), "max_depth": 2})

        tas = self._ok("computer.filesystem_utilities.temp_artifact_size_summary", {"root_path": str(self.root / "d1")})
        self.assertEqual(tas["temp_file_count"], 1)
        self.assertEqual(tas["total_bytes"], 3)
        self._neg("computer.filesystem_utilities.temp_artifact_size_summary", {"root_path": str(self.root / "no_dir")})

        evd = self._ok("computer.system_inspection.env_var_duplicate_path_check", {"path_string": "/usr/bin:/usr/bin::/opt/bin", "sep": ":"})
        self.assertEqual(evd["duplicates"], ["/usr/bin"])
        self.assertEqual(evd["empty_segments"], 1)
        self._neg("computer.system_inspection.env_var_duplicate_path_check", {"path_string": "x"})

        # 8. Cybersecurity
        pkp = self._ok("cybersecurity.static_secrets.private_key_pem_header_scan", {"text": "cfg\n-----BEGIN RSA PRIVATE KEY-----\n..."})
        self.assertFalse(pkp["clean"])
        self._neg("cybersecurity.static_secrets.private_key_pem_header_scan", {"text": "abc"})

        sch = self._ok("cybersecurity.policy_config.ssh_config_hardening_lint", {"sshd_config": "PermitRootLogin yes\nPasswordAuthentication no\nX11Forwarding no\n"})
        self.assertFalse(sch["hardened"])
        self._neg("cybersecurity.policy_config.ssh_config_hardening_lint", {"sshd_config": "# empty comments"})

        flb = self._ok("cybersecurity.integrity_logs.failed_login_bruteforce_scan", {"events": [{"ip": "1.2.3.4", "epoch": 10}, {"ip": "1.2.3.4", "epoch": 20}, {"ip": "1.2.3.4", "epoch": 30}], "window_seconds": 60, "max_attempts": 3})
        self.assertFalse(flb["clean"])
        self._neg("cybersecurity.integrity_logs.failed_login_bruteforce_scan", {"events": [], "window_seconds": 0, "max_attempts": 1})

        wha = self._ok("cybersecurity.static_secrets.weak_hash_call_ast_scan", {"source": "import hashlib\ndef h(x):\n    return hashlib.md5(x).hexdigest()\n"})
        self.assertFalse(wha["clean"])
        self._neg("cybersecurity.static_secrets.weak_hash_call_ast_scan", {"source": "bad("})

        # 9. Data Science
        wqc = self._ok("data_science.statistics_outliers.weighted_quantile_calc", {"values": [10, 20, 30], "weights": [1, 1, 8], "quantiles": [0.5]})
        self.assertGreater(wqc["results"]["0.5"], 25.0)
        self._neg("data_science.statistics_outliers.weighted_quantile_calc", {"values": [1], "weights": [0], "quantiles": [0.5]})

        sti = self._ok("data_science.tabular_formats.schema_type_infer_rows", {"rows": [{"a": 1, "b": None}, {"a": 2.5, "b": "hi"}]})
        self.assertEqual(sti["columns"]["a"]["type"], "number")
        self.assertTrue(sti["columns"]["b"]["nullable"])
        self._neg("data_science.tabular_formats.schema_type_infer_rows", {"rows": []})

        hde = self._ok("data_science.forecasting_ml.holt_double_exp_smooth", {"series": [10, 12, 14, 16, 18], "horizon": 2})
        self.assertGreater(hde["forecast"][1], 20.0)
        self._neg("data_science.forecasting_ml.holt_double_exp_smooth", {"series": [1, 2], "horizon": 0})

        zwc = self._ok("data_science.statistics_outliers.zscore_winsorize_clip", {"values": [10, 10, 10, 10, 1000], "low_pct": 10, "high_pct": 80})
        self.assertGreaterEqual(zwc["clipped_count"], 1)
        self._neg("data_science.statistics_outliers.zscore_winsorize_clip", {"values": [1], "low_pct": 0, "high_pct": 100})

        # 10. Design
        hhc = self._ok("design.color_accessibility.hsv_hsl_color_convert", {"hex_color": "#FF0000"})
        self.assertEqual(hhc["hsl"], [0.0, 100.0, 50.0])
        self._neg("design.color_accessibility.hsv_hsl_color_convert", {"hex_color": "#FFF"})

        spb = self._ok("design.vector_layout.svg_path_bbox_estimate", {"path_d": "M 10 20 L 50 80"})
        self.assertEqual(spb["bbox"], [10.0, 20.0, 50.0, 80.0])
        self._neg("design.vector_layout.svg_path_bbox_estimate", {"path_d": "M 10"})

        png_p = self.root / "p8.png"
        _write_test_png(png_p)
        ihe = self._ok("design.image_processing.image_histogram_entropy_pil", {"image_path": str(png_p)})
        self.assertGreater(ihe["luminance_entropy_bits"], 0.1)
        self._neg("design.image_processing.image_histogram_entropy_pil", {"image_path": str(self.root / "no.png")})

        wfi = self._ok("design.color_accessibility.wcag_focus_indicator_area", {"width_px": 100, "height_px": 40, "outline_thickness_px": 2.0})
        self.assertTrue(wfi["compliant"])
        self._neg("design.color_accessibility.wcag_focus_indicator_area", {"width_px": 5, "height_px": 5, "outline_thickness_px": 0.1})

        # 11. DevOps
        knp = self._ok("devops.containers_iac.k8s_network_policy_egress_lint", {"manifest_yaml": "kind: NetworkPolicy\nspec:\n  policyTypes: [Ingress]\n  egress: [{to: [{ipBlock: {cidr: 0.0.0.0/0}}]}]"})
        self.assertFalse(knp["restricted_secure"])
        self._neg("devops.containers_iac.k8s_network_policy_egress_lint", {"manifest_yaml": "kind: Deployment\nspec: {}"})

        dmt = self._ok("devops.cicd_observability.dora_metrics_tier_classify", {"deploys_per_day": 2.0, "lead_time_hours": 4.0, "change_failure_pct": 2.0, "mttr_hours": 0.5})
        self.assertEqual(dmt["overall_tier"], "elite")
        self._neg("devops.cicd_observability.dora_metrics_tier_classify", {"deploys_per_day": -1, "lead_time_hours": 0, "change_failure_pct": 0, "mttr_hours": 0})

        crc = self._ok("devops.capacity_cost.cloud_rightsizing_cpu_mem", {"requested_cpu": 4.0, "p95_cpu": 1.0, "requested_mem_gib": 8.0, "p95_mem_gib": 2.0})
        self.assertAlmostEqual(crc["recommended_cpu"], 1.25)
        self.assertGreater(crc["cpu_savings_pct"], 50.0)
        self._neg("devops.capacity_cost.cloud_rightsizing_cpu_mem", {"requested_cpu": 0, "p95_cpu": 0, "requested_mem_gib": 0, "p95_mem_gib": 0})

        pae = self._ok("devops.cicd_observability.prometheus_alert_expr_lint", {"rules": [{"alert": "HighErr", "expr": "rate(err[5m])>1", "for": "5m", "labels": {"severity": "critical"}, "annotations": {"summary": "err"}}]})
        self.assertTrue(pae["clean"])
        self._neg("devops.cicd_observability.prometheus_alert_expr_lint", {"rules": []})

        # 12. Documents
        cla = self._ok("documents.markdown_html_text.codeblock_language_audit", {"markdown": "```python\nx=1\n```\n```\ny=2\n```\n"})
        self.assertFalse(cla["clean"])
        self.assertEqual(cla["untagged_lines"], [4])
        self._neg("documents.markdown_html_text.codeblock_language_audit", {"markdown": "plain text without code blocks"})

        stm = self._ok("documents.archives_hashing.sha256_tree_manifest_build", {"root_path": str(self.root / "d1")})
        self.assertEqual(stm["file_count"], 1)
        self._neg("documents.archives_hashing.sha256_tree_manifest_build", {"root_path": str(self.root / "missing")})

        gtb = self._ok("documents.markdown_html_text.glossary_term_bold_lint", {"text": "Use FastAPI and fastapi cleanly.", "canonical_terms": ["FastAPI"]})
        self.assertFalse(gtb["consistent"])
        self._neg("documents.markdown_html_text.glossary_term_bold_lint", {"text": "hi", "canonical_terms": []})

        jls = self._ok("documents.archives_hashing.jsonl_line_schema_filter", {"jsonl_text": '{"a":1}\n{bad_json}\n{"b":2}\n'})
        self.assertEqual(jls["valid_count"], 2)
        self.assertEqual(jls["invalid_lines"], [2])
        self._neg("documents.archives_hashing.jsonl_line_schema_filter", {"jsonl_text": "{bad}\n"})

        # 13. Game Development
        bls = self._ok("game.world_generation.bresenham_line_of_sight", {"x0": 0, "y0": 0, "x1": 4, "y1": 0, "blocked_cells": [[2, 0]]})
        self.assertFalse(bls["line_of_sight"])
        self.assertEqual(bls["first_hit"], [2, 0])
        self._neg("game.world_generation.bresenham_line_of_sight", {"x0": "a", "y0": 0, "x1": 1, "y1": 1, "blocked_cells": []})

        crs = self._ok("game.vfx_animation.catmull_rom_spline_sample", {"p0": [-1, 0], "p1": [0, 0], "p2": [10, 0], "p3": [11, 0], "samples": 5})
        self.assertEqual(len(crs["points"]), 5)
        self._neg("game.vfx_animation.catmull_rom_spline_sample", {"p0": [0, 0], "p1": [0, 0], "p2": [1, 1], "p3": [2, 2], "samples": 1})

        gsp = self._ok("game.economy_balancing.gacha_soft_pity_sim", {"base_rate": 0.006, "soft_pity_start": 74, "hard_pity": 90, "slope_per_pull": 0.06})
        self.assertLess(gsp["expected_pulls"], 70.0)
        self._neg("game.economy_balancing.gacha_soft_pity_sim", {"base_rate": 0.01, "soft_pity_start": 90, "hard_pity": 80, "slope_per_pull": 0.05})

        ias = self._ok("game.roblox_tools.instance_attribute_schema_check", {"attributes": {"Speed": 16, "Locked": True}, "schema": {"Speed": {"type": "number", "required": True}, "Locked": {"type": "boolean"}}})
        self.assertTrue(ias["valid"])
        self._neg("game.roblox_tools.instance_attribute_schema_check", {"attributes": {}, "schema": {}})

        # 14. Gaming Utilities
        vfb = self._ok("gaming.performance_telemetry.vram_frame_budget_split", {"total_vram_gb": 8.0, "width_px": 1920, "height_px": 1080})
        self.assertTrue(vfb["fits_ultra_textures"])
        self._neg("gaming.performance_telemetry.vram_frame_budget_split", {"total_vram_gb": 1.0, "width_px": 3840, "height_px": 2160, "os_reserve_gb": 2.0})

        lrp = self._ok("gaming.performance_telemetry.latency_reflex_pct_gain", {"baseline_ms": 50.0, "optimized_ms": 25.0})
        self.assertAlmostEqual(lrp["reduction_pct"], 50.0)
        self._neg("gaming.performance_telemetry.latency_reflex_pct_gain", {"baseline_ms": 10.0, "optimized_ms": 25.0})

        jmv = self._ok("gaming.network_diagnostics.jitter_mos_voip_quality", {"one_way_latency_ms": 20.0, "jitter_ms": 2.0, "packet_loss_pct": 0.0})
        self.assertGreater(jmv["mos_score"], 4.0)
        self._neg("gaming.network_diagnostics.jitter_mos_voip_quality", {"one_way_latency_ms": -1, "jitter_ms": 0, "packet_loss_pct": 0})

        ppm = self._ok("gaming.library_saves.proton_prefix_manifest_scan", {"games": [{"title": "OldRPG", "size_gb": 95.0, "days_since_played": 200}, {"title": "Active", "size_gb": 20.0, "days_since_played": 1}], "stale_days": 90})
        self.assertEqual(ppm["archive_candidates"], ["OldRPG"])
        self.assertAlmostEqual(ppm["reclaimable_gb"], 95.0)
        self._neg("gaming.library_saves.proton_prefix_manifest_scan", {"games": [], "stale_days": 0})

        # 15. Mathematics
        cpa = self._ok("math.numerical_geometry.convex_polygon_area_centroid", {"vertices": [[0, 0], [4, 0], [4, 2], [0, 2]]})
        self.assertAlmostEqual(cpa["area"], 8.0)
        self.assertEqual(cpa["orientation"], "CCW")
        self._neg("math.numerical_geometry.convex_polygon_area_centroid", {"vertices": [[0, 0], [1, 0], [2, 0]]})

        qcr = self._ok("math.symbolic_calculus.quadratic_cubic_real_roots", {"a": 1.0, "b": -5.0, "c": 6.0})
        self.assertEqual(qcr["real_roots"], [2.0, 3.0])
        self._neg("math.symbolic_calculus.quadratic_cubic_real_roots", {"a": 0.0, "b": 2.0, "c": 1.0})

        rfr = self._ok("math.engineering_units.reynolds_flow_regime_calc", {"density_kg_m3": 1000.0, "velocity_m_s": 0.01, "diameter_m": 0.01, "viscosity_pa_s": 0.001})
        self.assertEqual(rfr["regime"], "laminar")
        self._neg("math.engineering_units.reynolds_flow_regime_calc", {"density_kg_m3": 0, "velocity_m_s": 1, "diameter_m": 1, "viscosity_pa_s": 0})

        etp = self._ok("math.symbolic_calculus.euler_totient_phi", {"n": 12})
        self.assertEqual(etp["phi"], 4)
        self._neg("math.symbolic_calculus.euler_totient_phi", {"n": 0})

        # 16. Multimedia
        wav_p = self.root / "p8_bpm.wav"
        _write_test_wav(wav_p)
        bop = self._ok("multimedia.audio_dsp.bpm_onset_peak_estimate", {"wav_path": str(wav_p)})
        self.assertAlmostEqual(bop["estimated_bpm"], 120.0, delta=6.0)
        self._neg("multimedia.audio_dsp.bpm_onset_peak_estimate", {"wav_path": str(self.root / "missing.wav")})

        sll = self._ok("multimedia.subtitles_captions.srt_line_length_cps_lint", {"srt_text": "1\n00:00:01,000 --> 00:00:03,000\nClean short line.\n"})
        self.assertTrue(sll["compliant"])
        self._neg("multimedia.subtitles_captions.srt_line_length_cps_lint", {"srt_text": "not srt"})

        clcp = self._ok("multimedia.video_planning.color_lut_cube_parse_lint", {"cube_text": "LUT_3D_SIZE 2\n" + ("0.0 0.0 0.0\n" * 8)})
        self.assertTrue(clcp["valid"])
        self._neg("multimedia.video_planning.color_lut_cube_parse_lint", {"cube_text": "no valid cube header"})

        drc = self._ok("multimedia.audio_dsp.dynamic_range_crest_factor", {"wav_path": str(wav_p)})
        self.assertGreater(drc["crest_factor_db"], 3.0)
        self._neg("multimedia.audio_dsp.dynamic_range_crest_factor", {"wav_path": str(self.root / "missing.wav")})

        # 17. Productivity
        dsv = self._ok(
            "productivity.personal_finance_home.debt_snowball_vs_avalanche",
            {"debts": [{"name": "SmallLow", "balance": 1000, "apr_pct": 5.0, "min_payment": 50}, {"name": "BigHigh", "balance": 5000, "apr_pct": 22.0, "min_payment": 100}], "monthly_budget": 400},
        )
        self.assertLessEqual(dsv["avalanche_interest"], dsv["snowball_interest"])
        self._neg("productivity.personal_finance_home.debt_snowball_vs_avalanche", {"debts": [{"name": "A", "balance": 100, "apr_pct": 10, "min_payment": 50}, {"name": "B", "balance": 100, "apr_pct": 10, "min_payment": 50}], "monthly_budget": 10})

        tua = self._ok("productivity.time_tasks.timeblock_utilization_audit", {"blocks": [{"kind": "deep_work", "minutes": 240}, {"kind": "meeting", "minutes": 120}], "workday_minutes": 480})
        self.assertAlmostEqual(tua["deep_work_pct"], 50.0)
        self._neg("productivity.time_tasks.timeblock_utilization_audit", {"blocks": [], "workday_minutes": 10})

        kwl = self._ok("productivity.writing_organization.kanban_wip_limit_check", {"columns": {"In Progress": {"wip_limit": 2, "cards": [{"id": "c1", "age_days": 1}, {"id": "c2", "age_days": 8}, {"id": "c3", "age_days": 2}]}}, "stale_days": 7})
        self.assertEqual(kwl["wip_breaches"], ["In Progress"])
        self.assertEqual(kwl["stalled_cards"], ["c2"])
        self._neg("productivity.writing_organization.kanban_wip_limit_check", {"columns": {}, "stale_days": 1})

        ttb = self._ok("productivity.personal_finance_home.tip_tax_bill_split_exact", {"subtotals": {"Alice": 10.0, "Bob": 20.0}, "tax_amount": 3.0, "tip_amount": 6.0})
        self.assertAlmostEqual(sum(ttb["shares"].values()), ttb["grand_total"])
        self._neg("productivity.personal_finance_home.tip_tax_bill_split_exact", {"subtotals": {"A": 0}, "tax_amount": 1, "tip_amount": 1})

        # 18. Reasoning
        lcs = self._ok("reasoning.search_graphs.longest_common_subseq_dp", {"seq_a": ["A", "B", "C", "D"], "seq_b": ["B", "X", "C", "D"]})
        self.assertEqual(lcs["lcs_sequence"], ["B", "C", "D"])
        self._neg("reasoning.search_graphs.longest_common_subseq_dp", {"seq_a": [], "seq_b": []})

        asg = self._ok("reasoning.constraints_lp.activity_selection_greedy", {"activities": [{"id": "a1", "start": 1, "end": 4}, {"id": "a2", "start": 3, "end": 5}, {"id": "a3", "start": 4, "end": 6}]})
        self.assertEqual(asg["selected_ids"], ["a1", "a3"])
        self._neg("reasoning.constraints_lp.activity_selection_greedy", {"activities": [{"id": "bad", "start": 5, "end": 1}]})

        bfe = self._ok("reasoning.probabilistic_decision.bayes_factor_evidence_update", {"prior_prob": 0.5, "bayes_factors": [4.0, 2.0]})
        self.assertGreater(bfe["posterior_prob"], 0.85)
        self._neg("reasoning.probabilistic_decision.bayes_factor_evidence_update", {"prior_prob": 0.0, "bayes_factors": []})

        kcw = self._ok("reasoning.search_graphs.kahns_cycle_witness_extract", {"nodes": ["A", "B", "C"], "edges": [["A", "B"], ["B", "C"], ["C", "A"]]})
        self.assertFalse(kcw["is_dag"])
        self.assertEqual(kcw["cycle_witness"][0], kcw["cycle_witness"][-1])
        self._neg("reasoning.search_graphs.kahns_cycle_witness_extract", {"nodes": [], "edges": []})

        # 19. Research
        ocv = self._ok("research.citations_literature.orcid_checksum_validate", {"orcid": "0000-0002-1825-0097"})
        self.assertTrue(ocv["checksum_valid"])
        self._neg("research.citations_literature.orcid_checksum_validate", {"orcid": "bad-orcid"})

        cfb = self._ok("research.learning_pedagogy.cloze_flashcard_blank_gen", {"markdown": "Tarjan's algorithm finds ==strongly connected components== in linear time."})
        self.assertEqual(cfb["card_count"], 1)
        self.assertEqual(cfb["cards"][0]["answer"], "strongly connected components")
        self._neg("research.learning_pedagogy.cloze_flashcard_blank_gen", {"markdown": "plain text without highlights"})

        jkc = self._ok("research.knowledge_synthesis.jaccard_keyword_cluster", {"papers": [{"id": "p1", "keywords": ["ast", "python", "lint"]}, {"id": "p2", "keywords": ["ast", "python"]}, {"id": "p3", "keywords": ["ocean", "coral"]}], "min_similarity": 0.5})
        self.assertEqual(jkc["cluster_count"], 2)
        self._neg("research.knowledge_synthesis.jaccard_keyword_cluster", {"papers": [], "min_similarity": 0.5})

        pvt = self._ok("research.citations_literature.preprint_version_timeline", {"versions": [{"label": "v2", "date_iso": "2026-06-01", "stage": "peer_reviewed"}, {"label": "v1", "date_iso": "2026-01-15", "stage": "preprint"}]})
        self.assertEqual(pvt["ordered_labels"], ["v1", "v2"])
        self.assertTrue(pvt["has_peer_reviewed"])
        self._neg("research.citations_literature.preprint_version_timeline", {"versions": []})

        # 20. Web Development
        ssb = self._ok("web.frontend_markup.srcset_sizes_breakpoint_lint", {"srcset": "img-400.jpg 400w, img-800.jpg 800w", "sizes": "(max-width: 600px) 400px, 800px"})
        self.assertTrue(ssb["valid"])
        self._neg("web.frontend_markup.srcset_sizes_breakpoint_lint", {"srcset": "bad-srcset", "sizes": "100vw"})

        bsa_w = self._ok("web.web_backend_apis.bearer_scope_authorize", {"token_scope_str": "read:tools write:runs", "required_scopes": ["read:tools"]})
        self.assertTrue(bsa_w["authorized"])
        self._neg("web.web_backend_apis.bearer_scope_authorize", {"token_scope_str": "read:tools", "required_scopes": []})

        mva = self._ok("web.seo_performance.meta_viewport_a11y_check", {"viewport_content": "width=device-width, initial-scale=1.0, user-scalable=no"})
        self.assertTrue(mva["zoom_blocked"])
        self.assertFalse(mva["accessible"])
        self._neg("web.seo_performance.meta_viewport_a11y_check", {"viewport_content": "x"})

        ikc = self._ok("web.web_backend_apis.idempotency_key_conflict_eval", {"idempotency_key": "key-1234", "request_body": '{"amt":10}', "stored_keys": {}})
        self.assertEqual(ikc["decision"], "execute_new")
        ikc_rep = self._ok("web.web_backend_apis.idempotency_key_conflict_eval", {"idempotency_key": "key-1234", "request_body": '{"amt":10}', "stored_keys": {"key-1234": ikc["payload_sha256"]}})
        self.assertEqual(ikc_rep["http_status"], 200)
        ikc_bad = self._ok("web.web_backend_apis.idempotency_key_conflict_eval", {"idempotency_key": "key-1234", "request_body": '{"amt":99}', "stored_keys": {"key-1234": ikc["payload_sha256"]}})
        self.assertEqual(ikc_bad["http_status"], 422)
        self._neg("web.web_backend_apis.idempotency_key_conflict_eval", {"idempotency_key": "x", "request_body": "", "stored_keys": {}})

    def test_802_verified_and_40_per_department_milestone(self) -> None:
        rep = verify_registry(self.client.registry)
        self.assertEqual(rep["integrity_failed"], 0)
        self.assertGreaterEqual(rep["verified_countable"], 802)
        stats = self.client.stats()
        for dept, cnt in stats["by_department_verified"].items():
            self.assertGreaterEqual(cnt, 40, msg=f"Department {dept} has only {cnt} verified tools.")

    def test_refinements_and_universal_audit_studio(self) -> None:
        from examples.omni_universal_audit_studio import run_universal_audit_and_compare
        from security.permissions import PermissionDeniedError

        # Refined blank-path / empty-decode guards
        with self.assertRaises(PermissionDeniedError):
            self.client.runtime.policy.resolve_confined_path("   ")
        self._neg("computer.filesystem.directory_index", {"directory": "   "})
        self._neg("cybersecurity.crypto.key_material_bias_audit", {"key_hex": "    "})
        self._neg("ai_ml.data.jsonl_chat_validate", {"jsonl_text": "   "})

        studio_out = self.root / "studio_showcase"
        res = run_universal_audit_and_compare(
            workspace_root=self.root,
            output_dir=studio_out,
            repo_root=Path(__file__).resolve().parents[1],
        )
        comp = res["comparison"]
        self.assertEqual(comp["departments_exercised"], 20)
        self.assertGreaterEqual(comp["negative_cases_blocked"], 3700)
        self.assertEqual(comp["negative_unexpected_successes"], 0)
        self.assertGreater(comp["token_savings_pct"], 95.0)
        self.assertTrue((studio_out / "COMPARATIVE_REPORT.md").exists())
        self.assertTrue((studio_out / "UNIVERSAL_PROJECT_DOSSIER.json").exists())
        self.assertTrue((studio_out / "charts" / "comparative_benchmark.png").exists())
