"""Phase 11 tests: 100 new verified native capabilities (1,102 verified countable, >=55/dept) & Draft-7 schema hardening."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from PIL import Image

from core.schema import ToolSpec, validate_json_schema
from core.verification.verifier import verify_registry
from factory.pipeline import ToolFactory
from registry.fingerprint import check_potential_duplicate
from sdk.client import OmniClient


class TestPhase11Ecosystem(unittest.TestCase):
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

    def test_hardened_schema_and_factory_synthesis(self) -> None:
        schema = {
            "type": "object",
            "required": ["prob", "tags", "meta"],
            "properties": {
                "prob": {"type": "number", "exclusiveMinimum": 0, "exclusiveMaximum": 1},
                "tags": {"type": "array", "uniqueItems": True},
                "meta": {"type": "object", "minProperties": 1, "maxProperties": 2},
            },
        }
        self.assertEqual(validate_json_schema({"prob": 0.5, "tags": ["a", "b"], "meta": {"k": 1}}, schema), [])
        self.assertTrue(validate_json_schema({"prob": 1.0, "tags": ["a"], "meta": {"k": 1}}, schema))
        self.assertTrue(validate_json_schema({"prob": 0.5, "tags": ["a", "a"], "meta": {"k": 1}}, schema))
        self.assertTrue(validate_json_schema({"prob": 0.5, "tags": ["a"], "meta": {}}, schema))
        self.assertTrue(validate_json_schema({"prob": 0.5, "tags": ["a"], "meta": {"a": 1, "b": 2, "c": 3}}, schema))

        spec = ToolSpec(
            tool_id="software.test.schema_gate_check",
            name="Schema Gate Check",
            category="software",
            subcategory="testing_debugging",
            description="Test exclusive boundary synthesis",
            input_schema={"type": "object", "required": ["x"], "properties": {"x": {"type": "number", "exclusiveMinimum": 0, "exclusiveMaximum": 10}}},
            output_schema={"type": "object"},
        )
        cases = self.client.factory.synthesize_negative_cases(spec)
        self.assertIn({"x": 0}, cases)
        self.assertIn({"x": 10}, cases)

    def test_phase11_all_100_tools_and_negatives(self) -> None:
        # 1. Software (5)
        brl = self._ok("software.code_intelligence.python_broad_raise_lint", {"source": "def f():\n    raise Exception('bad')\n"})
        self.assertFalse(brl["clean"])
        self.assertEqual(brl["findings"][0]["exception"], "Exception")
        self._neg("software.code_intelligence.python_broad_raise_lint", {"source": "  "})

        ezg = self._ok("software.development_generation.env_var_schema_ts_gen", {"variables": [{"name": "PORT", "type": "port"}, {"name": "API_URL", "type": "url", "optional": True}]})
        self.assertEqual(ezg["field_count"], 2)
        self.assertIn("z.coerce.number()", ezg["zod_schema"])
        self._neg("software.development_generation.env_var_schema_ts_gen", {"variables": []})

        psi = self._ok("software.testing_debugging.property_shrink_interval_steps", {"failing_value": 64, "lower_bound": 0})
        self.assertIn(32, psi["candidates"])
        self.assertEqual(psi["candidates"][-1], 0)
        self._neg("software.testing_debugging.property_shrink_interval_steps", {"failing_value": 5, "lower_bound": 5})

        gds = self._ok("software.repository_management.git_diff_stat_totals", {"diff_text": "+++ b/app.py\n+line1\n+line2\n-old1\n"})
        self.assertEqual(gds["files_changed"], 1)
        self.assertEqual(gds["total_insertions"], 2)
        self.assertEqual(gds["total_deletions"], 1)
        self._neg("software.repository_management.git_diff_stat_totals", {"diff_text": "x"})

        sbs = self._ok("software.code_intelligence.python_shadow_builtin_scan", {"source": "def fn(list):\n    id = 4\n    return id\n"})
        self.assertFalse(sbs["clean"])
        self.assertGreaterEqual(len(sbs["shadows"]), 2)
        self._neg("software.code_intelligence.python_shadow_builtin_scan", {"source": "   "})

        # 2. AI/ML (5)
        ais = self._ok("ai_ml.data_engineering.alpaca_instruct_schema_lint", {"records": [{"instruction": "Summarize", "output": "Short summary"}, {"instruction": "Echo", "output": "Echo"}]})
        self.assertFalse(ais["clean"])
        self.assertEqual(ais["invalid_indices"], [1])
        self._neg("ai_ml.data_engineering.alpaca_instruct_schema_lint", {"records": []})

        fam = self._ok("ai_ml.model_development.flash_attention_memory_savings", {"batch_size": 2, "num_heads": 32, "seq_len": 4096})
        self.assertGreater(fam["reduction_factor"], 100.0)
        self._neg("ai_ml.model_development.flash_attention_memory_savings", {"batch_size": 0, "num_heads": 8, "seq_len": 128})

        bsc = self._ok("ai_ml.evaluation.brier_score_calibration", {"probs": [0.9, 0.1, 0.8], "labels": [1, 0, 1]})
        self.assertLess(bsc["brier_score"], 0.03)
        self.assertGreater(bsc["brier_skill_score"], 0.8)
        self._neg("ai_ml.evaluation.brier_score_calibration", {"probs": [1.5, 0.2], "labels": [1, 0]})

        tpa = self._ok("ai_ml.inference_deployment.tensor_parallel_allreduce_comm", {"tp_degree": 4, "hidden_size": 4096, "num_layers": 32, "link_gbps": 200.0})
        self.assertGreater(tpa["comm_ms_per_token"], 0.0)
        self._neg("ai_ml.inference_deployment.tensor_parallel_allreduce_comm", {"tp_degree": 1, "hidden_size": 512, "num_layers": 4, "link_gbps": 100.0})

        esp = self._ok("ai_ml.ai_research.early_stopping_patience_eval", {"val_losses": [1.2, 0.9, 0.91, 0.92, 0.93], "patience": 2, "min_delta": 0.01})
        self.assertTrue(esp["stopped"])
        self.assertEqual(esp["best_epoch"], 1)
        self._neg("ai_ml.ai_research.early_stopping_patience_eval", {"val_losses": [1.0], "patience": 2})

        # 3. Game Development (5)
        cac = self._ok("game.world_generation.cellular_automata_cave_step", {"grid": [[1, 1, 1, 1], [1, 0, 0, 1], [1, 0, 1, 1], [1, 1, 1, 1]]})
        self.assertEqual(len(cac["next_grid"]), 4)
        self._neg("game.world_generation.cellular_automata_cave_step", {"grid": [[1, 1], [1, 1]]})

        pob = self._ok("game.vfx_animation.particle_overdraw_budget", {"active_particles": 1000, "quad_size_px": 120.0, "screen_w": 1920, "screen_h": 1080, "target_fps": 60.0})
        self.assertTrue(pob["high_overdraw_risk"])
        self._neg("game.vfx_animation.particle_overdraw_budget", {"active_particles": 10, "quad_size_px": 0, "screen_w": 1920, "screen_h": 1080, "target_fps": 60})

        aoi = self._ok("game.multiplayer_infra.interest_management_aoi_grid", {"entities": [{"id": "p1", "x": 0, "y": 0}, {"id": "p2", "x": 5, "y": 5}, {"id": "p3", "x": 200, "y": 200}], "radius": 20.0})
        self.assertEqual(aoi["nearby_pairs"], 1)
        self.assertEqual(aoi["naive_pairs"], 3)
        self._neg("game.multiplayer_infra.interest_management_aoi_grid", {"entities": [{"id": "only", "x": 0, "y": 0}], "radius": 10.0})

        chc = self._ok("game.gameplay_systems.cooldown_haste_cdr_scaling", {"base_cooldown_s": 10.0, "ability_haste": 100.0})
        self.assertAlmostEqual(chc["effective_cooldown_s"], 5.0)
        self.assertAlmostEqual(chc["equivalent_cdr_pct"], 50.0)
        self._neg("game.gameplay_systems.cooldown_haste_cdr_scaling", {"base_cooldown_s": 0.0, "ability_haste": 50.0})

        rrs = self._ok("game.roblox_tools.roblox_remoteevent_payload_size", {"payload_bytes": 512, "fires_per_sec": 20.0, "recipient_count": 10})
        self.assertFalse(rrs["exceeds_50kb_soft_limit"])
        self._neg("game.roblox_tools.roblox_remoteevent_payload_size", {"payload_bytes": 0, "fires_per_sec": 1, "recipient_count": 1})

        # 4. Web Development (5)
        cia = self._ok("web.frontend_markup.csp_inline_script_audit", {"html": "<script>alert(1)</script><button onclick='go()'>Go</button>"})
        self.assertFalse(cia["strict_csp_ready"])
        self.assertEqual(cia["inline_scripts_missing_nonce"], 1)
        self._neg("web.frontend_markup.csp_inline_script_audit", {"html": "   "})

        cvo = self._ok("web.web_backend_apis.cors_vary_origin_cache_check", {"headers": {"Access-Control-Allow-Origin": "https://app.example"}})
        self.assertFalse(cvo["safe"])
        self._neg("web.web_backend_apis.cors_vary_origin_cache_check", {"headers": {}})

        faq = self._ok("web.seo_performance.jsonld_faqpage_schema_build", {"faqs": [{"question": "Is it free?", "answer": "Yes, Apache-2.0 open source."}]})
        self.assertEqual(faq["item_count"], 1)
        self.assertIn("FAQPage", faq["script_tag"])
        self._neg("web.seo_performance.jsonld_faqpage_schema_build", {"faqs": []})

        wer = self._ok("web.web_backend_apis.webhook_exponential_retry_plan", {"status_code": 429, "attempt": 1, "base_seconds": 5.0, "max_seconds": 60.0, "retry_after_header": 20.0})
        self.assertTrue(wer["should_retry"])
        self.assertAlmostEqual(wer["wait_seconds"], 20.0)
        self._neg("web.web_backend_apis.webhook_exponential_retry_plan", {"status_code": 99, "attempt": 0, "base_seconds": 1.0, "max_seconds": 10.0})

        tsh = self._ok("web.frontend_markup.table_scope_headers_lint", {"html": "<table><thead><tr><th scope='col'>Name</th><th>Score</th></tr></thead></table>"})
        self.assertFalse(tsh["compliant"])
        self.assertEqual(tsh["missing_scope_count"], 1)
        self._neg("web.frontend_markup.table_scope_headers_lint", {"html": "<div>not a table</div>"})

        # 5. Productivity (5)
        rvb = self._ok("productivity.personal_finance_home.rent_vs_buy_horizon_compare", {"monthly_rent": 2200.0, "home_price": 400000.0, "down_payment_pct": 20.0, "mortgage_rate_pct": 6.0, "years": 10})
        self.assertIn(rvb["favorable_choice"], ("buy", "rent"))
        self._neg("productivity.personal_finance_home.rent_vs_buy_horizon_compare", {"monthly_rent": 0, "home_price": 100000, "down_payment_pct": 20, "mortgage_rate_pct": 5, "years": 5})

        teb = self._ok("productivity.time_tasks.time_entry_billable_rollup", {"entries": [{"project": "Core", "minutes": 90, "billable": True}, {"project": "Admin", "minutes": 30, "billable": False}], "hourly_rate": 100.0})
        self.assertAlmostEqual(teb["utilization_pct"], 75.0)
        self.assertAlmostEqual(teb["invoice_total"], 150.0)
        self._neg("productivity.time_tasks.time_entry_billable_rollup", {"entries": [], "hourly_rate": 100.0})

        gad = self._ok("productivity.writing_organization.grocery_aisle_dedup_merge", {"items": [{"name": "Tomato", "qty": 2, "unit": "pcs", "aisle": "Produce"}, {"name": "tomato", "qty": 3, "unit": "pcs", "aisle": "Produce"}]})
        self.assertEqual(gad["unique_count"], 1)
        self.assertAlmostEqual(gad["consolidated"][0]["qty"], 5.0)
        self._neg("productivity.writing_organization.grocery_aisle_dedup_merge", {"items": []})

        ekt = self._ok("productivity.personal_finance_home.electricity_kwh_tier_bill", {"kwh_used": 350.0, "tiers": [{"limit_kwh": 200, "rate": 0.10}, {"limit_kwh": 500, "rate": 0.20}], "fixed_charge": 15.0})
        self.assertAlmostEqual(ekt["energy_charge"], 50.0)
        self.assertAlmostEqual(ekt["total_bill"], 65.0)
        self._neg("productivity.personal_finance_home.electricity_kwh_tier_bill", {"kwh_used": -10, "tiers": [{"limit_kwh": 100, "rate": 0.1}], "fixed_charge": 0})

        fow = self._ok("productivity.writing_organization.flash_outline_word_targets", {"total_words": 1000, "sections": [{"title": "Intro", "weight": 1}, {"title": "Body", "weight": 3}, {"title": "Outro", "weight": 1}]})
        self.assertEqual(fow["sum_allocated"], 1000)
        self._neg("productivity.writing_organization.flash_outline_word_targets", {"total_words": 50, "sections": [{"title": "Intro", "weight": 1}]})

        # 6. Agents (5)
        tsf = self._ok("agents.agent_construction.tool_schema_token_footprint", {"tool_specs": [{"name": "a.b", "description": "demo tool"}]})
        self.assertEqual(tsf["tool_count"], 1)
        self.assertGreater(tsf["estimated_tokens"], 5)
        self._neg("agents.agent_construction.tool_schema_token_footprint", {"tool_specs": []})

        rcg = self._ok("agents.agent_reasoning.reflection_critique_gate", {"checks": [{"name": "tests", "passed": True, "critical": True}, {"name": "lint", "passed": False, "critical": True}], "attempt": 1, "max_attempts": 3})
        self.assertEqual(rcg["decision"], "revise")
        self._neg("agents.agent_reasoning.reflection_critique_gate", {"checks": [], "attempt": 1, "max_attempts": 2})

        sfs = self._ok("agents.agent_collaboration.subagent_fanout_shard_plan", {"tasks": [{"id": "t1", "cost": 10}, {"id": "t2", "cost": 5}, {"id": "t3", "cost": 5}], "worker_count": 2})
        self.assertAlmostEqual(sfs["max_shard_cost"], 10.0)
        self._neg("agents.agent_collaboration.subagent_fanout_shard_plan", {"tasks": [], "worker_count": 2})

        mtg = self._ok("agents.agent_memory_exec.memory_ttl_gc_sweep", {"entries": [{"key": "tmp", "expires_at": 100}, {"key": "pin", "expires_at": 100, "pinned": True}], "now_epoch": 200})
        self.assertEqual(mtg["evicted_keys"], ["tmp"])
        self.assertEqual(mtg["retained_keys"], ["pin"])
        self._neg("agents.agent_memory_exec.memory_ttl_gc_sweep", {"entries": [], "now_epoch": 10})

        mnc = self._ok("agents.agent_construction.mcp_tool_name_collision_check", {"tool_names": ["Read_File", "read_file"]})
        self.assertFalse(mnc["clean"])
        self.assertEqual(len(mnc["collisions"]), 1)
        self._neg("agents.agent_construction.mcp_tool_name_collision_check", {"tool_names": []})

        # 7. Automation (5)
        cdc = self._ok("automation.triggers_schedules.cron_dow_dom_conflict_audit", {"cron_expr": "0 9 1 * 1"})
        self.assertTrue(cdc["has_dom_dow_or_pitfall"])
        self._neg("automation.triggers_schedules.cron_dow_dom_conflict_audit", {"cron_expr": "bad"})

        whs = self._ok("automation.workflow_orchestration.webhook_payload_hmac_sign", {"secret": "mysecret", "timestamp_epoch": 1700000000, "payload": '{"ok":true}'})
        self.assertTrue(whs["signature_header"].startswith("t=1700000000,v1="))
        self.assertEqual(len(whs["v1_hex"]), 64)
        self._neg("automation.workflow_orchestration.webhook_payload_hmac_sign", {"secret": "   ", "timestamp_epoch": 100, "payload": "{}"})

        pes = self._ok("automation.reporting_notifications.pager_escalation_schedule", {"roster": ["alice", "bob", "carol"], "shift_days": 7, "day_offset": 8})
        self.assertEqual(pes["primary"], "bob")
        self.assertEqual(pes["secondary"], "carol")
        self._neg("automation.reporting_notifications.pager_escalation_schedule", {"roster": ["only_one"], "shift_days": 7, "day_offset": 0})

        ibc = self._ok("automation.workflow_orchestration.idempotent_batch_chunk_keys", {"run_id": "run-9", "items": [1, 2, 3, 4, 5], "chunk_size": 2})
        self.assertEqual(ibc["chunk_count"], 3)
        self.assertEqual(len(ibc["chunks"][0]["idempotency_key"]), 24)
        self._neg("automation.workflow_orchestration.idempotent_batch_chunk_keys", {"run_id": "  ", "items": [1], "chunk_size": 2})

        chp = self._ok("automation.triggers_schedules.circuit_halfopen_probe_eval", {"probe_outcomes": [True, True], "required_consecutive_ok": 2})
        self.assertEqual(chp["next_state"], "closed")
        self._neg("automation.triggers_schedules.circuit_halfopen_probe_eval", {"probe_outcomes": [], "required_consecutive_ok": 1})

        # 8. Data Science (5)
        fe = self._ok("data_science.statistics_outliers.fisher_exact_two_by_two", {"a": 8, "b": 2, "c": 1, "d": 9})
        self.assertLess(fe["p_value_two_sided"], 0.01)
        self.assertGreater(fe["odds_ratio"], 10.0)
        self._neg("data_science.statistics_outliers.fisher_exact_two_by_two", {"a": 0, "b": 0, "c": 0, "d": 0})

        jfc = self._ok("data_science.tabular_formats.jsonl_schema_field_coverage", {"jsonl_text": '{"id": 1, "tag": "x"}\n{"id": 2, "tag": null}\n'})
        self.assertEqual(jfc["record_count"], 2)
        self.assertAlmostEqual(jfc["fields"]["tag"]["non_null_pct"], 50.0)
        self._neg("data_science.tabular_formats.jsonl_schema_field_coverage", {"jsonl_text": "   "})

        prts = self._ok("data_science.forecasting_ml.precision_recall_threshold_sweep", {"scores": [0.9, 0.8, 0.2, 0.1], "labels": [1, 1, 0, 0]})
        self.assertAlmostEqual(prts["best_f1"], 1.0)
        self._neg("data_science.forecasting_ml.precision_recall_threshold_sweep", {"scores": [0.5], "labels": [1, 0]})

        hle = self._ok("data_science.statistics_outliers.huber_location_estimator", {"values": [10.0, 10.5, 9.5, 10.2, 500.0]})
        self.assertLess(hle["huber_mean"], hle["sample_mean"])
        self.assertGreaterEqual(hle["downweighted_count"], 1)
        self._neg("data_science.statistics_outliers.huber_location_estimator", {"values": [1.0, 2.0]})

        pcc = self._ok("data_science.tabular_formats.pivot_crosstab_counts", {"row_labels": ["A", "A", "B"], "col_labels": ["X", "Y", "X"]})
        self.assertEqual(pcc["grand_total"], 3)
        self.assertEqual(pcc["row_totals"]["A"], 2)
        self._neg("data_science.tabular_formats.pivot_crosstab_counts", {"row_labels": ["A"], "col_labels": ["X", "Y"]})

        # 9. Research (5)
        ax = self._ok("research.citations_literature.arxiv_id_parse_normalize", {"arxiv_id": "arXiv:2303.08774v2"})
        self.assertTrue(ax["valid"])
        self.assertEqual(ax["year"], 2023)
        self._neg("research.citations_literature.arxiv_id_parse_normalize", {"arxiv_id": "not-an-arxiv-id"})

        fema = self._ok("research.knowledge_synthesis.fixed_effect_meta_analysis", {"studies": [{"effect": 0.5, "se": 0.1}, {"effect": 0.7, "se": 0.1}]})
        self.assertAlmostEqual(fema["pooled_effect"], 0.6, places=4)
        self._neg("research.knowledge_synthesis.fixed_effect_meta_analysis", {"studies": [{"effect": 0.5, "se": 0.0}, {"effect": 0.7, "se": 0.1}]})

        fgv = self._ok("research.learning_pedagogy.flesch_grade_vocabulary_gap", {"text": "Deterministic canonicalization eliminates nondeterministic artifacts."})
        self.assertIn("canonicalization", fgv["candidate_terms"])
        self._neg("research.learning_pedagogy.flesch_grade_vocabulary_gap", {"text": "short"})

        ban = self._ok("research.citations_literature.bibtex_author_initials_norm", {"author_field": "Shannon, Claude E. and Alan Mathison Turing"})
        self.assertEqual(ban["author_count"], 2)
        self.assertEqual(ban["normalized_authors"][0], "Shannon, C. E.")
        self._neg("research.citations_literature.bibtex_author_initials_norm", {"author_field": "   "})

        pbe = self._ok("research.knowledge_synthesis.publication_bias_egger_slope", {"studies": [{"effect": 0.3, "se": 0.05}, {"effect": 0.4, "se": 0.1}, {"effect": 0.9, "se": 0.3}]})
        self.assertIn("egger_intercept", pbe)
        self._neg("research.knowledge_synthesis.publication_bias_egger_slope", {"studies": [{"effect": 0.3, "se": 0.1}, {"effect": 0.4, "se": 0.1}]})

        # 10. Design (5)
        olr = self._ok("design.color_accessibility.oklch_lightness_ramp_gen", {"seed_hex": "#1B365D", "steps": 5})
        self.assertEqual(olr["step_count"], 5)
        self._neg("design.color_accessibility.oklch_lightness_ramp_gen", {"seed_hex": "#1B365D", "steps": 2})

        cgs = self._ok("design.vector_layout.css_grid_subgrid_span_audit", {"columns": 3, "item_spans": [2, 1, 1]})
        self.assertFalse(cgs["balanced"])
        self.assertEqual(cgs["trailing_empty_cells"], 2)
        self._neg("design.vector_layout.css_grid_subgrid_span_audit", {"columns": 2, "item_spans": [3]})

        alpha_png = self.root / "alpha.png"
        im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        im.putpixel((8, 8), (255, 0, 0, 255))
        im.save(alpha_png)
        pab = self._ok("design.image_processing.pillow_png_alpha_border_check", {"image_path": str(alpha_png)})
        self.assertTrue(pab["clean_transparent_margin"])
        self._neg("design.image_processing.pillow_png_alpha_border_check", {"image_path": ""})

        cde = self._ok("design.color_accessibility.color_delta_e_cie76", {"hex_a": "#000000", "hex_b": "#FFFFFF"})
        self.assertGreater(cde["delta_e_76"], 95.0)
        self.assertTrue(cde["visually_distinct"])
        self._neg("design.color_accessibility.color_delta_e_cie76", {"hex_a": "#000", "hex_b": "#FFFFFF"})

        tlr = self._ok("design.vector_layout.typography_line_height_ratio", {"font_size_px": 16.0, "measure_cpl": 65})
        self.assertGreaterEqual(tlr["baseline_px"], 20)
        self._neg("design.vector_layout.typography_line_height_ratio", {"font_size_px": 6.0, "measure_cpl": 65})

        # 11. Cybersecurity (5)
        iam = self._ok("cybersecurity.policy_config.iam_wildcard_action_lint", {"statements": [{"Effect": "Allow", "Action": "*", "Resource": "arn:demo"}]})
        self.assertFalse(iam["least_privilege_ok"])
        self._neg("cybersecurity.policy_config.iam_wildcard_action_lint", {"statements": []})

        pem = self._ok("cybersecurity.static_secrets.private_key_pkcs8_pem_verify", {"pem_text": "-----BEGIN PUBLIC KEY-----\nMIIBIjANBgkqhkiG\n-----END PUBLIC KEY-----"})
        self.assertTrue(pem["valid_structure"])
        self._neg("cybersecurity.static_secrets.private_key_pkcs8_pem_verify", {"pem_text": "short"})

        nas = self._ok("cybersecurity.integrity_logs.nginx_access_status_burst_scan", {"events": [{"client_ip": "198.51.100.7", "status": 401}, {"client_ip": "198.51.100.7", "status": 404}], "threshold": 2})
        self.assertEqual(len(nas["flagged_ips"]), 1)
        self._neg("cybersecurity.integrity_logs.nginx_access_status_burst_scan", {"events": [], "threshold": 1})

        dcd = self._ok("cybersecurity.policy_config.docker_cap_drop_all_lint", {"security_context": {"privileged": False, "allowPrivilegeEscalation": False, "readOnlyRootFilesystem": True, "cap_drop": ["ALL"]}})
        self.assertTrue(dcd["restricted_compliant"])
        self._neg("cybersecurity.policy_config.docker_cap_drop_all_lint", {"security_context": {}})

        ese = self._ok("cybersecurity.static_secrets.env_file_secret_exposure_lint", {"dotenv_text": "API_KEY=real_live_token_abc\nDB_PASS=<secret>\n"})
        self.assertFalse(ese["template_clean"])
        self.assertEqual(ese["exposed_keys"], ["API_KEY"])
        self._neg("cybersecurity.static_secrets.env_file_secret_exposure_lint", {"dotenv_text": "   "})

        # 12. DevOps (5)
        hcm = self._ok("devops.containers_iac.helm_chart_semver_bump_validate", {"chart": {"apiVersion": "v2", "name": "omni-chart", "version": "1.2.3"}})
        self.assertTrue(hcm["valid"])
        self._neg("devops.containers_iac.helm_chart_semver_bump_validate", {"chart": {}})

        phb = self._ok("devops.cicd_observability.prometheus_histogram_bucket_sanity", {"buckets": [0.05, 0.1, 0.5, 2.0], "expected_max_slo": 1.0})
        self.assertTrue(phb["valid"])
        phb_bad_order = self._ok("devops.cicd_observability.prometheus_histogram_bucket_sanity", {"buckets": [1.0, 0.5], "expected_max_slo": 1.0})
        self.assertFalse(phb_bad_order["strictly_increasing"])
        self._neg("devops.cicd_observability.prometheus_histogram_bucket_sanity", {"buckets": [1.0], "expected_max_slo": 1.0})

        nge = self._ok("devops.capacity_cost.nat_gateway_egress_cost_calc", {"az_count": 2, "monthly_gb": 1000.0, "hourly_usd": 0.045, "per_gb_usd": 0.045})
        self.assertAlmostEqual(nge["transfer_monthly_usd"], 45.0)
        self._neg("devops.capacity_cost.nat_gateway_egress_cost_calc", {"az_count": 0, "monthly_gb": 10, "hourly_usd": 0.045, "per_gb_usd": 0.045})

        hpa = self._ok("devops.containers_iac.k8s_hpa_scale_stabilization_check", {"min_replicas": 1, "max_replicas": 5, "scaledown_stabilization_s": 30})
        self.assertFalse(hpa["ha_min_ok"])
        self.assertFalse(hpa["stabilization_ok"])
        self._neg("devops.containers_iac.k8s_hpa_scale_stabilization_check", {"min_replicas": 5, "max_replicas": 2, "scaledown_stabilization_s": 120})

        cch = self._ok("devops.cicd_observability.ci_cache_hit_time_savings", {"cold_build_min": 10.0, "warm_build_min": 2.0, "cache_hit_rate": 0.75, "monthly_runs": 100})
        self.assertAlmostEqual(cch["expected_build_min"], 4.0)
        self.assertAlmostEqual(cch["monthly_minutes_saved"], 600.0)
        self._neg("devops.cicd_observability.ci_cache_hit_time_savings", {"cold_build_min": 2.0, "warm_build_min": 10.0, "cache_hit_rate": 0.5, "monthly_runs": 10})

        # 13. Gaming Utilities (5)
        dfg = self._ok("gaming.performance_telemetry.dlss_frame_gen_pacing_est", {"base_fps": 60.0, "multiplier": 2})
        self.assertAlmostEqual(dfg["presented_fps"], 120.0)
        self.assertTrue(dfg["responsive_base_ok"])
        self._neg("gaming.performance_telemetry.dlss_frame_gen_pacing_est", {"base_fps": 0.0, "multiplier": 2})

        plb = self._ok("gaming.network_diagnostics.packet_loss_burst_len_stats", {"received_flags": [True, False, False, True, False]})
        self.assertEqual(plb["max_burst_loss"], 2)
        self.assertEqual(plb["burst_episodes"], 2)
        self._neg("gaming.network_diagnostics.packet_loss_burst_len_stats", {"received_flags": [True]})

        sfc = self._ok("gaming.library_saves.save_file_compression_ratio", {"save_payload": "gold=100;xp=200;" * 20})
        self.assertLess(sfc["compressed_bytes"], sfc["raw_bytes"])
        self._neg("gaming.library_saves.save_file_compression_ratio", {"save_payload": ""})

        rdc = self._ok("gaming.performance_telemetry.ram_dual_channel_bandwidth_calc", {"mt_per_sec": 6000.0, "channels": 2, "bus_bits_per_channel": 64})
        self.assertAlmostEqual(rdc["theoretical_gb_per_sec"], 96.0)
        self._neg("gaming.performance_telemetry.ram_dual_channel_bandwidth_calc", {"mt_per_sec": 400.0, "channels": 2})

        npr = self._ok("gaming.network_diagnostics.nat_type_p2p_reachability_matrix", {"nat_host": "strict", "nat_peer": "strict"})
        self.assertFalse(npr["direct_p2p_possible"])
        self.assertTrue(npr["requires_relay"])
        self._neg("gaming.network_diagnostics.nat_type_p2p_reachability_matrix", {"nat_host": "unknown", "nat_peer": "open"})

        # 14. Multimedia (5)
        tpo = self._ok("multimedia.audio_dsp.true_peak_oversample_linear_est", {"samples": [0.0, 0.98, 0.98, 0.0]})
        self.assertGreater(tpo["estimated_true_peak"], tpo["sample_peak"])
        self.assertTrue(tpo["inter_sample_clipping"])
        self._neg("multimedia.audio_dsp.true_peak_oversample_linear_est", {"samples": [0.5, 0.5]})

        r709 = self._ok("multimedia.video_planning.rec709_limited_vs_full_range_clip", {"luma_samples": [5, 16, 128, 235, 250]})
        self.assertFalse(r709["broadcast_legal"])
        self.assertEqual(r709["below_16_count"], 1)
        self.assertEqual(r709["above_235_count"], 1)
        self._neg("multimedia.video_planning.rec709_limited_vs_full_range_clip", {"luma_samples": [300]})

        vtt = self._ok("multimedia.subtitles_captions.vtt_cue_identifier_audit", {"vtt_text": "WEBVTT\n\n1\n00:00:00.000 --> 00:00:02.000\nHello\n"})
        self.assertTrue(vtt["valid"])
        self.assertEqual(vtt["cue_timestamp_count"], 1)
        self._neg("multimedia.subtitles_captions.vtt_cue_identifier_audit", {"vtt_text": "  "})

        plg = self._ok("multimedia.audio_dsp.podcast_lufs_gain_adjust_db", {"measured_lufs": -22.0, "measured_peak_dbtp": -6.0, "target_lufs": -16.0})
        self.assertAlmostEqual(plg["gain_db"], 6.0)
        self.assertTrue(plg["needs_limiter"])
        self._neg("multimedia.audio_dsp.podcast_lufs_gain_adjust_db", {"measured_lufs": 5.0, "measured_peak_dbtp": -1.0})

        add = self._ok("multimedia.video_planning.anamorphic_desqueeze_dims", {"sensor_w": 1920, "sensor_h": 1080, "squeeze_factor": 1.33})
        self.assertEqual(add["display_w"] % 2, 0)
        self.assertGreater(add["display_aspect_ratio"], 2.3)
        self._neg("multimedia.video_planning.anamorphic_desqueeze_dims", {"sensor_w": 1920, "sensor_h": 1080, "squeeze_factor": 0.5})

        # 15. Business (5)
        irr = self._ok("business.financial_modeling.irr_newton_bisection_solve", {"cashflows": [-1000.0, 550.0, 605.0]})
        self.assertAlmostEqual(irr["irr_pct"], 10.0, places=2)
        self._neg("business.financial_modeling.irr_newton_bisection_solve", {"cashflows": [100.0, 200.0]})

        stj = self._ok("business.invoicing_ops.sales_tax_jurisdiction_split", {"lines": [{"qty": 2, "unit_price": 50.0, "tax_pct": 8.0}]})
        self.assertAlmostEqual(stj["subtotal"], 100.0)
        self.assertAlmostEqual(stj["tax_total"], 8.0)
        self.assertAlmostEqual(stj["grand_total"], 108.0)
        self._neg("business.invoicing_ops.sales_tax_jurisdiction_split", {"lines": []})

        asc = self._ok("business.planning_analytics.deferred_revenue_asc606_schedule", {"contract_total_usd": 12000.0, "term_months": 12, "elapsed_months": 3})
        self.assertAlmostEqual(asc["monthly_recognized_usd"], 1000.0)
        self.assertAlmostEqual(asc["remaining_deferred_usd"], 9000.0)
        self._neg("business.planning_analytics.deferred_revenue_asc606_schedule", {"contract_total_usd": 0.0, "term_months": 12, "elapsed_months": 0})

        wcr = self._ok("business.financial_modeling.working_capital_runway_delta", {"annual_revenue": 365000.0, "annual_cogs": 182500.0, "dso_reduction_days": 10.0, "dpo_extension_days": 6.0})
        self.assertAlmostEqual(wcr["total_cash_unlocked"], 13000.0)
        self._neg("business.financial_modeling.working_capital_runway_delta", {"annual_revenue": 0.0, "annual_cogs": 100.0, "dso_reduction_days": 1.0, "dpo_extension_days": 1.0})

        pta = self._ok("business.planning_analytics.pricing_tier_anchor_spread", {"tier_prices": [10.0, 25.0, 75.0]})
        self.assertTrue(pta["strictly_ascending"])
        self.assertEqual(pta["step_multipliers"], [2.5, 3.0])
        self._neg("business.planning_analytics.pricing_tier_anchor_spread", {"tier_prices": [10.0]})

        # 16. Computer (5)
        clp = self._ok("computer.system_inspection.cpu_cache_line_pad_calc", {"struct_bytes": 72, "cache_line_bytes": 64})
        self.assertEqual(clp["aligned_stride_bytes"], 128)
        self.assertEqual(clp["pad_bytes"], 56)
        self._neg("computer.system_inspection.cpu_cache_line_pad_calc", {"struct_bytes": 0, "cache_line_bytes": 64})

        fco = self._ok("computer.filesystem_utilities.filename_cross_os_compat_lint", {"filenames": ["report.pdf", "CON.txt"]})
        self.assertFalse(fco["portable"])
        self.assertEqual(fco["violations"][0]["reason"], "reserved_device_name_CON")
        self._neg("computer.filesystem_utilities.filename_cross_os_compat_lint", {"filenames": []})

        nvme = self._ok("computer.system_inspection.nvme_iops_queue_depth_little", {"queue_depth": 64, "latency_ms": 0.5})
        self.assertAlmostEqual(nvme["expected_iops"], 128000.0)
        self._neg("computer.system_inspection.nvme_iops_queue_depth_little", {"queue_depth": 0, "latency_ms": 0.5})

        cho = self._ok("computer.filesystem_utilities.symbolic_chmod_octal_convert", {"octal_mode": "0755"})
        self.assertEqual(cho["symbolic"], "rwxr-xr-x")
        self.assertFalse(cho["world_writable"])
        self._neg("computer.filesystem_utilities.symbolic_chmod_octal_convert", {"octal_mode": "999"})

        ups = self._ok("computer.system_inspection.ups_battery_runtime_minutes", {"battery_wh": 500.0, "load_watts": 250.0, "inverter_efficiency": 0.85})
        self.assertAlmostEqual(ups["runtime_minutes"], 102.0)
        self._neg("computer.system_inspection.ups_battery_runtime_minutes", {"battery_wh": 0.0, "load_watts": 100.0})

        # 17. Documents (5)
        mlr = self._ok("documents.markdown_html_text.markdown_link_reference_audit", {"markdown": "See [Docs][missing] and [Home][home].\n[home]: https://example.com\n[unused]: https://unused.example\n"})
        self.assertFalse(mlr["clean"])
        self.assertEqual(mlr["missing_definitions"], ["missing"])
        self.assertEqual(mlr["unused_definitions"], ["unused"])
        self._neg("documents.markdown_html_text.markdown_link_reference_audit", {"markdown": "  "})

        tdk = self._ok("documents.archives_hashing.toml_dotted_key_syntax_lint", {"toml_text": '[project]\nname = "omnicapability"\n'})
        self.assertTrue(tdk["valid"])
        self.assertEqual(tdk["top_level_keys"], ["project"])
        self._neg("documents.archives_hashing.toml_dotted_key_syntax_lint", {"toml_text": "   "})

        her = self._ok("documents.markdown_html_text.html_entity_unescape_ratio", {"html": "<p>R&D &amp; QA</p>"})
        self.assertFalse(her["clean"])
        self.assertEqual(her["bare_ampersands"], 1)
        self.assertEqual(her["entity_count"], 1)
        self._neg("documents.markdown_html_text.html_entity_unescape_ratio", {"html": "   "})

        cbw = self._ok("documents.archives_hashing.csv_header_bom_whitespace_lint", {"csv_text": "\ufeffid,name,id\n1,a,2\n"})
        self.assertTrue(cbw["has_bom"])
        self.assertEqual(cbw["duplicate_headers"], ["id"])
        self.assertFalse(cbw["clean"])
        self._neg("documents.archives_hashing.csv_header_bom_whitespace_lint", {"csv_text": "  "})

        mfo = self._ok("documents.markdown_html_text.markdown_footnote_orphan_audit", {"markdown": "Claim[^1] and[^2].\n[^1]: Proof.\n"})
        self.assertFalse(mfo["clean"])
        self.assertEqual(mfo["missing_definitions"], ["2"])
        self._neg("documents.markdown_html_text.markdown_footnote_orphan_audit", {"markdown": "   "})

        # 18. Mathematics (5)
        sai = self._ok("math.symbolic_calculus.simpson_adaptive_integral_est", {"y_values": [0.0, 0.25, 1.0, 2.25, 4.0], "step_h": 0.5})
        self.assertAlmostEqual(sai["simpson_integral"], 8.0 / 3.0, places=5)
        self._neg("math.symbolic_calculus.simpson_adaptive_integral_est", {"y_values": [0.0, 1.0], "step_h": 1.0})

        cci = self._ok("math.numerical_geometry.circle_circle_intersect_2d", {"x1": 0, "y1": 0, "r1": 5, "x2": 6, "y2": 0, "r2": 5})
        self.assertEqual(cci["intersection_count"], 2)
        self._neg("math.numerical_geometry.circle_circle_intersect_2d", {"x1": 0, "y1": 0, "r1": 0, "x2": 1, "y2": 0, "r2": 1})

        awg = self._ok("math.engineering_units.awg_wire_resistance_drop", {"area_mm2": 2.08, "one_way_meters": 25.0, "current_amps": 10.0, "supply_volts": 24.0})
        self.assertGreater(awg["voltage_drop_v"], 0.0)
        self._neg("math.engineering_units.awg_wire_resistance_drop", {"area_mm2": 0.0, "one_way_meters": 10.0, "current_amps": 1.0, "supply_volts": 12.0})

        cfa = self._ok("math.symbolic_calculus.continued_fraction_rational_approx", {"value": 3.141592653589793, "max_denominator": 10})
        self.assertEqual(cfa["numerator"], 22)
        self.assertEqual(cfa["denominator"], 7)
        cfa_fine = self._ok("math.symbolic_calculus.continued_fraction_rational_approx", {"value": 3.141592653589793, "max_denominator": 150})
        self.assertEqual((cfa_fine["numerator"], cfa_fine["denominator"]), (355, 113))
        self._neg("math.symbolic_calculus.continued_fraction_rational_approx", {"value": 3.14, "max_denominator": 0})

        btc = self._ok("math.numerical_geometry.barycentric_triangle_coords", {"p": [1.0, 1.0], "a": [0.0, 0.0], "b": [4.0, 0.0], "c": [0.0, 4.0]})
        self.assertTrue(btc["inside_triangle"])
        self.assertAlmostEqual(sum(btc["weights"]), 1.0)
        self._neg("math.numerical_geometry.barycentric_triangle_coords", {"p": [1, 1], "a": [0, 0], "b": [1, 1], "c": [2, 2]})

        # 19. Communication (5)
        nvn = self._ok("communication.readability_clarity.nom_verb_nominalization_audit", {"text": "The implementation achieved seamless utilization across teams."})
        self.assertFalse(nvn["clean"])
        self.assertIn("utilization", nvn["nominalizations"])
        self._neg("communication.readability_clarity.nom_verb_nominalization_audit", {"text": "short"})

        cfo = self._ok("communication.accessibility_structure.contrast_focus_outline_css_lint", {"css": "button:focus { outline: none; }"})
        self.assertFalse(cfo["accessible"])
        self._neg("communication.accessibility_structure.contrast_focus_outline_css_lint", {"css": "   "})

        psd = self._ok("communication.readability_clarity.paragraph_sentence_density_audit", {"text": "Short lead.\n\n" + ("word " * 90), "max_words_per_para": 50})
        self.assertFalse(psd["scannable"])
        self.assertEqual(psd["overlong_indices"], [1])
        self._neg("communication.readability_clarity.paragraph_sentence_density_audit", {"text": "short", "max_words_per_para": 50})

        bcp = self._ok("communication.accessibility_structure.bcp47_lang_tag_normalize", {"tag": "zh_hans_cn"})
        self.assertEqual(bcp["canonical_tag"], "zh-Hans-CN")
        self._neg("communication.accessibility_structure.bcp47_lang_tag_normalize", {"tag": "99"})

        daw = self._ok("communication.readability_clarity.duplicate_adjacent_word_scan", {"text": "Verify the the edge case carefully."})
        self.assertFalse(daw["clean"])
        self.assertEqual(daw["repeats"], ["the"])
        self._neg("communication.readability_clarity.duplicate_adjacent_word_scan", {"text": "   "})

        # 20. Reasoning (5)
        tlp = self._ok("reasoning.search_graphs.topological_longest_path_dag", {"nodes": ["A", "B", "C"], "edges": [{"from": "A", "to": "B", "weight": 3}, {"from": "B", "to": "C", "weight": 4}, {"from": "A", "to": "C", "weight": 2}]})
        self.assertTrue(tlp["is_dag"])
        self.assertAlmostEqual(tlp["max_length"], 7.0)
        self.assertEqual(tlp["critical_path"], ["A", "B", "C"])
        self._neg("reasoning.search_graphs.topological_longest_path_dag", {"nodes": ["A"], "edges": []})

        ec = self._ok("reasoning.constraints_lp.exact_cover_backtrack_solve", {"universe": ["1", "2", "3"], "subsets": {"S1": ["1", "2"], "S2": ["2", "3"], "S3": ["3"]}})
        self.assertTrue(ec["solvable"])
        self.assertEqual(ec["selected_subsets"], ["S1", "S3"])
        self._neg("reasoning.constraints_lp.exact_cover_backtrack_solve", {"universe": [], "subsets": {"S1": ["1"]}})

        kcf = self._ok("reasoning.probabilistic_decision.kelly_criterion_fraction", {"win_prob": 0.6, "net_odds": 1.0})
        self.assertAlmostEqual(kcf["full_kelly_fraction"], 0.2)
        self.assertAlmostEqual(kcf["half_kelly_fraction"], 0.1)
        self._neg("reasoning.probabilistic_decision.kelly_criterion_fraction", {"win_prob": 1.0, "net_odds": 1.0})

        mvc = self._ok("reasoning.search_graphs.minimum_vertex_cover_tree_dp", {"nodes": ["r", "a", "b", "c"], "edges": [["r", "a"], ["r", "b"], ["r", "c"]]})
        self.assertEqual(mvc["min_cover_size"], 1)
        self.assertEqual(mvc["cover_nodes"], ["r"])
        self._neg("reasoning.search_graphs.minimum_vertex_cover_tree_dp", {"nodes": ["a", "b"], "edges": []})

        ism = self._ok("reasoning.constraints_lp.interval_scheduling_max_weight_count", {"intervals": [{"id": "j1", "start": 0, "end": 4}, {"id": "j2", "start": 1, "end": 2}, {"id": "j3", "start": 2, "end": 4}]})
        self.assertEqual(ism["count"], 2)
        self.assertEqual(ism["selected_ids"], ["j2", "j3"])
        self._neg("reasoning.constraints_lp.interval_scheduling_max_weight_count", {"intervals": [{"id": "bad", "start": 5, "end": 2}]})

    def test_round1_refinements_security_dedup_and_guards(self) -> None:
        # 1. Cross-subcategory same-department duplicate detection
        a = ToolSpec(
            tool_id="research.citation.bibtex_demo",
            name="BibTeX Citation Parser & Auditor",
            category="research",
            subcategory="citation",
            description="Parse BibTeX bibliography entries into metadata records.",
            input_schema={"type": "object", "required": ["bibtex"], "properties": {"bibtex": {"type": "string", "minLength": 5}}},
            output_schema={"type": "object", "required": ["entries"], "properties": {"entries": {"type": "array"}}},
        )
        b = a.model_copy(update={"tool_id": "research.citations_literature.bibtex_demo_dup", "subcategory": "citations_literature"})
        is_dup, matched, score = check_potential_duplicate(b, [a])
        self.assertTrue(is_dup)
        self.assertEqual(matched, a.tool_id)
        self.assertGreaterEqual(score, 0.88)

        # 2. Blank / whitespace path & string rejection (no CWD aliasing or IndexError)
        for tid, args in (
            ("software.code.ast_symbols", {"source": "          "}),
            ("documents.files.find_duplicates", {"directory": "          "}),
            ("documents.files.tree_snapshot", {"directory": "          "}),
            ("cybersecurity.integrity.merkle_manifest", {"directory": "          "}),
            ("cybersecurity.headers.cookie_set_parse", {"set_cookie_header": "   ;  "}),
        ):
            self._neg(tid, args)

        # Direct Python call on path scanners must reject blank strings (no Windows CWD resolution)
        from capabilities.documents.tools import find_duplicates
        from capabilities.cybersecurity.tools import merkle_manifest
        with self.assertRaises(ValueError):
            find_duplicates("   ")
        with self.assertRaises(ValueError):
            merkle_manifest("   ")

        # Raw byte checksum tools legitimately hash spaces
        chk = self._ok("computer.system.checksum_fnv1a_adler", {"payload": "   "})
        self.assertIn("fnv1a_64", chk)

        # 3. Hardened empty-collection & secondary-arg crash guards
        self._neg("agents.config.manifest_validate", {"manifest": {}})
        self._neg("ai_ml.data.dedup_records", {"texts": []})
        self._neg("data_science.tabular.json_flatten", {"data": {}})
        self._neg("productivity.finance.subscription_audit", {"subscriptions": []})
        self._neg("automation.workflow.topo_wave_duration", {"waves": [["missing_task"]], "durations_s": {"other": 1.0}, "max_workers": 2})
        self._neg("game.roblox_tools.instance_attribute_schema_check", {"attributes": {"hp": 10}, "schema": {"hp": "not_a_dict"}})

    def test_round2_refinements_nan_inf_lazy_sync_vector_cli_ui(self) -> None:
        from click.testing import CliRunner
        from apps.cli.main import cli
        from capabilities.documents.tools_office import xlsx_build, pptx_build, pptx_inspect

        # 1. Non-finite float (NaN / +Inf / -Inf) rejection across numeric schemas
        self._neg("math.geometry.polygon_metrics", {"vertices": [[0, 0], [float("nan"), 0], [0, 3]]})
        self._neg("ai_ml.model.lora_vram_estimate", {"params_billions": float("inf")})
        self._neg("ai_ml.model.lora_vram_estimate", {"params_billions": float("-inf")})
        self._neg("business.finance.break_even", {"fixed_costs": float("nan"), "unit_price": 50, "unit_variable_cost": 30})

        # Factory negative synthesis must include non-finite number & empty-object checks
        math_spec = self.client.registry.get("business.finance.break_even")
        self.assertIsNotNone(math_spec)
        neg_cases = self.client.factory.synthesize_negative_cases(math_spec)
        self.assertTrue(any(isinstance(c.get("fixed_costs"), float) and c["fixed_costs"] != c["fixed_costs"] for c in neg_cases))

        bay_spec = self.client.registry.get("reasoning.probabilistic.bayesian_update")
        self.assertIsNotNone(bay_spec)
        bay_negs = self.client.factory.synthesize_negative_cases(bay_spec)
        self.assertIn({"priors": {}}, bay_negs)

        # 2. Multi-arg non-empty array/object schema bounds & handler guards
        self._neg("reasoning.decision.topsis_rank", {"alternatives": [{"id": "a", "values": [1]}, {"id": "b", "values": [2]}], "weights": [], "benefit_criteria": [True]})
        self._neg("reasoning.decision.topsis_rank", {"alternatives": [{"id": "a", "values": [1]}, {"id": "b", "values": [2]}], "weights": [1.0, 2.0], "benefit_criteria": [True]})
        self._neg("reasoning.probabilistic.bayesian_update", {"priors": {}, "likelihoods": {"H1": 0.9}})
        self._neg("ai_ml.eval.retrieval_metrics", {"ranked_ids": [], "relevant_ids": ["d1"]})
        self._neg("data_science.stats.correlation_matrix", {"series": {}})
        self._neg("productivity.kitchen.recipe_scale", {"base_servings": 2, "target_servings": 4, "ingredients": []})
        self._neg("agents.routing.confidence_calibrate", {"scores": {}})
        self._neg("web.frontend_markup.dark_mode_css_vars_pair", {"light_tokens": {}, "dark_tokens": {"bg": "#000"}})

        with self.assertRaises(ValueError):
            xlsx_build("   ", "Sheet1", ["A"], [[1]])
        with self.assertRaises(ValueError):
            pptx_build("   ", [{"title": "Intro"}])
        with self.assertRaises(ValueError):
            pptx_inspect("   ")

        # 3. Digest-gated incremental sync & vectorized cosine search consistency
        sync_skip = self.client.sync_builtin_tools(force=False)
        self.assertTrue(sync_skip.get("skipped_unchanged"))
        self.assertGreaterEqual(sync_skip.get("total_tools", 0), 1102)
        sync_force = self.client.sync_builtin_tools(force=True)
        self.assertNotIn("skipped_unchanged", sync_force)

        s1 = self.client.vectors.query_scores("ast security sink python")
        s2 = self.client.vectors.query_scores("ast security sink python")
        self.assertEqual(s1, s2)
        self.assertGreater(len(s1), 1000)

        # 4. CLI invalid JSON graceful exit code 2 & Dashboard HTML XSS escaping
        runner = CliRunner()
        res_bad = runner.invoke(cli, ["--workspace", str(self.client.root), "run", "math.geometry.polygon_metrics", "--input-json", "{invalid"])
        self.assertEqual(res_bad.exit_code, 2)
        self.assertIn("Invalid JSON input", res_bad.output)

        from pathlib import Path
        html = (Path(__file__).resolve().parents[1] / "apps" / "dashboard" / "static" / "index.html").read_text(encoding="utf-8")
        self.assertIn("function esc(value)", html)
        self.assertIn("${esc(t.description)}", html)

    def test_round3_refinements_runtime_confinement_discovery_mcp(self) -> None:
        # 1. Universal workspace path confinement enforced at ToolRuntime boundary across filesystem:* tools
        traversal_cases = [
            ("documents.spreadsheets.xlsx_build", {"output_path": "../escape.xlsx", "sheet_name": "S1", "headers": ["A"], "rows": [[1]]}),
            ("design.image.dominant_palette", {"image_path": "../../outside.png"}),
            ("multimedia.audio.wav_analyze", {"wav_path": "../outside.wav"}),
            ("multimedia.image.contact_sheet", {"image_paths": ["../outside.png"], "output_path": "ok.png"}),
            ("documents.presentations.pptx_inspect", {"pptx_path": "../outside.pptx"}),
        ]
        for tid, bad_args in traversal_cases:
            res = self.client.run(tid, bad_args)
            self.assertEqual(res.status, "denied", msg=f"Expected denial for {tid}: {res}")
            self.assertIn("escapes allowed workspace roots", res.error or "")

        # Optional empty file_path on multi_hash falls back to text hashing without confinement error
        mh = self._ok("documents.files.multi_hash", {"text": "omni", "file_path": ""})
        self.assertEqual(mh["byte_length"], 4)

        # Relative workspace output path resolves inside client.root cleanly
        rel_xlsx = self.client.run(
            "documents.spreadsheets.xlsx_build",
            {"output_path": "r3_rel/out.xlsx", "sheet_name": "S1", "headers": ["A"], "rows": [[1]]},
        )
        self.assertEqual(rel_xlsx.status, "success", msg=rel_xlsx.error)
        self.assertTrue((self.client.root / "r3_rel" / "out.xlsx").exists())

        # 2. Bulk telemetry / learning queries & DiscoveryEngine semantic fallback across all departments
        self.client.telemetry.get_bulk_tool_stats(["documents.files.multi_hash", "math.geometry.polygon_metrics"])
        bulk_priors = self.client.learning.get_bulk_ranking_priors(["documents.files.multi_hash"])
        self.assertIsInstance(bulk_priors, dict)

        # Natural language query with stopwords must still surface target tool cleanly
        matches = self.client.discovery.search("bellman ford negative cycle for the graph", limit=5, verified_only=True)
        self.assertIn("reasoning.graph.bellman_ford_neg_cycle", [m.spec.tool_id for m in matches])

        # 3. MCP server strict -32602 JSON-RPC validation
        bad_lim = self.client.mcp.handle_request({"jsonrpc": "2.0", "id": 10, "method": "tools/call", "params": {"name": "omni_discover", "arguments": {"query": "ast", "limit": "bad"}}})
        self.assertEqual(bad_lim["error"]["code"], -32602)
        bad_exec = self.client.mcp.handle_request({"jsonrpc": "2.0", "id": 11, "method": "tools/call", "params": {"name": "omni_execute", "arguments": {"tool_id": ""}}})
        self.assertEqual(bad_exec["error"]["code"], -32602)
        bad_args = self.client.mcp.handle_request({"jsonrpc": "2.0", "id": 12, "method": "tools/call", "params": {"name": "omni_execute", "arguments": {"tool_id": "math.geometry.polygon_metrics", "arguments": "not_an_obj"}}})
        self.assertEqual(bad_args["error"]["code"], -32602)

    def test_round4_refinements_workflow_hardening_and_fast_hw_probe(self) -> None:
        import time
        from workflows.engine import WorkflowSpec
        from core.schema import assert_valid_schema, SchemaValidationError

        # 1. Hardware profile fast nvidia-smi / cached probe (<1500ms cold even without torch loaded)
        t0 = time.perf_counter()
        hw = self._ok("computer.system.hardware_profile", {})
        hw2 = self._ok("computer.system.hardware_profile", {})
        dt_warm_ms = (time.perf_counter() - t0) * 1000.0
        self.assertGreaterEqual(hw["cpu_cores"], 1)
        self.assertIn("cuda_available", hw)
        self.assertLess(dt_warm_ms, 1500.0)
        self.assertEqual(hw["cuda_available"], hw2["cuda_available"])

        # 2. Nested untyped NaN/Inf floats blocked by assert_valid_schema on inputs & outputs
        with self.assertRaises(SchemaValidationError):
            assert_valid_schema({"series": [1.0, float("nan")]}, {"type": "object", "properties": {"series": {"type": "array"}}}, label="output")
        self._neg("reasoning.optimization.knapsack_dp", {"capacity": 5, "items": [{"id": "x", "weight": 1, "value": float("inf")}]})

        # 3. Workflow DAG hardening: empty workflow, literal 'false', malformed condition, dunder ref, and status ref
        with self.assertRaises(ValueError):
            self.client.run_workflow(WorkflowSpec(workflow_id="empty", name="Empty", steps=[]))

        wf_false = WorkflowSpec(
            workflow_id="wf_false_cond",
            name="False Condition Skip",
            steps=[
                {"id": "skip_me", "tool_id": "math.geometry.polygon_metrics", "when": "false", "inputs": {"vertices": [[0, 0], [1, 0], [0, 1]]}},
                {"id": "after_skip", "tool_id": "business.finance.break_even", "depends_on": ["skip_me"], "when": "$steps.skip_me.status == 'skipped'", "inputs": {"fixed_costs": 100, "unit_price": 20, "unit_variable_cost": 10}},
            ],
        )
        res_f = self.client.run_workflow(wf_false)
        self.assertEqual(res_f.status, "completed")
        self.assertEqual(res_f.step_statuses["skip_me"], "skipped")
        self.assertEqual(res_f.step_statuses["after_skip"], "completed")

        wf_bad_cond = WorkflowSpec(
            workflow_id="wf_bad_cond",
            name="Bad Cond",
            steps=[{"id": "s1", "tool_id": "math.geometry.polygon_metrics", "when": "unknown_var > 0", "inputs": {"vertices": [[0, 0], [1, 0], [0, 1]]}}],
        )
        res_bad = self.client.run_workflow(wf_bad_cond)
        self.assertEqual(res_bad.status, "failed")
        self.assertIn("Invalid workflow condition", res_bad.error or "")

        wf_dunder = WorkflowSpec(
            workflow_id="wf_dunder",
            name="Dunder Ref",
            steps=[{"id": "s1", "tool_id": "documents.files.multi_hash", "inputs": {"text": "$inputs.__class__"}}],
        )
        res_dun = self.client.run_workflow(wf_dunder)
        self.assertEqual(res_dun.status, "failed")
        self.assertIn("restricted workflow reference", (res_dun.error or "").lower())

    def test_round5_refinements_thread_safety_audit_cache_and_fastapi_api(self) -> None:
        import asyncio
        import concurrent.futures
        import json
        import tempfile
        from pathlib import Path
        from apps.dashboard.server import create_app
        from security.permissions import AuditLogger

        def _asgi_call(app_obj, method: str, path: str, body_obj: dict | None = None) -> tuple[int, dict]:
            raw_body = json.dumps(body_obj).encode("utf-8") if body_obj is not None else b""
            headers = [(b"content-type", b"application/json")] if body_obj is not None else []
            scope = {
                "type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1",
                "method": method, "scheme": "http", "path": path, "raw_path": path.encode("ascii"),
                "query_string": b"", "headers": headers,
                "client": ("127.0.0.1", 50000), "server": ("127.0.0.1", 8420),
            }
            sent_body = False
            status_code = 500
            chunks: list[bytes] = []

            async def receive() -> dict:
                nonlocal sent_body
                if not sent_body:
                    sent_body = True
                    return {"type": "http.request", "body": raw_body, "more_body": False}
                return {"type": "http.disconnect"}

            async def send(msg: dict) -> None:
                nonlocal status_code
                if msg["type"] == "http.response.start":
                    status_code = msg["status"]
                elif msg["type"] == "http.response.body":
                    chunks.append(msg.get("body", b""))

            asyncio.run(app_obj(scope, receive, send))
            raw = b"".join(chunks).decode("utf-8")
            return status_code, json.loads(raw) if raw else {}

        # 1. Concurrent AuditLogger stress test -> hash chain must never split or corrupt
        with tempfile.TemporaryDirectory() as tmp_aud:
            aud = AuditLogger(Path(tmp_aud) / "concurrent_audit.jsonl")

            def _worker(wid: int) -> None:
                for i in range(15):
                    aud.record("tool_execute", "math.geometry.polygon_metrics", "success", {"w": wid, "i": i})

            with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
                futs = [pool.submit(_worker, w) for w in range(8)]
                for f in futs:
                    f.result()
            ok, count = aud.verify_chain()
            self.assertTrue(ok, msg="Concurrent AuditLogger corrupted SHA-256 hash chain.")
            self.assertEqual(count, 120)

        # 2. Bounded ToolRuntime._cache & parallel ToolRuntime.execute safety
        rt = self.client.runtime
        rt._max_cache_entries = 10
        rt._cache.clear()
        for i in range(15):
            r = rt.execute("documents.files.multi_hash", {"text": f"cache-item-{i}"}, idempotency_key=f"k-{i}")
            self.assertEqual(r.status, "success")
        self.assertLessEqual(len(rt._cache), 10)
        rt._max_cache_entries = 2048

        # 3. FastAPI Workbench input validation, approved_steps, and >64KB tail-read /api/audit
        app = create_app(workspace_root=self.client.root)
        self.assertEqual(_asgi_call(app, "POST", "/api/run", {"tool_id": "", "arguments": {}})[0], 422)
        self.assertEqual(_asgi_call(app, "POST", "/api/feedback", {"tool_id": "x", "query": "q", "rating": 5})[0], 422)

        wf_gate = {
            "workflow_id": "api_gate",
            "name": "API Approval Gate",
            "steps": [{"id": "s1", "tool_id": "design.color.wcag_contrast", "requires_approval": True, "inputs": {"foreground": "#000000", "background": "#FFFFFF"}}],
        }
        st_wait, b_wait = _asgi_call(app, "POST", "/api/workflow/run", {"workflow": wf_gate, "inputs": {}})
        self.assertEqual(st_wait, 200)
        self.assertEqual(b_wait["status"], "awaiting_approval")

        st_ok, b_ok = _asgi_call(app, "POST", "/api/workflow/run", {"workflow": wf_gate, "inputs": {}, "approved_steps": ["s1"]})
        self.assertEqual(st_ok, 200)
        self.assertEqual(b_ok["status"], "completed")

        # Write enough audit entries to exceed 64KB tail-read window in a scratch app workspace
        with tempfile.TemporaryDirectory() as api_tmp:
            t_app = create_app(workspace_root=Path(api_tmp))
            for idx in range(320):
                st_r, _ = _asgi_call(t_app, "POST", "/api/run", {"tool_id": "documents.files.multi_hash", "arguments": {"text": "x" * 180 + str(idx)}})
                self.assertEqual(st_r, 200)
            st_aud, body = _asgi_call(t_app, "GET", "/api/audit")
            self.assertEqual(st_aud, 200)
            self.assertTrue(body["chain_valid"])
            self.assertEqual(len(body["recent"]), 20)
            self.assertGreaterEqual(body["total_entries"], 320)

    def test_round6_refinements_ssrf_connectors_gateway_and_cross_dept_dag(self) -> None:
        from pathlib import Path
        from core.schema import SchemaValidationError
        from integrations.openapi.executor import invoke_connector
        from integrations.openapi.importer import OpenAPIImporter
        from integrations.graphql.importer import GraphQLImporter
        from workflows.engine import WorkflowSpec

        # 1. OpenAPI connector SSRF & credential smuggling blocks
        with self.assertRaises(ValueError):
            invoke_connector(base_url="http://169.254.169.254/latest/meta-data", path="/")
        with self.assertRaises(ValueError):
            invoke_connector(base_url="http://user:secret@127.0.0.1:8000", path="/api")
        with self.assertRaises(ValueError):
            invoke_connector(base_url="https://example.com", path="/v1/../../etc/passwd")

        # 2. OpenAPI shared path-level parameters & GraphQL default value type extraction
        oas = OpenAPIImporter()
        with self.assertRaises(ValueError):
            oas.compile_connectors({"paths": {}}, namespace="empty")
        specs = oas.compile_connectors(
            {
                "servers": [{"url": "https://api.example.com"}],
                "paths": {
                    "/items/{tenant_id}": {
                        "parameters": [{"name": "tenant_id", "in": "path", "required": True, "schema": {"type": "string"}}],
                        "get": {"operationId": "listItems", "summary": "List tenant items cleanly"},
                    }
                },
            },
            namespace="demo",
        )
        self.assertEqual(len(specs), 1)
        self.assertIn("tenant_id", specs[0].input_schema["required"])

        gql = GraphQLImporter()
        with self.assertRaises(ValueError):
            gql.compile_connectors("type Query { ping: String }", namespace="   ")
        gql_specs = gql.compile_connectors("type Query { search(limit: Int = 10, active: Boolean = true): [String!]! }", namespace="demo")
        self.assertEqual(gql_specs[0].input_schema["properties"]["limit"]["type"], "integer")
        self.assertEqual(gql_specs[0].input_schema["properties"]["active"]["type"], "boolean")

        # 3. ModelGateway bare fence extraction & invalid JSON SchemaValidationError
        out_schema = {"type": "object", "required": ["answer"], "properties": {"answer": {"type": "integer"}}}
        parsed = self.client.gateway.generate_structured("```\n{\"answer\": 42}\n```", out_schema)
        self.assertEqual(parsed["answer"], 42)
        with self.assertRaises(SchemaValidationError):
            self.client.gateway.generate_structured("{not valid json", out_schema)

        # 4. TypeScript SDK surface parity check
        ts_src = (Path(__file__).resolve().parents[1] / "sdk" / "typescript" / "index.ts").read_text(encoding="utf-8")
        for method_name in ("runWorkflow(", "planObjective(", "sendFeedback(", "listBundles(", "getAudit(", "approved_steps"):
            self.assertIn(method_name, ts_src)

        # 5. Cross-department file-confined multi-step DAG (multimedia -> design -> documents -> cybersecurity)
        wf = WorkflowSpec(
            workflow_id="cross_dept_r6",
            name="Cross-Department File-Confined Media+Security DAG",
            steps=[
                {"id": "tone", "tool_id": "multimedia.audio.wav_generate_tone", "inputs": {"output_path": "r6_pipe/tone.wav", "frequency_hz": 440.0, "duration_seconds": 0.2}},
                {"id": "card", "tool_id": "design.assets.social_card_png", "inputs": {"output_path": "r6_pipe/card.png", "title": "Omni R6", "subtitle": "Verified Cross-Dept DAG"}},
                {"id": "wav_stats", "tool_id": "multimedia.audio.wav_analyze", "depends_on": ["tone"], "inputs": {"wav_path": "r6_pipe/tone.wav"}},
                {"id": "card_hash", "tool_id": "documents.files.multi_hash", "depends_on": ["card"], "inputs": {"file_path": "r6_pipe/card.png"}},
                {"id": "merkle", "tool_id": "cybersecurity.integrity.merkle_manifest", "depends_on": ["wav_stats", "card_hash"], "inputs": {"directory": "r6_pipe"}},
            ],
        )
        wf_res = self.client.run_workflow(wf)
        self.assertEqual(wf_res.status, "completed", msg=wf_res.error)
        self.assertEqual(wf_res.step_outputs["merkle"]["file_count"], 2)
        self.assertEqual(len(wf_res.step_outputs["card_hash"]["sha256"]), 64)

    def test_round7_refinements_memory_ttl_bundle_scheduler_and_packaging(self) -> None:
        import sqlite3
        import tempfile
        from pathlib import Path
        from core.scheduling.scheduler import ExecutionScheduler
        from memory.store import MemoryStore
        from packages.manager import _is_package_installed

        # 1. MemoryStore TTL expiry cleanup + blank guards + LIKE wildcard escaping
        with tempfile.TemporaryDirectory() as mtmp:
            mem = MemoryStore(Path(mtmp) / "mem.db")
            with self.assertRaises(ValueError):
                mem.put("", "semantic", "bad workspace")
            with self.assertRaises(ValueError):
                mem.put("ws1", "semantic", "   ")
            with self.assertRaises(ValueError):
                mem.put("ws1", "semantic", "expired", ttl_seconds=0)

            first = mem.put("ws1", "semantic", "100% deterministic_token", tags=["ci"], ttl_seconds=60)
            self.assertFalse(first["deduplicated"])
            # Force row expiration directly in SQLite and verify re-storing succeeds instead of ghost dedup
            with mem._conn() as conn:
                conn.execute("UPDATE memories SET expires_at = '2000-01-01T00:00:00+00:00' WHERE memory_id = ?", (first["memory_id"],))
            restored = mem.put("ws1", "semantic", "100% deterministic_token", tags=["ci"], ttl_seconds=60)
            self.assertFalse(restored["deduplicated"])
            self.assertNotEqual(restored["memory_id"], first["memory_id"])

            # LIKE wildcard '%' must not match arbitrary notes
            mem.put("ws1", "semantic", "unrelated entry without percent")
            hits = mem.query("ws1", keyword="100%")
            self.assertEqual(len(hits), 1)
            self.assertIn("100%", hits[0]["content"])

        # 2. BundleManager missing package probe uses importlib.util cleanly without AttributeError
        self.assertFalse(_is_package_installed("nonexistent_pkg_xyz_999"))
        self.assertTrue(_is_package_installed("PyYAML"))

        # 3. ExecutionScheduler validation, duplicate job_id guard, cancellation, and priority order
        sched = ExecutionScheduler(self.client.runtime)
        with self.assertRaises(ValueError):
            sched.enqueue("", "math.geometry.polygon_metrics")
        sched.enqueue("j_low", "documents.files.multi_hash", {"text": "low"}, priority=1)
        with self.assertRaises(ValueError):
            sched.enqueue("j_low", "documents.files.multi_hash", {"text": "dup"}, priority=1)
        sched.enqueue("j_cancel", "documents.files.multi_hash", {"text": "cancel"}, priority=5)
        sched.enqueue("j_high", "documents.files.multi_hash", {"text": "high"}, priority=10)
        self.assertTrue(sched.cancel("j_cancel"))
        self.assertFalse(sched.cancel("j_missing"))
        self.assertEqual(sched.pending_count(), 2)
        outcomes = sched.drain()
        self.assertEqual([o["job_id"] for o in outcomes], ["j_high", "j_low"])

        # 4. pyproject.toml & CI workflow parity
        root = Path(__file__).resolve().parents[1]
        pyproj = (root / "pyproject.toml").read_text(encoding="utf-8")
        self.assertIn('version = "0.13.7"', pyproj)
        ci_yml = (root / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        self.assertIn("omni factory maintenance", ci_yml)
        self.assertIn("omni bundle list", ci_yml)

    def test_round8_refinements_sandbox_coordinator_cli_and_catalog_sync(self) -> None:
        import sys
        import tempfile
        from pathlib import Path
        from click.testing import CliRunner
        from apps.cli.main import cli
        from core.orchestration.coordinator import ReviewCoordinator
        from sandbox.runner import build_scrubbed_env, run_python_worker_subprocess, run_sandboxed_subprocess

        # 1. Sandbox secret env injection block, UTF-8 byte truncation & worker path validation
        with self.assertRaises(PermissionError):
            build_scrubbed_env({"OPENAI_API_KEY": "sk-secret"})
        with self.assertRaises(PermissionError):
            build_scrubbed_env({"custom_bearer_token": "tok"})
        with self.assertRaises(ValueError):
            run_sandboxed_subprocess([])
        with self.assertRaises(ValueError):
            run_sandboxed_subprocess([sys.executable, "-c", "pass"], timeout_seconds=0)
        res_trunc = run_sandboxed_subprocess([sys.executable, "-c", "print('x' * 500)"], max_output_bytes=64)
        self.assertTrue(res_trunc.truncated)
        self.assertEqual(len(res_trunc.stdout.encode("utf-8")), 64)
        with self.assertRaises(ValueError):
            run_python_worker_subprocess("bad;import os:fn", {})

        # 2. ReviewCoordinator empty/missing compare_key guards (no false agreement=1.0 on missing key)
        coord = ReviewCoordinator(self.client.runtime)
        with self.assertRaises(ValueError):
            coord.cross_verify([], {}, compare_key="sha256")
        with self.assertRaises(ValueError):
            coord.cross_verify(["documents.files.multi_hash"], {}, compare_key="  ")
        missing_key_res = coord.cross_verify(
            ["documents.files.multi_hash", "design.color.wcag_contrast"],
            {"text": "abc", "foreground": "#111111", "background": "#FFFFFF"},
            compare_key="nonexistent_output_field",
        )
        self.assertFalse(missing_key_res.agreed)
        self.assertEqual(missing_key_res.agreement_ratio, 0.0)
        self.assertIsNone(missing_key_res.selected_output)

        # 3. CLI clean JSON exit code 2 on malformed workflow/OpenAPI/GraphQL files
        runner = CliRunner()
        with tempfile.TemporaryDirectory() as ctmp:
            bad_wf = Path(ctmp) / "bad_wf.yaml"
            bad_wf.write_text("- not_an_object\n", encoding="utf-8")
            rv = runner.invoke(cli, ["--workspace", str(self.client.root), "workflow", "validate", str(bad_wf)])
            self.assertEqual(rv.exit_code, 2)
            self.assertIn("Workflow YAML must decode", rv.output)

            bad_oas = Path(ctmp) / "bad_oas.json"
            bad_oas.write_text('{"openapi": "3.0.0"}', encoding="utf-8")
            ro = runner.invoke(cli, ["--workspace", str(self.client.root), "openapi", "import", str(bad_oas), "--namespace", "demo"])
            self.assertEqual(ro.exit_code, 2)
            self.assertIn("missing 'paths'", ro.output)

    def test_round9_refinements_telemetry_prune_docker_and_desktop_wait(self) -> None:
        """Round 9: TelemetryStore.prune_traces, bounded get_recent_traces, Dockerfile hardening, and Desktop readiness probe."""
        import socket
        import tempfile
        from apps.desktop.launcher import _wait_for_workbench, launch_desktop
        from observability.telemetry import TelemetryStore

        # 1. TelemetryStore.prune_traces & bounded get_recent_traces
        with tempfile.TemporaryDirectory() as tmp:
            store = TelemetryStore(Path(tmp) / "tele.sqlite")
            for _ in range(505):
                store.record_execution(
                    tool_id="math.arithmetic.add",
                    duration_ms=1.5,
                    status="success",
                )
            self.assertEqual(len(store.get_recent_traces(limit=9999)), 500)
            self.assertEqual(len(store.get_recent_traces(limit=0)), 1)
            deleted = store.prune_traces(keep_latest=5)
            self.assertEqual(deleted, 500)
            self.assertEqual(len(store.get_recent_traces(limit=100)), 5)
            stats = store.get_tool_stats("math.arithmetic.add")
            self.assertIsNotNone(stats)
            self.assertEqual(stats["total_runs"], 505)
            # Negative keep_latest safely clamps to 0 without raising or losing lifetime stats
            self.assertEqual(store.prune_traces(keep_latest=-1), 5)
            self.assertEqual(store.prune_traces(keep_latest=5), 0)
            self.assertEqual(store.get_tool_stats("math.arithmetic.add")["total_runs"], 505)

        # 2. Dockerfile packages/benchmarks copy, non-root user, and /api/stats HEALTHCHECK
        repo_root = Path(__file__).resolve().parent.parent
        dockerfile_text = (repo_root / "infrastructure" / "Dockerfile").read_text(encoding="utf-8")
        self.assertIn("COPY packages ./packages", dockerfile_text)
        self.assertIn("COPY benchmarks ./benchmarks", dockerfile_text)
        self.assertIn("USER omniuser", dockerfile_text)
        self.assertIn("HEALTHCHECK", dockerfile_text)
        self.assertIn("/api/stats", dockerfile_text)

        # 3. Desktop launcher port validation & _wait_for_workbench fast closed-port timeout
        with self.assertRaises(ValueError):
            launch_desktop(port=0)
        with self.assertRaises(ValueError):
            launch_desktop(port=70000)

        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.bind(("127.0.0.1", 0))
        unused_port = sock.getsockname()[1]
        sock.close()
        self.assertFalse(_wait_for_workbench(unused_port, timeout_s=0.1))

    def test_round10_refinements_agent_connect_workflow_http_mcp_and_ui(self) -> None:
        """Round 10: Agent connection generator/installer (Claude, Antigravity, Cursor, Codex, VS Code), POST /mcp, CLI connect, and UI fixes."""
        import asyncio
        import json
        import tempfile
        from pathlib import Path
        from click.testing import CliRunner
        from apps.cli.main import cli
        from apps.dashboard.server import create_app
        from integrations.mcp.connect import (
            build_connect_snippet,
            install_connect_config,
            list_connect_targets,
            verify_mcp_connection,
        )

        # 1. All 8 targets + portable vs workspace snippet generation + negative guards
        targets = {t["target_id"] for t in list_connect_targets()}
        self.assertTrue({"claude-code", "claude-desktop", "antigravity", "cursor", "windsurf", "vscode", "codex", "http"}.issubset(targets))

        cc_portable = build_connect_snippet("claude-code", self.client.root, transport="stdio", portable=True)
        self.assertEqual(cc_portable["config_object"]["mcpServers"]["omnicapability"]["args"], ["-m", "apps.cli.main", "serve", "--mcp"])
        ag_http = build_connect_snippet("antigravity", self.client.root, transport="http", http_url="http://127.0.0.1:8420/mcp")
        self.assertEqual(ag_http["config_object"]["mcpServers"]["omnicapability"]["serverUrl"], "http://127.0.0.1:8420/mcp")
        vs_stdio = build_connect_snippet("vscode", self.client.root, transport="stdio", portable=True)
        self.assertIn("servers", vs_stdio["config_object"])
        codex_toml = build_connect_snippet("codex", self.client.root, transport="stdio", portable=True)
        self.assertIn("[mcp_servers.omnicapability]", codex_toml["rendered_snippet"])

        with self.assertRaises(ValueError):
            build_connect_snippet("unknown_agent", self.client.root)
        with self.assertRaises(ValueError):
            build_connect_snippet("claude-desktop", self.client.root, transport="http")
        with self.assertRaises(ValueError):
            build_connect_snippet("antigravity", self.client.root, transport="http", http_url="javascript:alert(1)")
        with self.assertRaises(ValueError):
            build_connect_snippet("antigravity", self.client.root, transport="http", http_url="http://user:pass@127.0.0.1:8420/mcp")

        # 2. Non-destructive JSON & TOML merge + corrupt JSON guard
        with tempfile.TemporaryDirectory() as tmp:
            cfg_json = Path(tmp) / ".mcp.json"
            cfg_json.write_text(json.dumps({"mcpServers": {"existing_tool": {"command": "npx", "args": ["demo"]}}}), encoding="utf-8")
            inst = install_connect_config("claude-code", self.client.root, output_path=cfg_json, portable=True)
            self.assertTrue(inst["merged_existing"])
            merged = json.loads(cfg_json.read_text(encoding="utf-8"))
            self.assertIn("existing_tool", merged["mcpServers"])
            self.assertIn("omnicapability", merged["mcpServers"])

            cfg_toml = Path(tmp) / "config.toml"
            cfg_toml.write_text('[mcp_servers.other]\ncommand = "echo"\n', encoding="utf-8")
            inst_t = install_connect_config("codex", self.client.root, output_path=cfg_toml, portable=True)
            self.assertTrue(inst_t["merged_existing"])
            toml_txt = cfg_toml.read_text(encoding="utf-8")
            self.assertIn("[mcp_servers.other]", toml_txt)
            self.assertIn("[mcp_servers.omnicapability]", toml_txt)

            bad_json = Path(tmp) / "broken.json"
            bad_json.write_text("{not valid json", encoding="utf-8")
            with self.assertRaises(Exception):
                install_connect_config("antigravity", self.client.root, output_path=bad_json)

        # 3. End-to-end MCP loopback verification + FastAPI POST /mcp & UI Connect tab
        vrep = verify_mcp_connection(self.client.mcp)
        self.assertTrue(vrep["connected"])
        self.assertEqual(vrep["sample_execution_area"], 12.0)

        app = create_app(workspace_root=self.client.root)

        def asgi_call(method: str, path: str, query_string: str = "", raw_body: bytes | None = None) -> tuple[int, bytes]:
            headers = [(b"content-type", b"application/json")] if raw_body is not None else []
            scope = {
                "type": "http",
                "asgi": {"version": "3.0"},
                "http_version": "1.1",
                "method": method,
                "scheme": "http",
                "path": path,
                "raw_path": path.encode("ascii"),
                "query_string": query_string.encode("ascii"),
                "headers": headers,
                "client": ("127.0.0.1", 50010),
                "server": ("127.0.0.1", 8420),
            }
            sent = False
            status = 500
            chunks: list[bytes] = []

            async def receive() -> dict:
                nonlocal sent
                if not sent:
                    sent = True
                    return {"type": "http.request", "body": raw_body or b"", "more_body": False}
                return {"type": "http.disconnect"}

            async def send(msg: dict) -> None:
                nonlocal status
                if msg["type"] == "http.response.start":
                    status = msg["status"]
                elif msg["type"] == "http.response.body":
                    chunks.append(msg.get("body", b""))

            asyncio.run(app(scope, receive, send))
            return status, b"".join(chunks)

        st_ui, body_ui = asgi_call("GET", "/")
        self.assertEqual(st_ui, 200)
        self.assertIn(b"Connect Agents", body_ui)
        self.assertIn(b"table-wrap", body_ui)

        st_snip, body_snip = asgi_call("GET", "/api/connect/snippet", "target=antigravity&transport=http")
        self.assertEqual(st_snip, 200)
        self.assertIn(b"serverUrl", body_snip)

        st_bad_snip, _ = asgi_call("GET", "/api/connect/snippet", "target=badclient")
        self.assertEqual(st_bad_snip, 400)

        st_ver, body_ver = asgi_call("POST", "/api/connect/verify", raw_body=b"{}")
        self.assertEqual(st_ver, 200)
        self.assertTrue(json.loads(body_ver)["connected"])

        st_mcp, body_mcp = asgi_call(
            "POST",
            "/mcp",
            raw_body=json.dumps({"jsonrpc": "2.0", "id": 42, "method": "tools/list"}).encode("utf-8"),
        )
        self.assertEqual(st_mcp, 200)
        self.assertEqual(len(json.loads(body_mcp)["result"]["tools"]), 3)

        st_notif, _ = asgi_call(
            "POST",
            "/mcp",
            raw_body=json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}).encode("utf-8"),
        )
        self.assertEqual(st_notif, 204)

        st_bad_json, body_bad_json = asgi_call("POST", "/mcp", raw_body=b"{bad")
        self.assertEqual(st_bad_json, 400)
        self.assertEqual(json.loads(body_bad_json)["error"]["code"], -32700)

        # 4. Click CLI `omni connect` commands & repo-root portable `.mcp.json`
        runner = CliRunner()
        r_list = runner.invoke(cli, ["connect", "list"])
        self.assertEqual(r_list.exit_code, 0, msg=r_list.output)
        self.assertIn("antigravity", r_list.output)

        r_ver = runner.invoke(cli, ["--workspace", str(self.client.root), "connect", "verify"])
        self.assertEqual(r_ver.exit_code, 0, msg=r_ver.output)
        self.assertTrue(json.loads(r_ver.output)["connected"])

        r_bad = runner.invoke(cli, ["--workspace", str(self.client.root), "connect", "show", "nonexistent"])
        self.assertEqual(r_bad.exit_code, 2)

        repo_root = Path(__file__).resolve().parent.parent
        root_mcp = json.loads((repo_root / ".mcp.json").read_text(encoding="utf-8"))
        self.assertEqual(root_mcp["mcpServers"]["omnicapability"]["args"], ["-m", "apps.cli.main", "serve", "--mcp"])

    def test_1102_verified_and_55_per_department_milestone(self) -> None:
        rep = verify_registry(self.client.registry)
        self.assertEqual(rep["integrity_failed"], 0)
        self.assertGreaterEqual(rep["verified_countable"], 1102)
        stats = self.client.stats()
        for dept, cnt in stats["by_department_verified"].items():
            self.assertGreaterEqual(cnt, 55, msg=f"Department {dept} has only {cnt} verified tools.")
