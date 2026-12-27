"""Phase 7 tests: 80 new verified native capabilities (722 verified countable, >=36/dept)."""

from __future__ import annotations

import io
import math
import struct
import tempfile
import unittest
import wave
import zipfile
from pathlib import Path

from core.verification.verifier import verify_registry
from sdk.client import OmniClient


def _write_test_wav(path: Path, sample_rate: int = 8000, seconds: float = 0.2, lead_silence: int = 0) -> None:
    n = int(sample_rate * seconds)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        buf = bytearray(b"\x00\x00" * lead_silence)
        for i in range(n):
            v = int(0.5 * 32767 * math.sin(2.0 * math.pi * 440.0 * i / sample_rate))
            buf.extend(struct.pack("<h", v))
        buf.extend(b"\x00\x00" * lead_silence)
        wf.writeframes(bytes(buf))


class TestPhase7Ecosystem(unittest.TestCase):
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

    def test_phase7_all_80_tools_and_negatives(self) -> None:
        # 1. Software
        pnd = self._ok(
            "software.code.python_nesting_depth_audit",
            {"source": "def deep(x):\n    if x:\n        for i in x:\n            if i:\n                return i\n", "max_allowed": 2},
        )
        self.assertFalse(pnd["clean"])
        self.assertEqual(pnd["depths_by_function"]["deep"], 3)
        self._neg("software.code.python_nesting_depth_audit", {"source": "x"})

        flaky = self._ok(
            "software.test.pytest_junit_flaky_rate",
            {"test_runs": {"test_ok": [True, True], "test_flaky": [True, False, True], "test_bad": [False, False]}},
        )
        self.assertEqual(flaky["flaky_tests"], ["test_flaky"])
        self.assertEqual(flaky["always_failing"], ["test_bad"])
        self._neg("software.test.pytest_junit_flaky_rate", {"test_runs": {}})

        co = self._ok(
            "software.repo.codeowners_route_match",
            {"codeowners_text": "* @core\n*.py @py-team\nsrc/sec.py @sec-team\n", "paths": ["src/sec.py", "README.md"]},
        )
        self.assertEqual(co["owners_by_path"]["src/sec.py"], ["@sec-team"])
        self.assertEqual(co["owners_by_path"]["README.md"], ["@core"])
        self._neg("software.repo.codeowners_route_match", {"codeowners_text": "# comments only", "paths": ["a.py"]})

        lag = self._ok(
            "software.deps.license_allowlist_gate",
            {"packages": {"pydantic": "MIT", "gpl_pkg": "GPL-3.0"}, "allowed_licenses": ["Apache-2.0", "MIT"]},
        )
        self.assertFalse(lag["compliant"])
        self.assertEqual(lag["violations"][0]["package"], "gpl_pkg")
        self._neg("software.deps.license_allowlist_gate", {"packages": {}, "allowed_licenses": ["MIT"]})

        # 2. AI/ML
        mrr = self._ok(
            "ai_ml.evaluation.reciprocal_rank_mrr",
            {"queries": [{"ranked_ids": ["d2", "d1"], "relevant_ids": ["d1"]}, {"ranked_ids": ["d3"], "relevant_ids": ["d3"]}], "k": 5},
        )
        self.assertAlmostEqual(mrr["mrr"], 0.75)
        self.assertEqual(mrr["hits_at_k_ratio"], 1.0)
        self._neg("ai_ml.evaluation.reciprocal_rank_mrr", {"queries": []})

        tflops = self._ok(
            "ai_ml.model.transformer_attention_flops",
            {"num_layers": 32, "d_model": 4096, "d_ff": 14336, "seq_len": 4096},
        )
        self.assertGreater(tflops["flops_per_token"], 10_000_000_000)
        self._neg("ai_ml.model.transformer_attention_flops", {"num_layers": 0, "d_model": 32, "d_ff": 32, "seq_len": 0})

        mhj = self._ok(
            "ai_ml.data.minhash_jaccard_shingles",
            {"text_a": "the quick brown fox jumps", "text_b": "the quick brown fox jumps", "k": 4},
        )
        self.assertTrue(mhj["is_near_duplicate"])
        self.assertAlmostEqual(mhj["jaccard_similarity"], 1.0)
        self._neg("ai_ml.data.minhash_jaccard_shingles", {"text_a": "x", "text_b": "y"})

        cbv = self._ok(
            "ai_ml.inference.continuous_batch_vram_slots",
            {"gpu_vram_gb": 24.0, "weights_gb": 14.5, "kv_per_seq_mb": 256.0, "reserve_gb": 1.5},
        )
        self.assertEqual(cbv["kv_pool_gb"], 8.0)
        self.assertEqual(cbv["max_concurrent_seqs"], 32)
        self._neg("ai_ml.inference.continuous_batch_vram_slots", {"gpu_vram_gb": 8.0, "weights_gb": 10.0, "kv_per_seq_mb": 128.0})

        # 3. Agents
        drf = self._ok(
            "agents.planning.dag_ready_frontier",
            {"steps": [{"id": "s1"}, {"id": "s2", "depends_on": ["s1"]}, {"id": "s3", "depends_on": ["s1"]}], "completed_ids": ["s1"]},
        )
        self.assertEqual(drf["ready_ids"], ["s2", "s3"])
        self.assertFalse(drf["all_done"])
        self._neg("agents.planning.dag_ready_frontier", {"steps": [], "completed_ids": []})

        tle = self._ok(
            "agents.memory.token_lru_evict",
            {"items": [{"id": "sys", "tokens": 50, "pinned": True}, {"id": "low", "tokens": 80, "priority": 0.1}, {"id": "hi", "tokens": 40, "priority": 0.9}], "max_tokens": 100},
        )
        self.assertEqual(tle["kept_ids"], ["sys", "hi"])
        self.assertEqual(tle["evicted_ids"], ["low"])
        self._neg("agents.memory.token_lru_evict", {"items": [], "max_tokens": 0})

        pj_ok = self._ok("agents.security.tool_arg_path_jail", {"workspace_root": str(self.root), "candidate_path": "sub/file.txt"})
        self.assertTrue(pj_ok["allowed"])
        pj_bad = self._ok("agents.security.tool_arg_path_jail", {"workspace_root": str(self.root), "candidate_path": "../../etc/passwd"})
        self.assertFalse(pj_bad["allowed"])
        self._neg("agents.security.tool_arg_path_jail", {"workspace_root": "", "candidate_path": ""})

        rr = self._ok(
            "agents.collaboration.round_robin_load_balance",
            {"agents": [{"agent_id": "a1", "active": 1, "max_slots": 2}, {"agent_id": "a2", "active": 0, "max_slots": 2}], "task_ids": ["t1", "t2"]},
        )
        self.assertEqual(rr["assignments"][0]["agent_id"], "a2")
        self._neg("agents.collaboration.round_robin_load_balance", {"agents": [], "task_ids": []})

        # 4. Automation
        wbf = self._ok(
            "automation.schedule.window_blackout_filter",
            {"timestamps_iso": ["2026-12-27T02:00:00Z", "2026-12-27T10:00:00Z"], "blackout_hours_utc": [2, 3]},
        )
        self.assertEqual(wbf["allowed_timestamps"], ["2026-12-27T10:00:00Z"])
        self.assertEqual(wbf["blocked_count"], 1)
        self._neg("automation.schedule.window_blackout_filter", {"timestamps_iso": [], "blackout_hours_utc": []})

        fmr = self._ok(
            "automation.workflow.fanout_merge_reduce",
            {"records": [{"dept": "eng", "cost": 10}, {"dept": "eng", "cost": 5}, {"dept": "ops", "cost": 3}], "group_key": "dept", "sum_field": "cost"},
        )
        self.assertEqual(fmr["buckets"]["eng"]["sum"], 15.0)
        self.assertEqual(fmr["group_count"], 2)
        self._neg("automation.workflow.fanout_merge_reduce", {"records": [], "group_key": "", "sum_field": ""})

        sbd = self._ok(
            "automation.reporting.sla_breach_digest",
            {"runs": [{"run_id": "r1", "duration_s": 2.0}, {"run_id": "r2", "duration_s": 12.0}], "sla_seconds": 5.0},
        )
        self.assertEqual(sbd["breached_run_ids"], ["r2"])
        self.assertEqual(sbd["compliance_pct"], 50.0)
        self._neg("automation.reporting.sla_breach_digest", {"runs": [], "sla_seconds": 0})

        cro = self._ok(
            "automation.workflow.compensating_rollback_order",
            {"completed_steps": [{"step_id": "reserve", "compensate_action": "release"}, {"step_id": "log"}, {"step_id": "charge", "compensate_action": "refund"}]},
        )
        self.assertEqual([s["compensate_action"] for s in cro["rollback_plan"]], ["refund", "release"])
        self._neg("automation.workflow.compensating_rollback_order", {"completed_steps": []})

        # 5. Business
        sqr = self._ok(
            "business.finance.saas_quick_ratio",
            {"new_mrr": 20000, "expansion_mrr": 10000, "churned_mrr": 4000, "contraction_mrr": 2000},
        )
        self.assertEqual(sqr["quick_ratio"], 5.0)
        self.assertEqual(sqr["health_tier"], "hyper_efficient")
        self._neg("business.finance.saas_quick_ratio", {"new_mrr": 10, "expansion_mrr": 0, "churned_mrr": 0, "contraction_mrr": 0})

        cltv = self._ok(
            "business.finance.gross_margin_cohort_ltv",
            {"monthly_arpa": 100, "gross_margin_pct": 80, "monthly_churn_pct": 2.0, "annual_discount_pct": 12.0},
        )
        self.assertEqual(cltv["undiscounted_ltv"], 4000.0)
        self.assertLess(cltv["discounted_ltv"], cltv["undiscounted_ltv"])
        self._neg("business.finance.gross_margin_cohort_ltv", {"monthly_arpa": 0, "gross_margin_pct": 80, "monthly_churn_pct": 0, "annual_discount_pct": 10})

        epa = self._ok(
            "business.invoicing.early_payment_apr_equivalent",
            {"discount_pct": 2.0, "discount_days": 10, "net_days": 30},
        )
        self.assertGreater(epa["implied_apr_pct"], 36.0)
        self.assertTrue(epa["take_discount_recommended"])
        self._neg("business.invoicing.early_payment_apr_equivalent", {"discount_pct": 2.0, "discount_days": 30, "net_days": 10})

        chr_ = self._ok("business.planning.capacity_hiring_ramp", {"hires_per_quarter": [4, 4, 0], "ramp_weights": [0.25, 0.75, 1.0]})
        self.assertEqual(chr_["effective_fte_by_quarter"], [1.0, 4.0, 7.0])
        self._neg("business.planning.capacity_hiring_ramp", {"hires_per_quarter": [], "ramp_weights": []})

        # 6. Communication
        dcr = self._ok("communication.readability.dale_chall_easy_ratio", {"text": "the cat runs fast over kubernetes", "familiar_words": ["the", "cat", "runs", "fast", "over"]})
        self.assertEqual(dcr["unfamiliar_words"], ["kubernetes"])
        self._neg("communication.readability.dale_chall_easy_ratio", {"text": "...", "familiar_words": ["a"]})

        lul = self._ok("communication.a11y.landmark_unique_labels", {"html": "<nav aria-label='Main'></nav><nav></nav>"})
        self.assertFalse(lul["compliant"])
        self.assertEqual(lul["duplicate_unlabeled_tags"], ["nav"])
        self._neg("communication.a11y.landmark_unique_labels", {"html": ""})

        slv = self._ok("communication.readability.sentence_length_variance", {"text": "Short sentence. Much longer exploratory narrative prose phrase."})
        self.assertEqual(slv["sentence_count"], 2)
        self.assertGreater(slv["stddev_words"], 1.0)
        self._neg("communication.readability.sentence_length_variance", {"text": "One sentence only"})

        lnt = self._ok(
            "communication.accessibility.link_new_tab_rel_audit",
            {"html": "<a href='https://ex.org' target='_blank' rel='noopener'>Docs (opens in new tab)</a><a href='https://bad.org' target='_blank'>Bad</a>"},
        )
        self.assertFalse(lnt["compliant"])
        self.assertEqual(len(lnt["unsafe_or_unannounced"]), 1)
        self._neg("communication.accessibility.link_new_tab_rel_audit", {"html": ""})

        # 7. Computer
        cpu = self._ok("computer.system.cpu_core_topology_probe", {"include_machine": True})
        self.assertGreaterEqual(cpu["logical_cpus"], 1)
        self._neg("computer.system.cpu_core_topology_probe", {"include_machine": "yes"})

        lock_dir = self.root / "locks_tmp"
        lock_dir.mkdir(exist_ok=True)
        (lock_dir / "old.lock").write_text("123", encoding="utf-8")
        sls = self._ok("computer.filesystem.stale_lockfile_scan", {"root_path": str(lock_dir), "max_age_hours": 0.0})
        self.assertEqual(sls["stale_count"], 1)
        self._neg("computer.filesystem.stale_lockfile_scan", {"root_path": str(self.root / "missing_dir")})

        lft = self._ok("computer.filesystem.largest_files_top_n", {"root_path": str(lock_dir), "top_n": 3})
        self.assertEqual(lft["scanned_count"], 1)
        self._neg("computer.filesystem.largest_files_top_n", {"root_path": str(self.root / "missing_dir")})

        csh = self._ok("computer.system.cidr_subnet_hosts_calc", {"cidr": "192.168.10.0/24"})
        self.assertEqual(csh["total_addresses"], 256)
        self.assertEqual(csh["broadcast_address"], "192.168.10.255")
        self._neg("computer.system.cidr_subnet_hosts_calc", {"cidr": "999.999.0.0/24"})

        # 8. Cybersecurity
        hsts = self._ok("cybersecurity.policy.hsts_header_audit", {"header_value": "max-age=63072000; includeSubDomains; preload"})
        self.assertTrue(hsts["meets_1yr_baseline"])
        self.assertTrue(hsts["preload"])
        self._neg("cybersecurity.policy.hsts_header_audit", {"header_value": "no-max-age"})

        sqls = self._ok("cybersecurity.static.sql_concat_sink_scan", {"source": "def q(cur, uid):\n    cur.execute(f'SELECT * FROM users WHERE id={uid}')\n"})
        self.assertFalse(sqls["clean"])
        self._neg("cybersecurity.static.sql_concat_sink_scan", {"source": "def "})

        cur = self._ok("cybersecurity.integrity.chmod_umask_risk_eval", {"octal_mode": "0644", "sensitivity": "secret_key"})
        self.assertFalse(cur["compliant"])
        self.assertTrue(self._ok("cybersecurity.integrity.chmod_umask_risk_eval", {"octal_mode": "0600", "sensitivity": "secret_key"})["compliant"])
        self._neg("cybersecurity.integrity.chmod_umask_risk_eval", {"octal_mode": "999", "sensitivity": "config"})

        cwc = self._ok("cybersecurity.policy.cors_wildcard_cred_check", {"allowed_origins": ["*"], "allow_credentials": True})
        self.assertFalse(cwc["secure"])
        self._neg("cybersecurity.policy.cors_wildcard_cred_check", {"allowed_origins": [], "allow_credentials": True})

        # 9. Data Science
        psc = self._ok("data_science.statistics.pearson_spearman_compare", {"x": [1, 2, 3, 4, 5], "y": [1, 4, 9, 16, 25]})
        self.assertAlmostEqual(psc["spearman_rho"], 1.0)
        self.assertGreater(psc["abs_gap"], 0.0)
        self._neg("data_science.statistics.pearson_spearman_compare", {"x": [1, 2, 3], "y": [1, 2]})

        msw = self._ok("data_science.forecasting.mape_smape_wmape", {"actual": [100.0, 200.0], "forecast": [110.0, 190.0]})
        self.assertAlmostEqual(msw["mae"], 10.0)
        self._neg("data_science.forecasting.mape_smape_wmape", {"actual": [1.0], "forecast": [1.0, 2.0]})

        cku = self._ok("data_science.tabular.cardinality_key_uniqueness", {"rows": [{"id": 1, "env": "prod"}, {"id": 2, "env": "prod"}]})
        self.assertEqual(cku["candidate_keys"], ["id"])
        self.assertEqual(cku["constant_columns"], ["env"])
        self._neg("data_science.tabular.cardinality_key_uniqueness", {"rows": [{"id": 1}]})

        iqf = self._ok("data_science.statistics.iqr_fence_outlier_filter", {"values": [10, 11, 12, 11, 10, 99]})
        self.assertEqual(iqf["outlier_indices"], [5])
        self._neg("data_science.statistics.iqr_fence_outlier_filter", {"values": [1.0]})

        # 10. Design
        msi = self._ok("design.color.mix_srgb_interpolated", {"start_hex": "#000000", "end_hex": "#FFFFFF", "steps": 3})
        self.assertEqual(msi["stops"][0], "#000000")
        self.assertEqual(msi["stops"][-1], "#FFFFFF")
        self._neg("design.color.mix_srgb_interpolated", {"start_hex": "#000", "end_hex": "#FFF", "steps": 1})

        scis = self._ok("design.vector.svg_clean_inline_style", {"svg_text": "<svg onclick='evil()'><script>alert(1)</script><circle cx='5' cy='5' r='3'/></svg>"})
        self.assertEqual(scis["removed_scripts"], 1)
        self.assertEqual(scis["removed_handlers"], 1)
        self.assertNotIn("<script", scis["sanitized_svg"])
        self._neg("design.vector.svg_clean_inline_style", {"svg_text": "<svg>"})

        ggb = self._ok(
            "design.vector.grid_gutter_breakpoint_check",
            {"breakpoints": [{"name": "desktop", "width_px": 1440, "columns": 12, "margin_px": 64, "gutter_px": 24}], "min_col_px": 48},
        )
        self.assertTrue(ggb["all_valid"])
        self._neg("design.vector.grid_gutter_breakpoint_check", {"breakpoints": []})

        apcb = self._ok("design.image.aspect_pad_crop_box", {"src_width": 1920, "src_height": 1080, "target_ratio_w": 1, "target_ratio_h": 1})
        self.assertEqual(apcb["out_width"], 1080)
        self.assertEqual(apcb["crop_box"], [420, 0, 1500, 1080])
        self._neg("design.image.aspect_pad_crop_box", {"src_width": 1, "src_height": 1, "target_ratio_w": 1, "target_ratio_h": 1})

        # 11. DevOps
        pdb = self._ok("devops.containers.k8s_pdb_availability_check", {"replicas": 3, "min_available": 2})
        self.assertTrue(pdb["drain_safe"])
        self.assertEqual(pdb["disruptions_allowed"], 1)
        self._neg("devops.containers.k8s_pdb_availability_check", {"replicas": 3})

        arb = self._ok("devops.cicd.artifact_retention_bytes_est", {"runs_per_day": 100, "artifact_mb_per_run": 64.0, "retention_days": 30})
        self.assertEqual(arb["retained_runs"], 3000.0)
        self.assertAlmostEqual(arb["steady_state_gib"], 187.5)
        self._neg("devops.cicd.artifact_retention_bytes_est", {"runs_per_day": 0, "artifact_mb_per_run": 0, "retention_days": 0})

        lrb = self._ok("devops.observability.log_rate_burst_detect", {"epoch_seconds": [0, 10, 65, 120, 121, 122, 123, 124]})
        self.assertEqual(lrb["peak_per_min"], 5)
        self.assertGreater(lrb["burst_ratio"], 2.0)
        self._neg("devops.observability.log_rate_burst_detect", {"epoch_seconds": [1]})

        hvrl = self._ok("devops.containers.helm_values_required_lint", {"values_yaml": "image:\n  tag: 1.0\nauth:\n  password: changeme\n", "required_paths": ["image.tag", "service.port"]})
        self.assertFalse(hvrl["clean"])
        self.assertEqual(hvrl["missing_paths"], ["service.port"])
        self.assertEqual(hvrl["placeholder_secrets"], ["auth.password"])
        self._neg("devops.containers.helm_values_required_lint", {"values_yaml": "x", "required_paths": []})

        # 12. Documents
        tcac = self._ok("documents.markdown.table_column_align_check", {"markdown": "| A | B |\n|---|---|\n| 1 | 2 |\n"})
        self.assertTrue(tcac["valid"])
        self._neg("documents.markdown.table_column_align_check", {"markdown": "no pipes here"})

        ftn = self._ok("documents.markdown.frontmatter_tag_normalize", {"tags": ["AI Tools", "#ai-tools", "Software Dev"]})
        self.assertEqual(ftn["normalized_tags"], ["ai-tools", "software-dev"])
        self._neg("documents.markdown.frontmatter_tag_normalize", {"tags": ["   "]})

        zbuf = io.BytesIO()
        with zipfile.ZipFile(zbuf, "w") as zf:
            zf.writestr("../../evil.txt", "x")
        zssa = self._ok("documents.archives.zip_slip_safety_audit", {"zip_hex": zbuf.getvalue().hex()})
        self.assertFalse(zssa["safe_to_extract"])
        self.assertEqual(zssa["unsafe_members"], ["../../evil.txt"])
        self._neg("documents.archives.zip_slip_safety_audit", {"zip_hex": "not-valid-hex"})

        rlw = self._ok("documents.text.reading_level_word_stats", {"markdown": "# Title\n\nBody text with [link](https://ex.org).\n\n```py\nx=1\n```\n"})
        self.assertEqual(rlw["heading_count"], 1)
        self.assertEqual(rlw["code_fence_count"], 1)
        self.assertEqual(rlw["link_count"], 1)
        self._neg("documents.text.reading_level_word_stats", {"markdown": "a"})

        # 13. Game Development
        ccrs = self._ok("game.world.chunk_coord_ring_spiral", {"center_x": 0, "center_z": 0, "radius": 1})
        self.assertEqual(ccrs["total_chunks"], 9)
        self.assertEqual(ccrs["chunk_coords"][0], [0, 0])
        self._neg("game.world.chunk_coord_ring_spiral", {"center_x": 0, "center_z": 0, "radius": 99})

        sest = self._ok(
            "game.gameplay.status_effect_stack_tick",
            {"applications": [{"apply_tick": 0, "duration": 5}, {"apply_tick": 2, "duration": 5}, {"apply_tick": 2, "duration": 5}], "max_stacks": 2, "damage_per_stack_per_tick": 10.0, "total_ticks": 5},
        )
        self.assertEqual(sest["peak_stacks"], 2)
        self.assertEqual(sest["total_damage"], 80.0)
        self._neg("game.gameplay.status_effect_stack_tick", {"applications": [], "max_stacks": 0, "damage_per_stack_per_tick": 0, "total_ticks": 0})

        cmr = self._ok(
            "game.economy.crafting_margin_rank",
            {"recipes": [{"item": "elixir", "sell_price": 50, "input_cost": 10, "craft_seconds": 2}, {"item": "sword", "sell_price": 80, "input_cost": 50, "craft_seconds": 10}]},
        )
        self.assertEqual(cmr["best_item"], "elixir")
        self._neg("game.economy.crafting_margin_rank", {"recipes": []})

        dkb = self._ok("game.roblox.datastore_key_budget_audit", {"key": "player_123_inventory", "payload": {"coins": 500}})
        self.assertTrue(dkb["valid"])
        self._neg("game.roblox.datastore_key_budget_audit", {"key": "", "payload": {}})

        # 14. Gaming Utilities
        plf = self._ok("gaming.performance.one_pct_low_fps_calc", {"frametimes_ms": [8.0] * 98 + [20.0, 25.0]})
        self.assertGreater(plf["avg_fps"], plf["low_1pct_fps"])
        self._neg("gaming.performance.one_pct_low_fps_calc", {"frametimes_ms": [8.0]})

        urr = self._ok("gaming.performance.upscale_render_res", {"out_width": 3840, "out_height": 2160, "preset": "quality"})
        self.assertEqual(urr["render_width"], 2560)
        self.assertEqual(urr["render_height"], 1440)
        self._neg("gaming.performance.upscale_render_res", {"out_width": 3840, "out_height": 2160, "preset": "unknown"})

        bld = self._ok("gaming.network.bufferbloat_latency_delta", {"idle_ms": [12.0, 12.2, 12.1], "loaded_ms": [14.0, 14.2, 14.1]})
        self.assertEqual(bld["grade"], "A+")
        self._neg("gaming.network.bufferbloat_latency_delta", {"idle_ms": [1.0], "loaded_ms": [2.0]})

        sbrp = self._ok(
            "gaming.library.save_backup_rotate_plan",
            {"backups": [{"filename": "b1.sav", "epoch": 100}, {"filename": "b2.sav", "epoch": 300}, {"filename": "b3.sav", "epoch": 200}], "keep_count": 2},
        )
        self.assertEqual(sbrp["keep"], ["b2.sav", "b3.sav"])
        self.assertEqual(sbrp["prune_candidates"], ["b1.sav"])
        self._neg("gaming.library.save_backup_rotate_plan", {"backups": [], "keep_count": 0})

        # 15. Mathematics
        mdti = self._ok("math.symbolic.matrix_determinant_trace_inv", {"matrix": [[2, 0], [0, 4]]})
        self.assertAlmostEqual(mdti["determinant"], 8.0)
        self.assertAlmostEqual(mdti["trace"], 6.0)
        self.assertTrue(mdti["invertible"])
        self._neg("math.symbolic.matrix_determinant_trace_inv", {"matrix": [[1, 2, 3]]})

        tci = self._ok("math.numerical.trapezoidal_cumul_integral", {"x": [0.0, 1.0, 2.0], "y": [0.0, 2.0, 4.0]})
        self.assertAlmostEqual(tci["total_area"], 4.0)
        self._neg("math.numerical.trapezoidal_cumul_integral", {"x": [2.0, 1.0], "y": [1.0, 2.0]})

        prt = self._ok("math.engineering.parallel_resistors_thermal", {"resistors_ohm": [100.0, 100.0], "voltage_v": 10.0})
        self.assertAlmostEqual(prt["equivalent_ohm"], 50.0)
        self.assertAlmostEqual(prt["total_power_w"], 2.0)
        self._neg("math.engineering.parallel_resistors_thermal", {"resistors_ohm": [0.0], "voltage_v": 5.0})

        ptp = self._ok("math.probability.poisson_tail_probs", {"lam": 2.0, "k": 2})
        self.assertGreater(ptp["pmf"], 0.25)
        self._neg("math.probability.poisson_tail_probs", {"lam": 0.0, "k": -1})

        # 16. Multimedia
        wav_p = self.root / "phase7_440.wav"
        _write_test_wav(wav_p, lead_silence=800)
        sc = self._ok("multimedia.audio.spectral_centroid_hz", {"wav_path": str(wav_p)})
        self.assertGreater(sc["centroid_hz"], 350.0)
        self._neg("multimedia.audio.spectral_centroid_hz", {"wav_path": str(self.root / "no.wav")})

        soga = self._ok(
            "multimedia.subtitles.srt_overlap_gap_audit",
            {"srt_text": "1\n00:00:01,000 --> 00:00:04,000\nHi\n\n2\n00:00:03,000 --> 00:00:05,000\nOverlap\n"},
        )
        self.assertFalse(soga["clean"])
        self.assertEqual(soga["overlaps"], [1])
        self._neg("multimedia.subtitles.srt_overlap_gap_audit", {"srt_text": "invalid subtitle"})

        sse = self._ok("multimedia.video.storage_size_estimate", {"video_kbps": 8000, "audio_kbps": 192, "duration_seconds": 60})
        self.assertGreater(sse["estimated_mib"], 55.0)
        self._neg("multimedia.video.storage_size_estimate", {"video_kbps": 1, "audio_kbps": 1, "duration_seconds": 0})

        shtt = self._ok("multimedia.audio.silence_head_tail_trim_bounds", {"wav_path": str(wav_p), "threshold_dbfs": -30.0})
        self.assertGreaterEqual(shtt["start_sample"], 800)
        self._neg("multimedia.audio.silence_head_tail_trim_bounds", {"wav_path": str(self.root / "no.wav")})

        # 17. Productivity
        wbd = self._ok("productivity.time.workdays_between_dates", {"start_date": "2026-12-28", "end_date": "2027-01-01", "holidays": ["2027-01-01"]})
        self.assertEqual(wbd["workdays"], 4)
        self._neg("productivity.time.workdays_between_dates", {"start_date": "2026-12-31", "end_date": "2026-12-01"})

        sgm = self._ok("productivity.finance.savings_goal_monthly_deposit", {"goal_amount": 12000, "current_balance": 0, "apr_pct": 0.0, "months": 12})
        self.assertEqual(sgm["monthly_deposit"], 1000.0)
        self._neg("productivity.finance.savings_goal_monthly_deposit", {"goal_amount": 0, "current_balance": 0, "apr_pct": 0, "months": 0})

        mhs = self._ok("productivity.writing.markdown_heading_slugs", {"markdown": "# Intro\n## Setup\n## Setup\n"})
        self.assertEqual([h["slug"] for h in mhs["headings"]], ["#intro", "#setup", "#setup-1"])
        self._neg("productivity.writing.markdown_heading_slugs", {"markdown": "no headings here"})

        hsl = self._ok("productivity.time.habit_streak_longest", {"completed_dates": ["2026-12-01", "2026-12-02", "2026-12-03", "2026-12-05"]})
        self.assertEqual(hsl["longest_streak"], 3)
        self.assertEqual(hsl["latest_streak"], 1)
        self._neg("productivity.time.habit_streak_longest", {"completed_dates": []})

        # 18. Reasoning
        lev = self._ok("reasoning.search.levenshtein_edit_ops", {"source_text": "kitten", "target_text": "sitting"})
        self.assertEqual(lev["distance"], 3)
        self._neg("reasoning.search.levenshtein_edit_ops", {"source_text": "", "target_text": "a"})

        ecss = self._ok("reasoning.constraints.exact_cover_subset_sum", {"numbers": [3, 7, 11, 2], "target": 13})
        self.assertTrue(ecss["feasible"])
        self.assertEqual(sum(ecss["witness_subset"]), 13)
        self._neg("reasoning.constraints.exact_cover_subset_sum", {"numbers": [], "target": 0})

        mas = self._ok("reasoning.probabilistic.markov_absorption_steps", {"q_matrix": [[0.5, 0.25], [0.0, 0.5]], "r_matrix": [[0.25], [0.5]]})
        self.assertAlmostEqual(mas["absorption_probabilities"][0][0], 1.0, places=4)
        self._neg("reasoning.probabilistic.markov_absorption_steps", {"q_matrix": [[0.5, 0.25]], "r_matrix": [[0.5]]})

        cpw = self._ok("reasoning.decision.condorcet_pairwise_winner", {"ballots": [["A", "B", "C"], ["A", "C", "B"], ["B", "A", "C"]]})
        self.assertTrue(cpw["has_winner"])
        self.assertEqual(cpw["condorcet_winner"], "A")
        self._neg("reasoning.decision.condorcet_pairwise_winner", {"ballots": []})

        # 19. Research
        r2b = self._ok("research.citations.ris_to_bibtex_convert", {"ris_text": "TY  - JOUR\nTI  - Test Paper\nAU  - Lovelace, Ada\nPY  - 2026\nER  - \n"})
        self.assertEqual(r2b["entry_count"], 1)
        self.assertIn("@article{lovelace2026_1", r2b["bibtex"])
        self._neg("research.citations.ris_to_bibtex_convert", {"ris_text": "incomplete text"})

        f1r = self._ok("research.learning.f1_rubric_precision_recall", {"predicted_items": ["ast", "dag", "foo"], "gold_items": ["ast", "dag"]})
        self.assertAlmostEqual(f1r["recall"], 1.0)
        self.assertAlmostEqual(f1r["f1"], 0.8)
        self._neg("research.learning.f1_rubric_precision_recall", {"predicted_items": [], "gold_items": []})

        tfidf = self._ok("research.knowledge.tf_idf_cosine_pairs", {"documents": ["python ast graph analysis", "python ast dependency graph", "ocean waves and coral reefs"]})
        self.assertEqual(tfidf["most_similar_pair"], [0, 1])
        self.assertGreater(tfidf["max_similarity"], 0.5)
        self._neg("research.knowledge.tf_idf_cosine_pairs", {"documents": ["only one"]})

        or2 = self._ok("research.stats.odds_ratio_2x2_ci", {"exposed_case": 40, "exposed_ctrl": 10, "unexposed_case": 20, "unexposed_ctrl": 30})
        self.assertAlmostEqual(or2["odds_ratio"], 6.0)
        self._neg("research.stats.odds_ratio_2x2_ci", {"exposed_case": 0, "exposed_ctrl": 10, "unexposed_case": 5, "unexposed_ctrl": 5})

        # 20. Web Development
        ccfv = self._ok("web.frontend.css_clamp_fluid_verify", {"min_px": 16, "max_px": 24, "min_vw": 375, "max_vw": 1440})
        self.assertIn("clamp(16px", ccfv["css_clamp"])
        self.assertGreater(ccfv["tablet_768_px"], 18.0)
        self._neg("web.frontend.css_clamp_fluid_verify", {"min_px": 24, "max_px": 16, "min_vw": 375, "max_vw": 1440})

        etag = self._ok("web.backend.etag_weak_strong_match", {"if_none_match": 'W/"v1"', "current_etag": '"v1"'})
        self.assertTrue(etag["matched"])
        self.assertEqual(etag["http_status"], 304)
        self._neg("web.backend.etag_weak_strong_match", {"if_none_match": "", "current_etag": ""})

        rpe = self._ok(
            "web.seo.robots_disallow_path_eval",
            {"robots_txt": "User-agent: *\nDisallow: /admin\nAllow: /admin/public\n", "user_agent": "Googlebot", "path": "/admin/public/faq"},
        )
        self.assertTrue(rpe["allowed"])
        self._neg("web.seo.robots_disallow_path_eval", {"robots_txt": "x", "user_agent": "", "path": ""})

        sis = self._ok("web.frontend.svg_icon_sprite_build", {"icons": [{"id": "check", "viewbox": "0 0 24 24", "path_d": "M5 12l5 5L20 7"}]})
        self.assertIn('<symbol id="check"', sis["sprite_svg"])
        self.assertEqual(sis["symbol_count"], 1)
        self._neg("web.frontend.svg_icon_sprite_build", {"icons": []})

    def test_722_verified_and_36_per_department_milestone(self) -> None:
        rep = verify_registry(self.client.registry)
        self.assertEqual(rep["integrity_failed"], 0)
        self.assertGreaterEqual(rep["verified_countable"], 722)
        stats = self.client.stats()
        for dept, cnt in stats["by_department_verified"].items():
            self.assertGreaterEqual(cnt, 36, msg=f"Department {dept} has only {cnt} verified tools.")
