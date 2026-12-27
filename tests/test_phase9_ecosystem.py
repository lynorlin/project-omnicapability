"""Phase 9 tests: 100 new verified native capabilities (902 verified countable, >=45/dept)."""

from __future__ import annotations

import math
import struct
import tempfile
import unittest
import wave
from pathlib import Path

from core.verification.verifier import verify_registry
from sdk.client import OmniClient


def _write_stereo_wav(path: Path, sample_rate: int = 8000, seconds: float = 0.25) -> None:
    n = int(sample_rate * seconds)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        buf = bytearray()
        for i in range(n):
            lv = int(0.6 * 32767 * math.sin(2.0 * math.pi * 440.0 * i / sample_rate))
            rv = int(0.3 * 32767 * math.sin(2.0 * math.pi * 440.0 * i / sample_rate))
            buf.extend(struct.pack("<hh", lv, rv))
        wf.writeframes(bytes(buf))


class TestPhase9Ecosystem(unittest.TestCase):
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

    def test_phase9_all_100_tools_and_negatives(self) -> None:
        # 1. Software (5)
        gms = self._ok("software.code_intelligence.python_global_mutation_scan", {"source": "X = 1\ndef inc():\n    global X\n    X += 1\n"})
        self.assertFalse(gms["clean"])
        self.assertEqual(gms["findings"][0]["names"], ["X"])
        self._neg("software.code_intelligence.python_global_mutation_scan", {"source": "x"})

        pms = self._ok("software.development_generation.pydantic_model_from_sample", {"class_name": "Item", "sample": {"id": 1, "name": "ok", "active": True}})
        self.assertTrue(pms["ast_valid"])
        self.assertEqual(pms["field_count"], 3)
        self._neg("software.development_generation.pydantic_model_from_sample", {"class_name": "A", "sample": {}})

        mop = self._ok("software.testing_debugging.mutation_operator_preview", {"source": "def ok(a, b):\n    return a == 1 and b < 5\n"})
        self.assertGreaterEqual(mop["mutant_count"], 3)
        self._neg("software.testing_debugging.mutation_operator_preview", {"source": "x"})

        rtg = self._ok("software.repository_management.release_tag_gap_audit", {"commits": ["feat: api", "fix: bug"], "proposed_bump": "patch"})
        self.assertEqual(rtg["required_bump"], "minor")
        self.assertFalse(rtg["bump_sufficient"])
        self._neg("software.repository_management.release_tag_gap_audit", {"commits": [], "proposed_bump": "minor"})

        cil = self._ok("software.code_intelligence.python_circular_import_lint", {"modules": {"a": "import b\n", "b": "import a\n"}})
        self.assertTrue(cil["has_cycle"])
        self._neg("software.code_intelligence.python_circular_import_lint", {"modules": {"only_one": "x=1\n"}})

        # 2. AI/ML (5)
        ptv = self._ok("ai_ml.data_engineering.prompt_template_var_extract", {"template": "Summarize {topic} for {audience}.", "variables": {"topic": "AST"}})
        self.assertFalse(ptv["ready_to_render"])
        self.assertEqual(ptv["missing_vars"], ["audience"])
        self._neg("ai_ml.data_engineering.prompt_template_var_extract", {"template": "plain text", "variables": {}})

        awd = self._ok("ai_ml.model_development.adamw_weight_decay_groups", {"param_names": ["attn.weight", "ln_1.weight", "proj.bias"]})
        self.assertEqual(awd["decay_params"], ["attn.weight"])
        self.assertEqual(len(awd["no_decay_params"]), 2)
        self._neg("ai_ml.model_development.adamw_weight_decay_groups", {"param_names": []})

        ckr = self._ok("ai_ml.evaluation.cohen_kappa_rater_agree", {"rater_a": ["yes", "no", "yes", "yes"], "rater_b": ["yes", "no", "yes", "yes"]})
        self.assertAlmostEqual(ckr["kappa"], 1.0)
        self._neg("ai_ml.evaluation.cohen_kappa_rater_agree", {"rater_a": ["a"], "rater_b": ["a", "b"]})

        pchs = self._ok("ai_ml.inference_deployment.prefix_cache_hit_savings", {"shared_prefix_tokens": 500, "request_total_tokens": [800, 800, 600]})
        self.assertEqual(pchs["saved_prefill_tokens"], 1000)
        self._neg("ai_ml.inference_deployment.prefix_cache_hit_savings", {"shared_prefix_tokens": 0, "request_total_tokens": [10]})

        hgc = self._ok("ai_ml.ai_research.hyperparam_grid_cartesian", {"param_grid": {"lr": [1e-3, 1e-4], "wd": [0.0, 0.1]}, "max_trials": 10})
        self.assertEqual(hgc["trial_count"], 4)
        self._neg("ai_ml.ai_research.hyperparam_grid_cartesian", {"param_grid": {}})

        # 3. Agents (5)
        srf = self._ok("agents.agent_construction.schema_required_field_lint", {"tool_schema": {"required": ["x", "ghost"], "properties": {"x": {"type": "string"}}}})
        self.assertFalse(srf["valid"])
        self.assertEqual(srf["missing_definitions"], ["ghost"])
        self._neg("agents.agent_construction.schema_required_field_lint", {"tool_schema": {}})

        sdc = self._ok("agents.agent_reasoning.subgoal_dependency_closure", {"target_goal": "ship", "dependencies": {"ship": ["test"], "test": ["build"], "build": []}})
        self.assertEqual(sdc["prerequisites"], ["build", "test"])
        self._neg("agents.agent_reasoning.subgoal_dependency_closure", {"target_goal": "missing", "dependencies": {"a": []}})

        cst = self._ok("agents.agent_collaboration.critic_severity_triage", {"findings": [{"severity": "warning", "message": "style"}]})
        self.assertTrue(cst["approved"])
        self.assertEqual(cst["warning_count"], 1)
        self._neg("agents.agent_collaboration.critic_severity_triage", {"findings": "bad"})

        sco = self._ok("agents.agent_memory_exec.semantic_chunk_overlap_slice", {"text": "one two three four five six seven", "chunk_words": 4, "overlap_words": 1})
        self.assertEqual(sco["chunk_count"], 2)
        self._neg("agents.agent_memory_exec.semantic_chunk_overlap_slice", {"text": "word", "chunk_words": 3, "overlap_words": 3})

        rbe = self._ok("agents.agent_reasoning.retry_budget_escalation", {"consecutive_failures": 3, "max_retries": 3, "fallbacks_remaining": 1})
        self.assertEqual(rbe["action"], "switch_fallback")
        self._neg("agents.agent_reasoning.retry_budget_escalation", {"consecutive_failures": -1, "max_retries": 0, "fallbacks_remaining": 0})

        # 4. Automation (5)
        cef = self._ok("automation.triggers_schedules.cron_expression_field_parse", {"cron_expr": "*/15 9-11 * * 1-5"})
        self.assertEqual(cef["minutes"], [0, 15, 30, 45])
        self.assertEqual(cef["hours"], [9, 10, 11])
        self._neg("automation.triggers_schedules.cron_expression_field_parse", {"cron_expr": "bad"})

        crs = self._ok("automation.workflow_orchestration.checkpoint_resume_slice", {"ordered_steps": ["a", "b", "c"], "completed_steps": ["a"]})
        self.assertEqual(crs["remaining_steps"], ["b", "c"])
        self._neg("automation.workflow_orchestration.checkpoint_resume_slice", {"ordered_steps": [], "completed_steps": []})

        wer = self._ok("automation.workflow_orchestration.webhook_event_route_match", {"event_topic": "billing.invoice.paid", "subscriptions": [{"target": "ledger", "pattern": "billing.*"}, {"target": "git", "pattern": "repo.*"}]})
        self.assertEqual(wer["matched_targets"], ["ledger"])
        self._neg("automation.workflow_orchestration.webhook_event_route_match", {"event_topic": "", "subscriptions": []})

        drw = self._ok("automation.reporting_notifications.digest_rollup_window", {"event_epochs": [10, 20, 75], "bucket_seconds": 60})
        self.assertEqual(drw["buckets"], {"0": 2, "60": 1})
        self._neg("automation.reporting_notifications.digest_rollup_window", {"event_epochs": [], "bucket_seconds": 0})

        qhd = self._ok("automation.triggers_schedules.quiet_hours_defer_calc", {"current_hour": 23, "quiet_start_hour": 22, "quiet_end_hour": 7})
        self.assertTrue(qhd["in_quiet_hours"])
        self.assertEqual(qhd["defer_hours"], 8)
        self._neg("automation.triggers_schedules.quiet_hours_defer_calc", {"current_hour": 99, "quiet_start_hour": 0, "quiet_end_hour": 5})

        # 5. Business (5)
        dol = self._ok("business.financial_modeling.operating_leverage_dol", {"revenue": 100000, "variable_costs": 40000, "fixed_costs": 30000, "revenue_change_pct": 10.0})
        self.assertAlmostEqual(dol["degree_operating_leverage"], 2.0)
        self.assertAlmostEqual(dol["projected_ebit_change_pct"], 20.0)
        self._neg("business.financial_modeling.operating_leverage_dol", {"revenue": 100, "variable_costs": 80, "fixed_costs": 50, "revenue_change_pct": 5})

        itd = self._ok("business.financial_modeling.inventory_turnover_dio", {"cogs": 365000, "begin_inventory": 40000, "end_inventory": 60000})
        self.assertAlmostEqual(itd["inventory_turnover"], 7.3)
        self.assertAlmostEqual(itd["days_sales_inventory"], 50.0)
        self._neg("business.financial_modeling.inventory_turnover_dio", {"cogs": 1000, "begin_inventory": 0, "end_inventory": 0})

        lfi = self._ok("business.invoicing_ops.late_fee_interest_calc", {"principal": 10000, "annual_rate_pct": 10.0, "days_past_due": 40, "grace_days": 5})
        self.assertEqual(lfi["chargeable_days"], 35)
        self.assertGreater(lfi["interest_fee"], 90.0)
        self._neg("business.invoicing_ops.late_fee_interest_calc", {"principal": 0, "annual_rate_pct": 5, "days_past_due": 1})

        tss = self._ok("business.planning_analytics.tam_sam_som_funnel", {"tam_usd": 1000000, "sam_usd": 200000, "som_usd": 20000})
        self.assertTrue(tss["valid_hierarchy"])
        self.assertAlmostEqual(tss["som_of_sam_pct"], 10.0)
        self._neg("business.planning_analytics.tam_sam_som_funnel", {"tam_usd": 0, "sam_usd": 0, "som_usd": 0})

        gmb = self._ok("business.planning_analytics.gross_margin_mix_bridge", {"prior_rev": 1000, "prior_cogs": 400, "curr_rev": 1200, "curr_cogs": 420})
        self.assertEqual(gmb["gm_change_bps"], 500)
        self._neg("business.planning_analytics.gross_margin_mix_bridge", {"prior_rev": 0, "prior_cogs": 0, "curr_rev": 0, "curr_cogs": 0})

        # 6. Communication (5)
        pvc = self._ok("communication.readability_clarity.passive_voice_clause_scan", {"text": "The tool was built by engineers and tested cleanly."})
        self.assertGreaterEqual(pvc["passive_count"], 1)
        self._neg("communication.readability_clarity.passive_voice_clause_scan", {"text": "hi"})

        ahf = self._ok("communication.accessibility_structure.aria_hidden_focus_check", {"html": "<div aria-hidden='true'><button>Trap</button></div>"})
        self.assertFalse(ahf["compliant"])
        self._neg("communication.accessibility_structure.aria_hidden_focus_check", {"html": "x"})

        hww = self._ok("communication.readability_clarity.hedging_weasel_word_audit", {"text": "This will maybe run kind of fast."})
        self.assertFalse(hww["clean"])
        self._neg("communication.readability_clarity.hedging_weasel_word_audit", {"text": "hi"})

        tcs = self._ok("communication.accessibility_structure.table_caption_scope_check", {"html": "<table><caption>Metrics</caption><thead><tr><th scope='col'>Name</th></tr></thead></table>"})
        self.assertTrue(tcs["compliant"])
        self._neg("communication.accessibility_structure.table_caption_scope_check", {"html": "<p>no table</p>"})

        wsb = self._ok("communication.readability_clarity.word_syllable_breakdown", {"text": "Extraordinary computational intelligence utilities."})
        self.assertGreater(wsb["polysyllabic_pct"], 50.0)
        self._neg("communication.readability_clarity.word_syllable_breakdown", {"text": "..."})

        # 7. Computer (5)
        buf = self._ok("computer.system_inspection.byte_unit_human_format", {"byte_count": 1024 * 1024})
        self.assertEqual(buf["iec"], "1.00 MiB")
        self.assertEqual(buf["si"], "1.05 MB")
        self._neg("computer.system_inspection.byte_unit_human_format", {"byte_count": -1})

        png_f = self.root / "fake.jpg"
        png_f.write_bytes(b"\x89PNG\r\n\x1a\n0000")
        emm = self._ok("computer.filesystem_utilities.extension_mismatch_magic", {"file_path": str(png_f)})
        self.assertEqual(emm["detected_format"], "png")
        self.assertFalse(emm["matches_extension"])
        self._neg("computer.filesystem_utilities.extension_mismatch_magic", {"file_path": str(self.root / "missing.bin")})

        stc = self._ok("computer.system_inspection.semver_toolchain_constraint", {"version": "3.12.4", "min_version": "3.11.0", "max_exclusive": "3.14.0"})
        self.assertTrue(stc["satisfied"])
        self._neg("computer.system_inspection.semver_toolchain_constraint", {"version": "abc", "min_version": "3.10.0"})

        p9_dir = self.root / "p9_tmp"
        (p9_dir / "empty_one").mkdir(parents=True, exist_ok=True)
        (p9_dir / "junk.tmp").write_bytes(b"12345")
        ezt = self._ok("computer.filesystem_utilities.empty_zero_tree_prune_dry", {"root_path": str(p9_dir)})
        self.assertEqual(ezt["candidate_count"], 2)
        self.assertEqual(ezt["reclaimable_bytes"], 5)
        self._neg("computer.filesystem_utilities.empty_zero_tree_prune_dry", {"root_path": "   "})

        cla = self._ok("computer.system_inspection.cpu_load_average_saturation", {"load_1m": 12.0, "load_5m": 8.0, "load_15m": 4.0, "logical_cores": 8})
        self.assertEqual(cla["status"], "overloaded")
        self.assertEqual(cla["trend"], "rising")
        self._neg("computer.system_inspection.cpu_load_average_saturation", {"load_1m": 1.0, "load_5m": 1.0, "load_15m": 1.0, "logical_cores": 0})

        # 8. Cybersecurity (5)
        jwa = self._ok("cybersecurity.policy_config.jwt_alg_none_weak_audit", {"header": {"alg": "none"}})
        self.assertFalse(jwa["acceptable"])
        self._neg("cybersecurity.policy_config.jwt_alg_none_weak_audit", {"header": {}})

        hil = self._ok("cybersecurity.static_secrets.hardcoded_ip_literal_scan", {"text": "host = '10.20.30.40'\nlocal = '127.0.0.1'"})
        self.assertEqual(hil["hardcoded_ips"], ["10.20.30.40"])
        self._neg("cybersecurity.static_secrets.hardcoded_ip_literal_scan", {"text": "short"})

        almt = self._ok("cybersecurity.integrity_logs.audit_log_monotonic_ts", {"timestamps_epoch": [100, 105, 90, 120]})
        self.assertFalse(almt["monotonic"])
        self.assertEqual(almt["regression_indices"], [2])
        self._neg("cybersecurity.integrity_logs.audit_log_monotonic_ts", {"timestamps_epoch": [100]})

        xsm = self._ok("cybersecurity.policy_config.x509_san_hostname_match", {"hostname": "api.omni.dev", "san_dns_names": ["*.omni.dev"]})
        self.assertTrue(xsm["matches"])
        self._neg("cybersecurity.policy_config.x509_san_hostname_match", {"hostname": "  ", "san_dns_names": ["*.omni.dev"]})

        yul = self._ok("cybersecurity.static_secrets.yaml_unsafe_load_ast_scan", {"source": "import yaml\nd = yaml.load(raw)\n"})
        self.assertFalse(yul["clean"])
        self._neg("cybersecurity.static_secrets.yaml_unsafe_load_ast_scan", {"source": "def ("})

        # 9. Data Science (5)
        cdm = self._ok("data_science.statistics_outliers.cosine_distance_matrix", {"vectors": [[1.0, 0.0], [0.0, 1.0]]})
        self.assertAlmostEqual(cdm["distance_matrix"][0][1], 1.0)
        self._neg("data_science.statistics_outliers.cosine_distance_matrix", {"vectors": [[0.0, 0.0], [1.0, 0.0]]})

        cdd = self._ok("data_science.tabular_formats.csv_delimiter_dialect_sniffer", {"sample_text": "col1;col2;col3\n1;2;3\n4;5;6\n"})
        self.assertEqual(cdd["delimiter"], ";")
        self.assertEqual(cdd["columns_first_row"], 3)
        self._neg("data_science.tabular_formats.csv_delimiter_dialect_sniffer", {"sample_text": "    "})

        snl = self._ok("data_science.forecasting_ml.seasonal_naive_lag_eval", {"train_history": [10, 20, 30, 40], "actual": [50], "forecast": [49], "season_lag": 1})
        self.assertTrue(snl["beats_naive_baseline"])
        self._neg("data_science.forecasting_ml.seasonal_naive_lag_eval", {"train_history": [10, 10], "actual": [10], "forecast": [10], "season_lag": 1})

        gli = self._ok("data_science.statistics_outliers.gini_lorenz_inequality", {"values": [10, 10, 10, 10]})
        self.assertAlmostEqual(gli["gini_coefficient"], 0.0)
        self._neg("data_science.statistics_outliers.gini_lorenz_inequality", {"values": [0, 0]})

        dcin = self._ok("data_science.tabular_formats.date_column_iso_normalize", {"raw_dates": ["12/27/2026", "2026/12/28", "2026-12-29"]})
        self.assertEqual(dcin["iso_dates"], ["2026-12-27", "2026-12-28", "2026-12-29"])
        self._neg("data_science.tabular_formats.date_column_iso_normalize", {"raw_dates": ["not-a-date"]})

        # 10. Design (5)
        wuc = self._ok("design.color_accessibility.wcag_ui_component_3to1", {"control_hex": "#767676", "surface_hex": "#FFFFFF"})
        self.assertTrue(wuc["passes_non_text_3_to_1"])
        self._neg("design.color_accessibility.wcag_ui_component_3to1", {"control_hex": "#FFF", "surface_hex": "#000"})

        sgs = self._ok("design.vector_layout.spacing_8pt_grid_snap", {"spacings_px": [8, 15, 24], "base_px": 8.0})
        self.assertEqual(sgs["snapped_px"], [8.0, 16.0, 24.0])
        self.assertEqual(sgs["off_grid_count"], 1)
        self._neg("design.vector_layout.spacing_8pt_grid_snap", {"spacings_px": [], "base_px": 1})

        iabc = self._ok("design.image_processing.image_aspect_bucket_classify", {"width_px": 1920, "height_px": 1080})
        self.assertEqual(iabc["orientation"], "landscape")
        self.assertEqual(iabc["nearest_ratio"], "16:9")
        self._neg("design.image_processing.image_aspect_bucket_classify", {"width_px": 0, "height_px": 10})

        spc = self._ok("design.vector_layout.svg_path_count_complexity", {"svg_text": "<svg><path d='M0 0'/><path d='M1 1'/></svg>"})
        self.assertEqual(spc["path_count"], 2)
        self.assertTrue(spc["lightweight"])
        self._neg("design.vector_layout.svg_path_count_complexity", {"svg_text": "<svg>"})

        chb = self._ok("design.color_accessibility.color_hex_rgb_hsl_batch", {"tokens": {"ink": "#111111", "paper": "#FBFBFA"}})
        self.assertIn("--ink-rgb: 17, 17, 17;", chb["css_block"])
        self._neg("design.color_accessibility.color_hex_rgb_hsl_batch", {"tokens": {}})

        # 11. DevOps (5)
        dnr = self._ok("devops.containers_iac.dockerfile_nonroot_user_check", {"dockerfile_text": "FROM python:3.12-slim\nUSER 10001\nCMD ['python']"})
        self.assertTrue(dnr["has_nonroot_user"])
        self._neg("devops.containers_iac.dockerfile_nonroot_user_check", {"dockerfile_text": "FROM"})

        sud = self._ok("devops.cicd_observability.sla_uptime_downtime_budget", {"availability_pct": 99.9})
        self.assertAlmostEqual(sud["monthly_downtime_minutes"], 43.2)
        self._neg("devops.cicd_observability.sla_uptime_downtime_budget", {"availability_pct": 10.0})

        aso = self._ok("devops.capacity_cost.autoscaler_step_oscillation", {"replica_counts": [2, 4, 2, 5, 2]})
        self.assertTrue(aso["thrashing_detected"])
        self._neg("devops.capacity_cost.autoscaler_step_oscillation", {"replica_counts": [2]})

        klr = self._ok("devops.containers_iac.k8s_liveness_readiness_diff", {"container_yaml": "name: api\nlivenessProbe: {}\nreadinessProbe: {}"})
        self.assertTrue(klr["properly_configured"])
        self._neg("devops.containers_iac.k8s_liveness_readiness_diff", {"container_yaml": "- list"})

        sit = self._ok("devops.capacity_cost.storage_iops_throughput_cap", {"io_kib": 64.0, "iops_limit": 3000, "throughput_cap_mib_s": 125.0})
        self.assertAlmostEqual(sit["effective_mib_s"], 125.0)
        self.assertEqual(sit["bottleneck"], "throughput_cap")
        self._neg("devops.capacity_cost.storage_iops_throughput_cap", {"io_kib": 1, "iops_limit": 1, "throughput_cap_mib_s": 1})

        # 12. Documents (5)
        hhs = self._ok("documents.markdown_html_text.heading_hierarchy_skip_lint", {"markdown": "# H1\n### H3 skipped H2\n"})
        self.assertFalse(hhs["valid"])
        self._neg("documents.markdown_html_text.heading_hierarchy_skip_lint", {"markdown": "no headings"})

        cdrp = self._ok("documents.archives_hashing.csv_duplicate_row_prune", {"csv_text": "id,name\n1,a\n1,a\n2,b\n"})
        self.assertEqual(cdrp["duplicates_removed"], 1)
        self._neg("documents.archives_hashing.csv_duplicate_row_prune", {"csv_text": "header_only"})

        (p9_dir / "doc.md").write_text("hi", encoding="utf-8")
        rltl = self._ok("documents.markdown_html_text.relative_link_target_lint", {"markdown": "[OK](doc.md) [Miss](missing.md)", "base_dir": str(p9_dir)})
        self.assertFalse(rltl["all_valid"])
        self.assertEqual(rltl["broken_links"], ["missing.md"])
        self._neg("documents.markdown_html_text.relative_link_target_lint", {"markdown": "[x](y)", "base_dir": "   "})

        cafh = self._ok("documents.archives_hashing.crc32_adler32_file_hash", {"payload": "omnicapability"})
        self.assertEqual(len(cafh["crc32_hex"]), 8)
        self._neg("documents.archives_hashing.crc32_adler32_file_hash", {"payload": ""})

        bce = self._ok("documents.markdown_html_text.blockquote_callout_extract", {"markdown": "> [!WARNING] Watch out\n> Body"})
        self.assertEqual(bce["callouts"][0]["kind"], "WARNING")
        self._neg("documents.markdown_html_text.blockquote_callout_extract", {"markdown": "plain quote"})

        # 13. Game Development (5)
        pda = self._ok("game.world_generation.poisson_2d_min_dist_audit", {"points": [[0, 0], [5, 0], [10, 0]], "min_dist": 4.0})
        self.assertTrue(pda["valid_scatter"])
        self._neg("game.world_generation.poisson_2d_min_dist_audit", {"points": [[0, 0]], "min_dist": 1.0})

        car = self._ok("game.gameplay_systems.cooldown_ability_rotation", {"abilities": [{"name": "ult", "damage": 100, "cooldown_sec": 3}, {"name": "slash", "damage": 25, "cooldown_sec": 1}], "duration_sec": 4})
        self.assertEqual(car["total_damage"], 250.0)
        self._neg("game.gameplay_systems.cooldown_ability_rotation", {"abilities": [], "duration_sec": 0})

        vtm = self._ok("game.assets_3d.vertex_triangle_manifold_check", {"vertex_count": 3, "faces": [[0, 1, 2]]})
        self.assertTrue(vtm["valid_mesh"])
        self._neg("game.assets_3d.vertex_triangle_manifold_check", {"vertex_count": 2, "faces": []})

        rrt = self._ok("game.roblox_tools.remoteevent_rate_throttle_sim", {"event_timestamps": [0.1, 0.2, 0.3, 0.4], "max_per_sec": 2})
        self.assertEqual(rrt["accepted_count"], 2)
        self.assertEqual(rrt["throttled_count"], 2)
        self._neg("game.roblox_tools.remoteevent_rate_throttle_sim", {"event_timestamps": [], "max_per_sec": 0})

        bcl = self._ok("game.vfx_animation.bezier_cubic_length_est", {"p0": [0, 0], "p1": [3, 0], "p2": [7, 0], "p3": [10, 0]})
        self.assertAlmostEqual(bcl["arc_length"], 10.0, places=2)
        self._neg("game.vfx_animation.bezier_cubic_length_est", {"p0": [0], "p1": [0], "p2": [0], "p3": [0]})

        # 14. Gaming Utilities (5)
        drf = self._ok("gaming.performance_telemetry.display_refresh_frame_cap", {"refresh_hz": 144})
        self.assertLess(drf["recommended_fps_cap"], 142)
        self._neg("gaming.performance_telemetry.display_refresh_frame_cap", {"refresh_hz": 10})

        dft = self._ok("gaming.performance_telemetry.dlss_frame_time_gain", {"native_frametime_ms": 20.0, "upscaled_frametime_ms": 10.0})
        self.assertAlmostEqual(dft["fps_gain_pct"], 100.0)
        self._neg("gaming.performance_telemetry.dlss_frame_time_gain", {"native_frametime_ms": 0.1, "upscaled_frametime_ms": 0.1})

        mtu = self._ok("gaming.network_diagnostics.mtu_mss_overhead_calc", {"link_type": "wireguard_ipv4"})
        self.assertEqual(mtu["recommended_mtu"], 1420)
        self._neg("gaming.network_diagnostics.mtu_mss_overhead_calc", {"link_type": "bad_link"})

        acp = self._ok("gaming.library_saves.achievement_completion_pct", {"games": [{"title": "Portal", "unlocked": 15, "total": 15}, {"title": "HalfLife", "unlocked": 5, "total": 15}]})
        self.assertEqual(acp["perfect_games"], ["Portal"])
        self._neg("gaming.library_saves.achievement_completion_pct", {"games": [{"title": "X", "unlocked": 5, "total": 2}]})

        mc = self._ok("gaming.performance_telemetry.mouse_cm360_sensitivity", {"dpi": 800, "in_game_sens": 1.0, "yaw_deg": 0.022})
        self.assertAlmostEqual(mc["edpi"], 800.0)
        self._neg("gaming.performance_telemetry.mouse_cm360_sensitivity", {"dpi": 10, "in_game_sens": 0})

        # 15. Mathematics (5)
        fib = self._ok("math.symbolic_calculus.fibonacci_lucas_matrix_exp", {"n": 10})
        self.assertEqual(fib["fibonacci_str"], "55")
        self.assertEqual(fib["lucas_str"], "123")
        self._neg("math.symbolic_calculus.fibonacci_lucas_matrix_exp", {"n": -1})

        hav = self._ok("math.numerical_geometry.haversine_great_circle_km", {"lat1": 0.0, "lon1": 0.0, "lat2": 0.0, "lon2": 1.0})
        self.assertAlmostEqual(hav["distance_km"], 111.195, places=1)
        self._neg("math.numerical_geometry.haversine_great_circle_km", {"lat1": 95.0, "lon1": 0.0, "lat2": 0.0, "lon2": 0.0})

        db = self._ok("math.engineering_units.decibel_power_voltage_gain", {"linear_ratio": 100.0, "quantity_kind": "power"})
        self.assertAlmostEqual(db["db"], 20.0)
        self._neg("math.engineering_units.decibel_power_voltage_gain", {"linear_ratio": 0.0, "quantity_kind": "power"})

        psd = self._ok("math.numerical_geometry.point_segment_distance_2d", {"p": [2.0, 3.0], "a": [0.0, 0.0], "b": [4.0, 0.0]})
        self.assertAlmostEqual(psd["distance"], 3.0)
        self.assertEqual(psd["closest_point"], [2.0, 0.0])
        self._neg("math.numerical_geometry.point_segment_distance_2d", {"p": [0], "a": [0], "b": [0]})

        cmb = self._ok("math.symbolic_calculus.combinatorics_ncr_npr", {"n": 5, "k": 2})
        self.assertEqual(cmb["n_choose_k_str"], "10")
        self.assertEqual(cmb["n_perm_k_str"], "20")
        self._neg("math.symbolic_calculus.combinatorics_ncr_npr", {"n": 3, "k": 5})

        # 16. Multimedia (5)
        st_wav = self.root / "stereo_p9.wav"
        _write_stereo_wav(st_wav)
        wcs = self._ok("multimedia.audio_dsp.wav_channel_split_balance", {"wav_path": str(st_wav)})
        self.assertEqual(wcs["channels"], 2)
        self.assertGreater(wcs["imbalance_db"], 4.0)
        self._neg("multimedia.audio_dsp.wav_channel_split_balance", {"wav_path": str(self.root / "no.wav")})

        gsh = self._ok("multimedia.video_planning.gop_segment_hls_calc", {"fps": 30, "segment_sec": 6, "duration_sec": 60})
        self.assertEqual(gsh["gop_frames"], 180)
        self.assertTrue(gsh["exact_frame_aligned"])
        self._neg("multimedia.video_planning.gop_segment_hls_calc", {"fps": 0, "segment_sec": 0, "duration_sec": 0})

        vcc = self._ok("multimedia.subtitles_captions.vtt_cue_clean_plain", {"caption_text": "WEBVTT\n\n00:00:01.000 --> 00:00:03.000\n<b>Hello</b> world.\n"})
        self.assertEqual(vcc["transcript"], "Hello world.")
        self._neg("multimedia.subtitles_captions.vtt_cue_clean_plain", {"caption_text": "WEBVTT\n\n00:01 --> 00:02\n"})

        nyq = self._ok("multimedia.audio_dsp.nyquist_alias_freq_fold", {"sample_rate_hz": 1000, "signal_hz": 700})
        self.assertTrue(nyq["is_aliased"])
        self.assertAlmostEqual(nyq["apparent_hz"], 300.0)
        self._neg("multimedia.audio_dsp.nyquist_alias_freq_fold", {"sample_rate_hz": 10, "signal_hz": -1})

        cpb = self._ok("multimedia.video_planning.color_primaries_bt709_check", {"target_profile": "sdr_bt709", "color_primaries": "bt709", "color_trc": "bt709", "colorspace": "bt709"})
        self.assertTrue(cpb["compliant"])
        self._neg("multimedia.video_planning.color_primaries_bt709_check", {"target_profile": "bad", "color_primaries": "x", "color_trc": "x", "colorspace": "x"})

        # 17. Productivity (5)
        upb = self._ok("productivity.personal_finance_home.unit_price_best_buy", {"options": [{"name": "Small", "price": 5.0, "quantity": 500, "unit": "g"}, {"name": "Bulk", "price": 12.0, "quantity": 2, "unit": "kg"}]})
        self.assertEqual(upb["best_value_name"], "Bulk")
        self._neg("productivity.personal_finance_home.unit_price_best_buy", {"options": [{"name": "X", "price": 1, "quantity": 1, "unit": "unknown"}]})

        fcs = self._ok("productivity.time_tasks.focus_context_switch_penalty", {"work_hours": 8.0, "concurrent_projects": 3, "interruptions_per_day": 4})
        self.assertGreater(fcs["lost_minutes_daily"], 0.0)
        self.assertLess(fcs["effective_focus_pct"], 100.0)
        self._neg("productivity.time_tasks.focus_context_switch_penalty", {"work_hours": 0, "concurrent_projects": 2, "interruptions_per_day": 1})

        odn = self._ok("productivity.writing_organization.obsidian_daily_note_scaffold", {"date_iso": "2026-12-27", "top_priorities": ["Verify Phase 9"]})
        self.assertEqual(odn["filename"], "2026-12-27.md")
        self.assertIn("- [ ] Verify Phase 9", odn["markdown"])
        self._neg("productivity.writing_organization.obsidian_daily_note_scaffold", {"date_iso": "2026", "top_priorities": []})

        cfy = self._ok("productivity.personal_finance_home.compound_fire_years", {"current_balance": 0, "monthly_contribution": 1000, "annual_return_pct": 0, "target_amount": 24000})
        self.assertEqual(cfy["months"], 24)
        self._neg("productivity.personal_finance_home.compound_fire_years", {"current_balance": 0, "monthly_contribution": 0, "annual_return_pct": 0, "target_amount": 0})

        ties = self._ok("productivity.time_tasks.timezone_ics_event_summary", {"events": [{"category": "deep_work", "minutes": 180}, {"category": "sync", "minutes": 60}]})
        self.assertAlmostEqual(ties["total_hours"], 4.0)
        self._neg("productivity.time_tasks.timezone_ics_event_summary", {"events": []})

        # 18. Reasoning (5)
        eds = self._ok("reasoning.search_graphs.edit_distance_similarity", {"str_a": "kitten", "str_b": "kittens"})
        self.assertEqual(eds["edit_distance"], 1)
        self.assertEqual(eds["common_prefix_len"], 6)
        self._neg("reasoning.search_graphs.edit_distance_similarity", {"str_a": "", "str_b": ""})

        g2b = self._ok("reasoning.constraints_lp.graph_2color_bipartite", {"nodes": ["A", "B", "C", "D"], "edges": [["A", "B"], ["C", "D"]]})
        self.assertTrue(g2b["is_bipartite"])
        self._neg("reasoning.constraints_lp.graph_2color_bipartite", {"nodes": ["A"], "edges": []})

        evpi = self._ok("reasoning.probabilistic_decision.expected_value_perfect_info", {"state_probs": [0.5, 0.5], "action_payoffs": {"safe": [10, 10], "risky": [30, -10]}})
        self.assertAlmostEqual(evpi["evpi"], 10.0)
        self._neg("reasoning.probabilistic_decision.expected_value_perfect_info", {"state_probs": [0.2, 0.2], "action_payoffs": {}})

        kut = self._ok("reasoning.search_graphs.kahns_unique_toposort_check", {"nodes": ["A", "B", "C"], "edges": [["A", "B"], ["B", "C"]]})
        self.assertTrue(kut["unique_order"])
        self._neg("reasoning.search_graphs.kahns_unique_toposort_check", {"nodes": [], "edges": []})

        iom = self._ok("reasoning.constraints_lp.interval_overlap_merge", {"intervals": [[1, 4], [3, 6], [8, 10]]})
        self.assertEqual(iom["merged_intervals"], [[1.0, 6.0], [8.0, 10.0]])
        self.assertAlmostEqual(iom["total_span"], 7.0)
        self._neg("reasoning.constraints_lp.interval_overlap_merge", {"intervals": [[5, 2]]})

        # 19. Research (5)
        dpn = self._ok("research.citations_literature.doi_prefix_url_normalize", {"doi_input": "doi:10.1000/182"})
        self.assertTrue(dpn["valid"])
        self.assertEqual(dpn["doi_url"], "https://doi.org/10.1000/182")
        self._neg("research.citations_literature.doi_prefix_url_normalize", {"doi_input": "short"})

        sm2 = self._ok("research.learning_pedagogy.sm2_interval_step_batch", {"cards": [{"id": "c1", "reps": 1, "interval_days": 1, "ef": 2.5, "quality": 5}, {"id": "c2", "reps": 3, "interval_days": 12, "ef": 2.5, "quality": 1}]})
        self.assertEqual(sm2["lapsed_ids"], ["c2"])
        self._neg("research.learning_pedagogy.sm2_interval_step_batch", {"cards": [{"id": "x", "reps": 0, "interval_days": 1, "ef": 2.5, "quality": 9}]})

        bm25 = self._ok("research.knowledge_synthesis.bm25_passage_rank", {"query": "sqlite discovery", "passages": ["fast hybrid sqlite fts5 discovery index", "watercolor landscape painting brush"]})
        self.assertEqual(bm25["top_index"], 0)
        self._neg("research.knowledge_synthesis.bm25_passage_rank", {"query": "...", "passages": ["a"]})

        brf = self._ok("research.citations_literature.bibtex_required_fields_lint", {"entry_type": "article", "fields": {"author": "Turing", "title": "On Computable Numbers", "year": "1936"}})
        self.assertFalse(brf["complete"])
        self.assertEqual(brf["missing_fields"], ["journal"])
        self._neg("research.citations_literature.bibtex_required_fields_lint", {"entry_type": "patent", "fields": {}})

        ca = self._ok("research.learning_pedagogy.cronbach_alpha_reliability", {"item_matrix": [[5, 5, 5], [4, 4, 4], [1, 1, 1], [2, 2, 2]]})
        self.assertAlmostEqual(ca["cronbach_alpha"], 1.0)
        self._neg("research.learning_pedagogy.cronbach_alpha_reliability", {"item_matrix": [[1, 1], [1, 1], [1, 1]]})

        # 20. Web Development (5)
        hho = self._ok("web.frontend_markup.html_heading_outline_lint", {"html": "<h1>Title</h1><h3>Skip</h3>"})
        self.assertFalse(hho["valid"])
        self.assertEqual(hho["skipped_jumps"], ["h1->h3"])
        self._neg("web.frontend_markup.html_heading_outline_lint", {"html": "<p>no headings</p>"})

        cct = self._ok("web.web_backend_apis.cache_control_ttl_eval", {"header_value": "public, max-age=60, s-maxage=3600"})
        self.assertTrue(cct["cdn_cacheable"])
        self.assertEqual(cct["cdn_ttl_s"], 3600)
        self._neg("web.web_backend_apis.cache_control_ttl_eval", {"header_value": "no"})

        jas = self._ok("web.seo_performance.jsonld_article_schema_lint", {"jsonld": {"headline": "Launch", "datePublished": "2026-12-27"}})
        self.assertFalse(jas["rich_result_eligible"])
        self.assertIn("author", jas["missing_properties"])
        self._neg("web.seo_performance.jsonld_article_schema_lint", {"jsonld": {}})

        abl = self._ok("web.frontend_markup.aria_button_vs_link_lint", {"html": "<div onclick='go()'>Bad</div><a>MissingHref</a>"})
        self.assertFalse(abl["accessible"])
        self.assertEqual(len(abl["violations"]), 2)
        self._neg("web.frontend_markup.aria_button_vs_link_lint", {"html": "x"})

        opc = self._ok("web.web_backend_apis.openapi_param_collision_check", {"path_template": "/orgs/{org_id}/tools/{tool_id}", "declared_path_params": ["org_id"]})
        self.assertFalse(opc["consistent"])
        self.assertEqual(opc["undeclared_in_template"], ["tool_id"])
        self._neg("web.web_backend_apis.openapi_param_collision_check", {"path_template": "/health", "declared_path_params": []})

    def test_902_verified_and_45_per_department_milestone(self) -> None:
        rep = verify_registry(self.client.registry)
        self.assertEqual(rep["integrity_failed"], 0)
        self.assertGreaterEqual(rep["verified_countable"], 902)
        stats = self.client.stats()
        for dept, cnt in stats["by_department_verified"].items():
            self.assertGreaterEqual(cnt, 45, msg=f"Department {dept} has only {cnt} verified tools.")
