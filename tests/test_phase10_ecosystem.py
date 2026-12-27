"""Phase 10 tests: 100 new verified native capabilities (1,002 verified countable, >=50/dept)."""

from __future__ import annotations

import hashlib
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from core.verification.verifier import verify_registry
from sdk.client import OmniClient


class TestPhase10Ecosystem(unittest.TestCase):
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

    def test_phase10_all_100_tools_and_negatives(self) -> None:
        # 1. Software (5)
        ees = self._ok("software.code_intelligence.python_empty_except_scan", {"source": "try:\n    x = 1\nexcept:\n    pass\n"})
        self.assertFalse(ees["clean"])
        self.assertEqual(ees["findings"][0]["kind"], "bare_except")
        self._neg("software.code_intelligence.python_empty_except_scan", {"source": "x"})

        ddl = self._ok("software.development_generation.dataclass_to_sql_ddl", {"table_name": "users", "columns": {"id": "int", "email": "str"}})
        self.assertIn("CREATE TABLE IF NOT EXISTS users", ddl["sql_ddl"])
        self.assertEqual(ddl["column_count"], 2)
        self._neg("software.development_generation.dataclass_to_sql_ddl", {"table_name": "users", "columns": {}})

        frb = self._ok("software.testing_debugging.flaky_retry_budget_sim", {"per_test_pass_prob": 0.99, "test_count": 100, "max_retries": 2})
        self.assertGreater(frb["suite_pass_with_retry_pct"], frb["suite_pass_no_retry_pct"])
        self._neg("software.testing_debugging.flaky_retry_budget_sim", {"per_test_pass_prob": 0.1, "test_count": 10, "max_retries": 1})

        css = self._ok("software.repository_management.conventional_scope_stats", {"subjects": ["feat(api): add route", "fix(ui): align button"]})
        self.assertEqual(css["total_parsed"], 2)
        self.assertEqual(css["by_type"]["feat"], 1)
        self._neg("software.repository_management.conventional_scope_stats", {"subjects": []})

        dfa = self._ok("software.code_intelligence.python_dataclass_frozen_audit", {"source": "@dataclass(frozen=True)\nclass A:\n    x: int\n@dataclass\nclass B:\n    y: str\n"})
        self.assertFalse(dfa["all_frozen"])
        self.assertEqual(dfa["unfrozen_classes"], ["B"])
        self._neg("software.code_intelligence.python_dataclass_frozen_audit", {"source": "x = 1"})

        # 2. AI/ML (5)
        cta = self._ok("ai_ml.data_engineering.chat_turn_alternation_lint", {"roles": ["system", "user", "assistant"]})
        self.assertTrue(cta["valid_alternation"])
        self.assertTrue(cta["ends_with_assistant"])
        self._neg("ai_ml.data_engineering.chat_turn_alternation_lint", {"roles": ["user"]})

        ltr = self._ok("ai_ml.model_development.lora_trainable_param_ratio", {"base_params_millions": 7000, "num_layers": 32, "d_model": 4096, "rank": 16, "adapted_matrices_per_layer": 4})
        self.assertGreater(ltr["lora_trainable_params"], 0)
        self.assertLess(ltr["trainable_pct"], 1.0)
        self._neg("ai_ml.model_development.lora_trainable_param_ratio", {"base_params_millions": 0, "num_layers": 1, "d_model": 64, "rank": 8, "adapted_matrices_per_layer": 2})

        pak = self._ok("ai_ml.evaluation.precision_at_k_recall_at_k", {"queries": [{"ranked_ids": ["a", "b", "c"], "relevant_ids": ["a", "c"]}], "k": 2})
        self.assertAlmostEqual(pak["precision_at_k"], 0.5)
        self.assertAlmostEqual(pak["recall_at_k"], 0.5)
        self._neg("ai_ml.evaluation.precision_at_k_recall_at_k", {"queries": [], "k": 3})

        stv = self._ok("ai_ml.inference_deployment.speculative_tree_verify_flops", {"gamma": 5, "avg_accepted_tokens": 3.2, "draft_overhead_ratio": 0.15})
        self.assertGreater(stv["net_wall_speedup"], 1.0)
        self._neg("ai_ml.inference_deployment.speculative_tree_verify_flops", {"gamma": 0, "avg_accepted_tokens": 1.0, "draft_overhead_ratio": 0.1})

        slc = self._ok("ai_ml.ai_research.scaling_law_chinchilla_tokens", {"model_params_billions": 7.0})
        self.assertAlmostEqual(slc["optimal_tokens_billions"], 140.0)
        self._neg("ai_ml.ai_research.scaling_law_chinchilla_tokens", {"model_params_billions": 0.0})

        # 3. Agents (5)
        spb = self._ok("agents.agent_construction.system_prompt_token_budget", {"context_limit": 8192, "system_tokens": 500, "tool_schema_tokens": 400, "memory_tokens": 300})
        self.assertTrue(spb["fits_with_headroom"])
        self.assertEqual(spb["remaining_tokens"], 6992)
        self._neg("agents.agent_construction.system_prompt_token_budget", {"context_limit": 100, "system_tokens": 10, "tool_schema_tokens": 10, "memory_tokens": 10})

        bsp = self._ok("agents.agent_reasoning.beam_search_prune_candidates", {"candidates": [{"id": "c1", "score": 0.9}, {"id": "c2", "score": 0.2}, {"id": "c3", "score": 0.7}], "beam_width": 2, "min_score": 0.5})
        self.assertEqual(bsp["surviving_ids"], ["c1", "c3"])
        self.assertEqual(bsp["pruned_count"], 1)
        self._neg("agents.agent_reasoning.beam_search_prune_candidates", {"candidates": [], "beam_width": 2, "min_score": 0.5})

        hpv = self._ok("agents.agent_collaboration.handoff_payload_validate", {"envelope": {"task_id": "T-1", "owner_role": "QA", "scope": "tests"}})
        self.assertFalse(hpv["valid"])
        self.assertEqual(hpv["missing_keys"], ["done_criteria"])
        self._neg("agents.agent_collaboration.handoff_payload_validate", {"envelope": {}})

        wmd = self._ok("agents.agent_memory_exec.working_memory_scratchpad_diff", {"before": {"a": 1, "b": 2}, "after": {"a": 1, "b": 3, "c": 4}})
        self.assertEqual(wmd["added"], ["c"])
        self.assertEqual(wmd["modified"], ["b"])
        self.assertTrue(wmd["changed"])
        self._neg("agents.agent_memory_exec.working_memory_scratchpad_diff", {"before": {}, "after": {}})

        tcb = self._ok("agents.agent_reasoning.tool_call_cycle_breaker", {"call_signatures": ["read:a", "read:a", "read:a"], "repeat_limit": 3})
        self.assertTrue(tcb["loop_detected"])
        self.assertEqual(tcb["offending_signature"], "read:a")
        self._neg("agents.agent_reasoning.tool_call_cycle_breaker", {"call_signatures": [], "repeat_limit": 2})

        # 4. Automation (5)
        bjc = self._ok("automation.triggers_schedules.backoff_jitter_cap_series", {"seed_key": "job-42", "attempts": 4, "base_ms": 100, "cap_ms": 1000})
        self.assertEqual(len(bjc["delays_ms"]), 4)
        self._neg("automation.triggers_schedules.backoff_jitter_cap_series", {"seed_key": "", "attempts": 3, "base_ms": 100, "cap_ms": 500})

        fas = self._ok("automation.workflow_orchestration.fanin_all_settled_summary", {"branches": [{"id": "b1", "status": "completed"}, {"id": "b2", "status": "failed"}]})
        self.assertEqual(fas["succeeded_count"], 1)
        self.assertEqual(fas["failed_ids"], ["b2"])
        self._neg("automation.workflow_orchestration.fanin_all_settled_summary", {"branches": []})

        dcb = self._ok("automation.workflow_orchestration.dag_critical_bottleneck_slack", {"tasks": [{"id": "A", "duration": 4}, {"id": "B", "duration": 2, "deps": ["A"]}, {"id": "C", "duration": 5, "deps": ["A"]}]})
        self.assertEqual(dcb["makespan"], 9.0)
        self.assertIn("C", dcb["zero_slack_tasks"])
        self.assertGreater(dcb["slack_by_task"]["B"], 0.0)
        self._neg("automation.workflow_orchestration.dag_critical_bottleneck_slack", {"tasks": []})

        wds = self._ok("automation.reporting_notifications.webhook_delivery_slo_rate", {"deliveries": [{"status_code": 200, "latency_ms": 40}, {"status_code": 502, "latency_ms": 120}]})
        self.assertAlmostEqual(wds["success_rate_pct"], 50.0)
        self.assertEqual(wds["dead_letter_count"], 1)
        self._neg("automation.reporting_notifications.webhook_delivery_slo_rate", {"deliveries": []})

        dbc = self._ok("automation.triggers_schedules.debounce_burst_coalesce", {"event_epochs": [1.0, 1.2, 1.4, 5.0], "debounce_seconds": 1.0})
        self.assertEqual(dbc["dispatched_epochs"], [2.4, 6.0])
        self.assertEqual(dbc["coalesced_count"], 2)
        self._neg("automation.triggers_schedules.debounce_burst_coalesce", {"event_epochs": [], "debounce_seconds": 1.0})

        # 5. Business (5)
        npv = self._ok("business.financial_modeling.npv_profile_discount_curve", {"cashflows": [-1000, 400, 400, 400], "rates_pct": [0, 5, 15]})
        self.assertEqual(len(npv["npv_by_rate"]), 3)
        self.assertGreaterEqual(npv["positive_rates_count"], 2)
        self._neg("business.financial_modeling.npv_profile_discount_curve", {"cashflows": [-100], "rates_pct": [5]})

        cms = self._ok("business.financial_modeling.contribution_margin_sensitivity", {"unit_price": 50.0, "unit_variable_cost": 20.0, "units_sold": 100})
        self.assertAlmostEqual(cms["unit_cm"], 30.0)
        self.assertAlmostEqual(cms["total_cm"], 3000.0)
        self._neg("business.financial_modeling.contribution_margin_sensitivity", {"unit_price": 0.0, "unit_variable_cost": 1.0, "units_sold": 1})

        arb = self._ok("business.invoicing_ops.aging_receivables_buckets", {"invoices": [{"amount": 1000, "days_overdue": 0}, {"amount": 500, "days_overdue": 120}]})
        self.assertAlmostEqual(arb["total_receivables"], 1500.0)
        self.assertAlmostEqual(arb["over_90_pct"], 33.33)
        self._neg("business.invoicing_ops.aging_receivables_buckets", {"invoices": []})

        smn = self._ok("business.planning_analytics.saas_magic_number_eval", {"curr_q_rev": 150000, "prev_q_rev": 100000, "prev_q_sm_spend": 200000})
        self.assertAlmostEqual(smn["magic_number"], 1.0)
        self._neg("business.planning_analytics.saas_magic_number_eval", {"curr_q_rev": 10, "prev_q_rev": 5, "prev_q_sm_spend": 0})

        ctd = self._ok("business.financial_modeling.cap_table_dilution_round", {"pre_money_usd": 8000000, "new_investment_usd": 2000000, "founder_ownership_pct": 60.0})
        self.assertAlmostEqual(ctd["investor_pct"], 20.0)
        self.assertAlmostEqual(ctd["post_round_founder_pct"], 48.0)
        self._neg("business.financial_modeling.cap_table_dilution_round", {"pre_money_usd": 0, "new_investment_usd": 100, "founder_ownership_pct": 50})

        # 6. Communication (5)
        cbd = self._ok("communication.readability_clarity.cliche_buzzword_detector", {"text": "Let us leverage synergy to move the needle."})
        self.assertFalse(cbd["clean"])
        self.assertIn("synergy", cbd["flagged_buzzwords"])
        self._neg("communication.readability_clarity.cliche_buzzword_detector", {"text": "ok"})

        com = self._ok("communication.accessibility_structure.color_only_meaning_lint", {"text": "Click the green button to continue."})
        self.assertFalse(com["compliant"])
        self._neg("communication.accessibility_structure.color_only_meaning_lint", {"text": "short"})

        lsf = self._ok("communication.readability_clarity.long_sentence_split_flag", {"text": "One two three four five six seven eight nine ten eleven twelve.", "max_words": 8})
        self.assertFalse(lsf["clean"])
        self._neg("communication.readability_clarity.long_sentence_split_flag", {"text": "short", "max_words": 10})

        hld = self._ok("communication.accessibility_structure.html_lang_dir_validate", {"html": '<html lang="en" dir="ltr"><body>Hi</body></html>'})
        self.assertTrue(hld["compliant"])
        self.assertFalse(self._ok("communication.accessibility_structure.html_lang_dir_validate", {"html": "<html><body>Hi</body></html>"})["compliant"])
        self._neg("communication.accessibility_structure.html_lang_dir_validate", {"html": "x"})

        lpv = self._ok("communication.readability_clarity.list_parallel_verb_audit", {"markdown": "- Building tools\n- Testing workflows\n- Running audits"})
        self.assertEqual(lpv["item_count"], 3)
        self.assertTrue(lpv["parallel_consistent"])
        self._neg("communication.readability_clarity.list_parallel_verb_audit", {"markdown": "no list"})

        # 7. Computer (5)
        uhd = self._ok("computer.system_inspection.uptime_human_duration", {"seconds": 90065})
        self.assertEqual(uhd["days"], 1)
        self.assertEqual(uhd["hours"], 1)
        self.assertEqual(uhd["minutes"], 1)
        self._neg("computer.system_inspection.uptime_human_duration", {"seconds": -5})

        scan_dir = self.root / "dup_scan"
        (scan_dir / "a").mkdir(parents=True)
        (scan_dir / "b").mkdir(parents=True)
        (scan_dir / "a" / "same.txt").write_text("1", encoding="utf-8")
        (scan_dir / "b" / "same.txt").write_text("2", encoding="utf-8")
        dfc = self._ok("computer.filesystem_utilities.duplicate_filename_collision_scan", {"root_path": str(scan_dir)})
        self.assertEqual(dfc["collision_count"], 1)
        self._neg("computer.filesystem_utilities.duplicate_filename_collision_scan", {"root_path": "   "})

        mpa = self._ok("computer.system_inspection.memory_page_align_calc", {"requested_bytes": 5000, "page_bytes": 4096})
        self.assertEqual(mpa["pages_used"], 2)
        self.assertEqual(mpa["aligned_bytes"], 8192)
        self._neg("computer.system_inspection.memory_page_align_calc", {"requested_bytes": 100, "page_bytes": 1234})

        gus = self._ok("computer.filesystem_utilities.gitignore_untracked_sim", {"patterns": ["*.log", "dist/"], "paths": ["app.py", "debug.log", "dist/out.js"]})
        self.assertEqual(gus["tracked_paths"], ["app.py"])
        self.assertEqual(len(gus["ignored_paths"]), 2)
        self._neg("computer.filesystem_utilities.gitignore_untracked_sim", {"patterns": [], "paths": ["a.py"]})

        prc = self._ok("computer.system_inspection.port_range_conflict_check", {"services": [{"name": "api", "port": 8080}, {"name": "ui", "port": 8080}, {"name": "web", "port": 80}]})
        self.assertFalse(prc["conflict_free"])
        self.assertIn(8080, prc["conflicting_ports"])
        self.assertIn(80, prc["privileged_ports"])
        self._neg("computer.system_inspection.port_range_conflict_check", {"services": []})

        # 8. Cybersecurity (5)
        s3 = self._ok("cybersecurity.policy_config.s3_bucket_public_acl_lint", {"bucket_policy": {"acl": "public-read", "encrypted": False}})
        self.assertFalse(s3["private_secure"])
        self._neg("cybersecurity.policy_config.s3_bucket_public_acl_lint", {"bucket_policy": {}})

        aws = self._ok("cybersecurity.static_secrets.aws_access_key_pattern_scan", {"text": "AWS_KEY=AKIAIOSFODNN7EXAMPLE"})
        self.assertFalse(aws["clean"])
        self.assertEqual(aws["hit_count"], 1)
        self._neg("cybersecurity.static_secrets.aws_access_key_pattern_scan", {"text": "hi"})

        mdir = self.root / "manifest_dir"
        mdir.mkdir()
        (mdir / "ok.txt").write_text("hello", encoding="utf-8")
        h_ok = hashlib.sha256(b"hello").hexdigest()
        mdv = self._ok("cybersecurity.integrity_logs.sha256_manifest_drift_verify", {"root_path": str(mdir), "expected_hashes": {"ok.txt": h_ok, "gone.txt": "abc"}})
        self.assertFalse(mdv["intact"])
        self.assertEqual(mdv["missing_files"], ["gone.txt"])
        self._neg("cybersecurity.integrity_logs.sha256_manifest_drift_verify", {"root_path": str(mdir), "expected_hashes": {}})

        ppn = self._ok("cybersecurity.policy_config.password_policy_nist_check", {"min_length": 12, "checks_breach_list": True, "max_attempts_rate_limited": True, "forces_periodic_expiry": False})
        self.assertTrue(ppn["nist_aligned"])
        self._neg("cybersecurity.policy_config.password_policy_nist_check", {"min_length": 0, "checks_breach_list": True, "max_attempts_rate_limited": True, "forces_periodic_expiry": False})

        shs = self._ok("cybersecurity.static_secrets.subprocess_shell_true_scan", {"source": "import subprocess\nsubprocess.run('echo hi', shell=True)\n"})
        self.assertFalse(shs["clean"])
        self.assertEqual(len(shs["findings"]), 1)
        self._neg("cybersecurity.static_secrets.subprocess_shell_true_scan", {"source": "x"})

        # 9. Data Science (5)
        mad = self._ok("data_science.statistics_outliers.mahalanobis_1d_robust_mad", {"values": [10, 11, 10, 12, 9, 100]})
        self.assertEqual(mad["outlier_indices"], [5])
        self._neg("data_science.statistics_outliers.mahalanobis_1d_robust_mad", {"values": [1, 2]})

        jfd = self._ok("data_science.tabular_formats.json_flatten_dotpath", {"payload": {"user": {"name": "Ada", "roles": ["admin"]}}})
        self.assertEqual(jfd["flattened"]["user.name"], "Ada")
        self.assertEqual(jfd["flattened"]["user.roles[0]"], "admin")
        self._neg("data_science.tabular_formats.json_flatten_dotpath", {"payload": {}})

        edw = self._ok("data_science.forecasting_ml.exponential_decay_weights", {"n_observations": 5, "decay_lambda": 0.5})
        self.assertAlmostEqual(sum(edw["weights"]), 1.0, places=4)
        self.assertGreater(edw["latest_to_oldest_ratio"], 1.0)
        self._neg("data_science.forecasting_ml.exponential_decay_weights", {"n_observations": 1, "decay_lambda": 0.5})

        was = self._ok("data_science.statistics_outliers.wasserstein_1d_distance", {"sample_u": [1.0, 2.0, 3.0], "sample_v": [3.0, 4.0, 5.0]})
        self.assertAlmostEqual(was["wasserstein_distance"], 2.0)
        self._neg("data_science.statistics_outliers.wasserstein_1d_distance", {"sample_u": [1.0], "sample_v": [2.0]})

        cca = self._ok("data_science.tabular_formats.csv_column_type_coerce_audit", {"csv_text": "id,score\n1,9.5\n2,bad\n", "expected_types": {"id": "int", "score": "float"}})
        self.assertFalse(cca["valid"])
        self.assertEqual(cca["row_count"], 2)
        self._neg("data_science.tabular_formats.csv_column_type_coerce_audit", {"csv_text": "a", "expected_types": {}})

        # 10. Design (5)
        ctp = self._ok("design.color_accessibility.complementary_triadic_palette", {"seed_hex": "#3366CC"})
        self.assertTrue(ctp["complementary"].startswith("#"))
        self.assertEqual(len(ctp["complementary"]), 7)
        self._neg("design.color_accessibility.complementary_triadic_palette", {"seed_hex": "#FFF"})

        grl = self._ok("design.vector_layout.golden_ratio_layout_split", {"container_px": 1024, "gap_px": 24})
        self.assertAlmostEqual(grl["main_px"] + grl["sidebar_px"], 1000.0, places=1)
        self._neg("design.vector_layout.golden_ratio_layout_split", {"container_px": 100, "gap_px": 0})

        img_p = self.root / "sample.png"
        Image.new("RGB", (400, 200), "#ffffff").save(img_p)
        tfd = self._ok("design.image_processing.image_thumbnail_fit_dims", {"image_path": str(img_p), "max_w": 100, "max_h": 100})
        self.assertEqual(tfd["orig_size"], [400, 200])
        self.assertEqual(tfd["fit_size"], [100, 50])
        self._neg("design.image_processing.image_thumbnail_fit_dims", {"image_path": "", "max_w": 50, "max_h": 50})

        wam = self._ok("design.color_accessibility.wcag_aa_aaa_matrix", {"palette": {"bg": "#FFFFFF", "ink": "#111111"}})
        self.assertGreaterEqual(len(wam["aaa_pairs"]), 1)
        self._neg("design.color_accessibility.wcag_aa_aaa_matrix", {"palette": {"only": "#FFFFFF"}})

        bsp_css = self._ok("design.vector_layout.css_box_shadow_parse_tokens", {"shadow_css": "0 1px 2px rgba(0,0,0,0.06)"})
        self.assertTrue(bsp_css["restrained_editorial"])
        self._neg("design.vector_layout.css_box_shadow_parse_tokens", {"shadow_css": "px"})

        # 11. DevOps (5)
        k8s = self._ok("devops.containers_iac.k8s_resource_limits_ratio", {"cpu_request": "250m", "cpu_limit": "500m", "memory_request": "128Mi", "memory_limit": "256Mi"})
        self.assertEqual(k8s["qos_class"], "Burstable")
        self.assertAlmostEqual(k8s["cpu_ratio"], 2.0)
        self._neg("devops.containers_iac.k8s_resource_limits_ratio", {"cpu_request": "500m", "cpu_limit": "100m", "memory_request": "128Mi", "memory_limit": "256Mi"})

        ots = self._ok("devops.cicd_observability.otel_span_duration_summary", {"spans": [{"service": "api", "duration_ms": 20}, {"service": "db", "duration_ms": 110, "status": "ERROR"}]})
        self.assertEqual(ots["slowest_service"], "db")
        self.assertEqual(ots["error_count"], 1)
        self._neg("devops.cicd_observability.otel_span_duration_summary", {"spans": []})

        svo = self._ok("devops.capacity_cost.spot_vs_ondemand_savings", {"ondemand_hourly": 1.0, "spot_hourly": 0.4, "node_count": 10, "spot_fraction": 0.5})
        self.assertAlmostEqual(svo["savings_pct"], 30.0)
        self._neg("devops.capacity_cost.spot_vs_ondemand_savings", {"ondemand_hourly": 0.5, "spot_hourly": 1.0, "node_count": 2})

        csd = self._ok("devops.containers_iac.compose_service_depends_dag", {"services": {"web": ["api"], "api": ["db"], "db": []}})
        self.assertFalse(csd["has_cycle"])
        self.assertEqual(csd["startup_order"], ["db", "api", "web"])
        self._neg("devops.containers_iac.compose_service_depends_dag", {"services": {}})

        cmr = self._ok("devops.cicd_observability.canary_metric_regression_gate", {"baseline_error_rate": 0.005, "canary_error_rate": 0.03, "baseline_p99_ms": 100, "canary_p99_ms": 110})
        self.assertEqual(cmr["decision"], "rollback")
        self._neg("devops.cicd_observability.canary_metric_regression_gate", {"baseline_error_rate": 2.0, "canary_error_rate": 0.0, "baseline_p99_ms": 100, "canary_p99_ms": 100})

        # 12. Documents (5)
        mfe = self._ok("documents.markdown_html_text.markdown_frontmatter_extract", {"markdown": "---\ntitle: Spec\nstatus: verified\n---\n# Heading\nBody"})
        self.assertTrue(mfe["has_frontmatter"])
        self.assertEqual(mfe["metadata"]["title"], "Spec")
        self._neg("documents.markdown_html_text.markdown_frontmatter_extract", {"markdown": "   "})

        fle = self._ok("documents.archives_hashing.file_line_ending_normalize_preview", {"text": "a\r\nb\nc", "target": "lf"})
        self.assertTrue(fle["mixed"])
        self.assertEqual(fle["normalized"], "a\nb\nc")
        self._neg("documents.archives_hashing.file_line_ending_normalize_preview", {"text": "", "target": "lf"})

        wmc = self._ok("documents.markdown_html_text.wiki_to_md_link_convert", {"markdown": "See [[Design Doc#Tokens|Tokens]] here."})
        self.assertEqual(wmc["links_converted"], 1)
        self.assertIn("[Tokens](Design%20Doc.md#tokens)", wmc["converted_markdown"])
        self._neg("documents.markdown_html_text.wiki_to_md_link_convert", {"markdown": "  "})

        icp = self._ok("documents.archives_hashing.ini_config_parse_audit", {"ini_text": "[db]\nhost=localhost\nhost=127.0.0.1\n"})
        self.assertEqual(len(icp["duplicate_keys"]), 1)
        self._neg("documents.archives_hashing.ini_config_parse_audit", {"ini_text": "   "})

        toc = self._ok("documents.markdown_html_text.table_of_contents_generate", {"markdown": "# Intro\n```py\n# Ignored\n```\n## Details"})
        self.assertEqual(toc["heading_count"], 2)
        self.assertNotIn("Ignored", toc["toc_markdown"])
        self._neg("documents.markdown_html_text.table_of_contents_generate", {"markdown": "  "})

        # 13. Game Development (5)
        pvn = self._ok("game.world_generation.perlin_value_noise_grid", {"width": 8, "height": 8, "seed": 7})
        self.assertEqual(len(pvn["grid"]), 8)
        self.assertGreaterEqual(pvn["min_value"], 0.0)
        self.assertLessEqual(pvn["max_value"], 1.0)
        self._neg("game.world_generation.perlin_value_noise_grid", {"width": 1, "height": 1})

        xpl = self._ok("game.gameplay_systems.xp_level_curve_table", {"max_level": 10, "base_xp": 100.0, "exponent": 1.5})
        self.assertEqual(len(xpl["levels"]), 10)
        self.assertGreater(xpl["total_xp_to_cap"], 0)
        self._neg("game.gameplay_systems.xp_level_curve_table", {"max_level": 1})

        abb = self._ok("game.assets_3d.aabb_bounding_box_vertices", {"vertices": [[0, 0, 0], [2, 4, 6]]})
        self.assertEqual(abb["center"], [1.0, 2.0, 3.0])
        self._neg("game.assets_3d.aabb_bounding_box_vertices", {"vertices": []})

        lgs = self._ok("game.roblox_tools.luau_global_strict_check", {"luau_source": "local x = 1\nwait(1)\n"})
        self.assertFalse(lgs["clean"])
        self.assertFalse(lgs["has_strict_directive"])
        self.assertEqual(len(lgs["deprecated_calls"]), 1)
        self._neg("game.roblox_tools.luau_global_strict_check", {"luau_source": "  "})

        svf = self._ok("game.economy_balancing.sink_vs_faucet_inflation", {"faucets_daily": 1000.0, "sinks_daily": 600.0, "active_players": 500})
        self.assertEqual(svf["regime"], "inflationary")
        self._neg("game.economy_balancing.sink_vs_faucet_inflation", {"faucets_daily": 0.0, "sinks_daily": 10.0, "active_players": 1})

        # 14. Gaming Utilities (5)
        fob = self._ok("gaming.performance_telemetry.frametime_onepct_jitter_budget", {"frametimes_ms": [8.0, 8.2, 8.1, 25.0], "target_hz": 120.0})
        self.assertGreater(fob["avg_fps"], fob["one_pct_low_fps"])
        self.assertEqual(fob["budget_miss_count"], 1)
        self._neg("gaming.performance_telemetry.frametime_onepct_jitter_budget", {"frametimes_ms": [10.0]})

        tid = self._ok("gaming.network_diagnostics.tickrate_interp_delay_ms", {"tickrate_hz": 128, "ping_ms": 40, "interp_ratio": 2})
        self.assertAlmostEqual(tid["tick_interval_ms"], 7.812, places=2)
        self._neg("gaming.network_diagnostics.tickrate_interp_delay_ms", {"tickrate_hz": 0, "ping_ms": 20})

        ssc = self._ok("gaming.library_saves.save_slot_checksum_compare", {"slot_a_text": "hp=100;gold=50", "slot_b_text": "hp=100;gold=99"})
        self.assertFalse(ssc["identical"])
        self.assertEqual(ssc["first_diff_offset"], 12)
        self._neg("gaming.library_saves.save_slot_checksum_compare", {"slot_a_text": "", "slot_b_text": "a"})

        gpw = self._ok("gaming.performance_telemetry.gpu_power_perf_per_watt", {"samples": [{"label": "stock", "fps": 120, "watts": 200}, {"label": "undervolt", "fps": 117, "watts": 150}]})
        self.assertEqual(gpw["most_efficient_label"], "undervolt")
        self._neg("gaming.performance_telemetry.gpu_power_perf_per_watt", {"samples": []})

        arf = self._ok("gaming.performance_telemetry.aspect_ratio_fov_convert", {"hfov_source_deg": 90.0, "source_aspect": 16.0 / 9.0, "target_aspect": 21.0 / 9.0})
        self.assertGreater(arf["hfov_target_deg"], 90.0)
        self._neg("gaming.performance_telemetry.aspect_ratio_fov_convert", {"hfov_source_deg": 180.0, "source_aspect": 1.77, "target_aspect": 2.33})

        # 15. Mathematics (5)
        pse = self._ok("math.symbolic_calculus.prime_sieve_eratosthenes", {"limit": 30})
        self.assertEqual(pse["count"], 10)
        self.assertEqual(pse["largest_prime"], 29)
        self._neg("math.symbolic_calculus.prime_sieve_eratosthenes", {"limit": 1})

        dca = self._ok("math.numerical_geometry.dot_cross_angle_3d", {"a": [1, 0, 0], "b": [0, 1, 0]})
        self.assertAlmostEqual(dca["angle_deg"], 90.0)
        self.assertEqual(dca["cross"], [0.0, 0.0, 1.0])
        self._neg("math.numerical_geometry.dot_cross_angle_3d", {"a": [0, 0, 0], "b": [1, 0, 0]})

        siu = self._ok("math.engineering_units.si_unit_prefix_scale", {"value": 2.5, "from_prefix": "G", "to_prefix": "M"})
        self.assertAlmostEqual(siu["converted_value"], 2500.0)
        self._neg("math.engineering_units.si_unit_prefix_scale", {"value": 1.0, "from_prefix": "foo", "to_prefix": "k"})

        li2 = self._ok("math.numerical_geometry.line_intersection_2d", {"p1": [0, 0], "p2": [2, 2], "p3": [0, 2], "p4": [2, 0]})
        self.assertTrue(li2["intersects_segments"])
        self.assertEqual(li2["point"], [1.0, 1.0])
        self._neg("math.numerical_geometry.line_intersection_2d", {"p1": [0, 0], "p2": [0, 0], "p3": [1, 1], "p4": [2, 2]})

        phe = self._ok("math.symbolic_calculus.polynomial_horner_eval", {"coefficients": [2, 0, -1], "x": 3.0})
        self.assertAlmostEqual(phe["value"], 17.0)
        self.assertAlmostEqual(phe["derivative_value"], 12.0)
        self._neg("math.symbolic_calculus.polynomial_horner_eval", {"coefficients": [], "x": 1.0})

        # 16. Multimedia (5)
        rla = self._ok("multimedia.audio_dsp.rms_loudness_lufs_approx", {"samples": [0.5, -0.5, 0.5, -0.5]})
        self.assertAlmostEqual(rla["crest_factor_db"], 0.0, places=2)
        self._neg("multimedia.audio_dsp.rms_loudness_lufs_approx", {"samples": []})

        fts = self._ok("multimedia.video_planning.frame_timecode_smpte_convert", {"frame_index": 1800, "fps": 30})
        self.assertEqual(fts["timecode"], "00:01:00:00")
        self._neg("multimedia.video_planning.frame_timecode_smpte_convert", {"frame_index": -1, "fps": 30})

        scs = self._ok("multimedia.subtitles_captions.srt_cue_split_merge_check", {"srt_text": "1\n00:00:01,000 --> 00:00:03,000\nHello world\n\n2\n00:00:02,500 --> 00:00:04,000\nOverlap\n"})
        self.assertFalse(scs["clean"])
        self._neg("multimedia.subtitles_captions.srt_cue_split_merge_check", {"srt_text": "bad"})

        csb = self._ok("multimedia.video_planning.chroma_subsampling_bandwidth", {"width": 1920, "height": 1080, "fps": 60, "bit_depth": 10, "chroma": "4:2:2"})
        self.assertAlmostEqual(csb["bits_per_pixel"], 20.0)
        self.assertGreater(csb["raw_gbps"], 2.0)
        self._neg("multimedia.video_planning.chroma_subsampling_bandwidth", {"width": 1920, "height": 1080, "fps": 60, "bit_depth": 9, "chroma": "4:2:2"})

        fio = self._ok("multimedia.audio_dsp.fade_in_out_envelope_samples", {"samples": [1.0, 1.0, 1.0, 1.0], "fade_in_samples": 2, "fade_out_samples": 2, "curve": "linear"})
        self.assertLess(fio["faded_samples"][0], 1.0)
        self._neg("multimedia.audio_dsp.fade_in_out_envelope_samples", {"samples": [1.0], "fade_in_samples": 1, "fade_out_samples": 1})

        # 17. Productivity (5)
        lep = self._ok("productivity.personal_finance_home.loan_emi_extra_payoff", {"principal": 100000.0, "annual_rate_pct": 6.0, "months": 360, "extra_monthly": 200.0})
        self.assertGreater(lep["months_saved"], 0)
        self.assertGreater(lep["interest_saved"], 0.0)
        self._neg("productivity.personal_finance_home.loan_emi_extra_payoff", {"principal": 0.0, "annual_rate_pct": 5.0, "months": 12, "extra_monthly": 0.0})

        saw = self._ok("productivity.time_tasks.streak_adherence_weekly_pct", {"completed_days": [True, True, False, True, True, True]})
        self.assertEqual(saw["longest_streak"], 3)
        self.assertEqual(saw["current_streak"], 3)
        self._neg("productivity.time_tasks.streak_adherence_weekly_pct", {"completed_days": []})

        rtw = self._ok("productivity.writing_organization.reading_time_wpm_est", {"text": "word " * 120, "wpm": 240})
        self.assertEqual(rtw["word_count"], 120)
        self.assertEqual(rtw["estimated_seconds"], 30)
        self._neg("productivity.writing_organization.reading_time_wpm_est", {"text": "   ", "wpm": 200})

        bev = self._ok("productivity.personal_finance_home.budget_envelope_variance", {"envelopes": [{"category": "Groceries", "planned": 400, "actual": 450}, {"category": "Rent", "planned": 1500, "actual": 1500}]})
        self.assertEqual(bev["overspent_categories"], ["Groceries"])
        self.assertAlmostEqual(bev["net_remaining"], -50.0)
        self._neg("productivity.personal_finance_home.budget_envelope_variance", {"envelopes": []})

        mcc = self._ok("productivity.time_tasks.meeting_cost_calculator", {"attendee_count": 6, "duration_minutes": 60, "avg_hourly_rate": 80.0, "recurrences_per_year": 50})
        self.assertAlmostEqual(mcc["single_meeting_cost"], 480.0)
        self.assertAlmostEqual(mcc["annualized_cost"], 24000.0)
        self._neg("productivity.time_tasks.meeting_cost_calculator", {"attendee_count": 0, "duration_minutes": 30, "avg_hourly_rate": 50})

        # 18. Reasoning (5)
        dsp = self._ok("reasoning.search_graphs.dijkstra_shortest_path", {"edges": [{"from": "S", "to": "A", "weight": 2}, {"from": "A", "to": "T", "weight": 3}, {"from": "S", "to": "T", "weight": 10}], "source": "S", "target": "T"})
        self.assertTrue(dsp["reachable"])
        self.assertEqual(dsp["path"], ["S", "A", "T"])
        self.assertAlmostEqual(dsp["total_cost"], 5.0)
        self._neg("reasoning.search_graphs.dijkstra_shortest_path", {"edges": [{"from": "A", "to": "B", "weight": -1}], "source": "A", "target": "B"})

        k01 = self._ok("reasoning.constraints_lp.knapsack_zero_one_dp", {"items": [{"name": "laptop", "weight": 3, "value": 4}, {"name": "cam", "weight": 2, "value": 3}, {"name": "book", "weight": 1, "value": 1}], "capacity": 4})
        self.assertEqual(k01["max_value"], 5.0)
        self._neg("reasoning.constraints_lp.knapsack_zero_one_dp", {"items": [], "capacity": 5})

        ecm = self._ok("reasoning.probabilistic_decision.entropy_conditional_mi", {"joint_matrix": [[0.5, 0.0], [0.0, 0.5]]})
        self.assertAlmostEqual(ecm["h_x_bits"], 1.0)
        self.assertAlmostEqual(ecm["mutual_information_bits"], 1.0)
        self._neg("reasoning.probabilistic_decision.entropy_conditional_mi", {"joint_matrix": []})

        ufc = self._ok("reasoning.search_graphs.union_find_components", {"nodes": ["a", "b", "c", "d"], "edges": [["a", "b"], ["c", "d"]]})
        self.assertEqual(ufc["component_count"], 2)
        self._neg("reasoning.search_graphs.union_find_components", {"nodes": [], "edges": []})

        npe = self._ok("reasoning.probabilistic_decision.nash_pure_equilibrium_two_p", {"payoff_row": [[3, 0], [5, 1]], "payoff_col": [[3, 5], [0, 1]]})
        self.assertTrue(npe["has_pure_equilibrium"])
        self.assertEqual(npe["equilibria"][0]["row"], 1)
        self.assertEqual(npe["equilibria"][0]["col"], 1)
        self._neg("reasoning.probabilistic_decision.nash_pure_equilibrium_two_p", {"payoff_row": [[1]], "payoff_col": [[1, 2]]})

        # 19. Research (5)
        isb = self._ok("research.citations_literature.isbn_ten_thirteen_validate", {"isbn": "0-306-40615-2"})
        self.assertTrue(isb["valid"])
        self.assertEqual(isb["isbn13"], "9780306406157")
        self._neg("research.citations_literature.isbn_ten_thirteen_validate", {"isbn": "123456789"})

        bvt = self._ok("research.learning_pedagogy.bloom_verb_taxonomy_tag", {"objective": "Design and validate an autonomous runtime architecture."})
        self.assertEqual(bvt["highest_tier"], "Create")
        self._neg("research.learning_pedagogy.bloom_verb_taxonomy_tag", {"objective": "ok"})

        cd2 = self._ok("research.knowledge_synthesis.cohens_d_two_sample", {"group_a": [10.0, 11.0, 9.0], "group_b": [15.0, 16.0, 14.0]})
        self.assertEqual(cd2["magnitude"], "large")
        self._neg("research.knowledge_synthesis.cohens_d_two_sample", {"group_a": [1.0, 1.0], "group_b": [1.0, 1.0]})

        apa = self._ok("research.citations_literature.apa_in_text_cite_format", {"authors": ["Turing", "Shannon"], "year": 1950, "page": "44"})
        self.assertEqual(apa["parenthetical"], "(Turing & Shannon, 1950, p. 44)")
        self._neg("research.citations_literature.apa_in_text_cite_format", {"authors": [], "year": 2020})

        cpr = self._ok("research.learning_pedagogy.concept_prereq_readiness", {"prereqs": {"calculus": ["algebra"], "ml": ["calculus"]}, "mastered": ["algebra"]})
        self.assertEqual(cpr["ready_next"], ["calculus"])
        self.assertEqual(cpr["locked"], ["ml"])
        self._neg("research.learning_pedagogy.concept_prereq_readiness", {"prereqs": {}, "mastered": []})

        # 20. Web Development (5)
        fal = self._ok("web.frontend_markup.form_autocomplete_attr_lint", {"html": '<form><input type="email" name="mail"></form>'})
        self.assertFalse(fal["clean"])
        self.assertEqual(fal["input_count"], 1)
        self._neg("web.frontend_markup.form_autocomplete_attr_lint", {"html": "x"})

        cps = self._ok("web.web_backend_apis.cursor_pagination_slice", {"items": [{"id": "1"}, {"id": "2"}, {"id": "3"}], "limit": 2, "after_id": "1"})
        self.assertEqual([it["id"] for it in cps["page"]], ["2", "3"])
        self.assertFalse(cps["has_more"])
        self._neg("web.web_backend_apis.cursor_pagination_slice", {"items": [], "limit": 2})

        ccsb = self._ok("web.seo_performance.critical_css_size_budget", {"css": "/* c */\nbody {\n  margin: 0;\n}"})
        self.assertTrue(ccsb["within_budget"])
        self.assertLess(ccsb["minified_bytes"], ccsb["raw_bytes"])
        self._neg("web.seo_performance.critical_css_size_budget", {"css": "  "})

        dmv = self._ok("web.frontend_markup.dark_mode_css_vars_pair", {"light_tokens": {"bg": "#fff"}, "dark_tokens": {"bg": "#111"}})
        self.assertEqual(dmv["token_count"], 1)
        self.assertIn('[data-theme="dark"]', dmv["css"])
        self._neg("web.frontend_markup.dark_mode_css_vars_pair", {"light_tokens": {"bg": "#fff"}, "dark_tokens": {}})

        jwt = self._ok("web.web_backend_apis.jwt_claims_time_window_check", {"claims": {"exp": 2000, "nbf": 1000, "iat": 1000}, "now_epoch": 1500})
        self.assertTrue(jwt["valid"])
        self.assertAlmostEqual(jwt["ttl_remaining_seconds"], 500.0)
        self._neg("web.web_backend_apis.jwt_claims_time_window_check", {"claims": {}})

    def test_1002_verified_and_50_per_department_milestone(self) -> None:
        rep = verify_registry(self.client.registry)
        self.assertEqual(rep["integrity_failed"], 0)
        self.assertGreaterEqual(rep["verified_countable"], 1002)
        stats = self.client.stats()
        for dept, cnt in stats["by_department_verified"].items():
            self.assertGreaterEqual(cnt, 50, msg=f"Department {dept} has only {cnt} verified tools.")
