"""Phase 4 tests: GraphQL SDL compiler, Dashboard Phase 3 routes, CLI commands, and 63 new tools (502 verified)."""

from __future__ import annotations

import asyncio
import json
import math
import struct
import tempfile
import unittest
import wave
from pathlib import Path

from click.testing import CliRunner

from apps.cli.main import cli
from apps.dashboard.server import create_app
from core.verification.verifier import verify_registry
from sdk.client import OmniClient


def _write_stereo_wav(path: Path, sample_rate: int = 8000, seconds: float = 0.2) -> None:
    n = int(sample_rate * seconds)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        buf = bytearray()
        for i in range(n):
            v = int(0.4 * 32767 * math.sin(2.0 * math.pi * 440.0 * i / sample_rate))
            buf.extend(struct.pack("<hh", v, v))
        wf.writeframes(bytes(buf))


class TestPhase4Ecosystem(unittest.TestCase):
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

    def test_graphql_importer_dashboard_routes_and_cli(self) -> None:
        sdl = """
        type Query {
          getProject(id: ID!, includeStats: Boolean): Project
        }
        type Mutation {
          createIssue(title: String!, priority: Int): Issue
        }
        """
        sdl_path = self.root / "schema.graphql"
        sdl_path.write_text(sdl, encoding="utf-8")
        specs = self.client.graphql.compile_connectors(sdl, namespace="tracker", endpoint_url="https://api.example.com")
        self.assertEqual(len(specs), 2)
        self.assertTrue(all(s.capability_type == "connector" and s.verification_status == "unverified" for s in specs))
        self.assertEqual(specs[0].input_schema["required"], ["id"])

        with self.assertRaises(ValueError):
            self.client.graphql.compile_connectors("scalar DateTime", namespace="bad")

        runner = CliRunner()
        r_gql = runner.invoke(cli, ["--workspace", str(self.root), "graphql", "import", str(sdl_path), "--namespace", "tracker"])
        self.assertEqual(r_gql.exit_code, 0, msg=r_gql.output)
        self.assertEqual(len(json.loads(r_gql.output)), 2)

        r_bnd = runner.invoke(cli, ["--workspace", str(self.root), "bundle", "list"])
        self.assertEqual(r_bnd.exit_code, 0, msg=r_bnd.output)
        self.assertEqual(len(json.loads(r_bnd.output)), 5)

        app = create_app(workspace_root=Path(__file__).resolve().parents[1])

        def asgi_get(path: str, query_string: bytes = b"") -> tuple[int, dict]:
            status_holder = {"code": 0}
            chunks: list[bytes] = []

            async def _run() -> None:
                async def receive() -> dict:
                    return {"type": "http.request", "body": b"", "more_body": False}

                async def send(msg: dict) -> None:
                    if msg["type"] == "http.response.start":
                        status_holder["code"] = msg["status"]
                    elif msg["type"] == "http.response.body":
                        chunks.append(msg.get("body", b""))

                await app(
                    {
                        "type": "http",
                        "method": "GET",
                        "path": path,
                        "query_string": query_string,
                        "headers": [],
                    },
                    receive,
                    send,
                )

            asyncio.run(_run())
            return status_holder["code"], json.loads(b"".join(chunks).decode("utf-8"))

        st1, d1 = asgi_get("/api/bundles")
        self.assertEqual(st1, 200)
        self.assertEqual(len(d1["bundles"]), 5)

        st2, d2 = asgi_get("/api/plan", b"objective=compute+npv")
        self.assertEqual(st2, 200)
        self.assertTrue(len(d2["beam_candidates"]) >= 1)

        st3, d3 = asgi_get("/api/factory/maintenance")
        self.assertEqual(st3, 200)
        self.assertEqual(d3["integrity_failed"], 0)
        self.assertEqual(d3["synthesizable_negative_coverage"], d3["total_audited"])

    def test_phase4_all_63_tools_and_negatives(self) -> None:
        # Cybersecurity (4)
        jwt_ok = self._ok("cybersecurity.jwt.claims_exp_audit", {"alg": "RS256", "claims": {"iat": 100, "exp": 500}, "now_epoch": 200})
        self.assertTrue(jwt_ok["valid"])
        self._neg("cybersecurity.jwt.claims_exp_audit", {"alg": "", "claims": {}, "now_epoch": 0})
        spf = self._ok("cybersecurity.net.dns_spf_dmarc_lint", {"spf_record": "v=spf1 include:_spf.ex.com -all", "dmarc_record": "v=DMARC1; p=reject"})
        self.assertTrue(spf["strict_posture"])
        self._neg("cybersecurity.net.dns_spf_dmarc_lint", {"spf_record": "x", "dmarc_record": "y"})
        lpd = self._ok("cybersecurity.access.least_privilege_diff", {"before_perms": ["read"], "after_perms": ["read", "*"]})
        self.assertTrue(lpd["escalation_risk"])
        self._neg("cybersecurity.access.least_privilege_diff", {"before_perms": "bad"})
        ts = self._ok("cybersecurity.supplychain.typosquat_score", {"candidate_packages": ["reqeusts"], "trusted_packages": ["requests"]})
        self.assertFalse(ts["clean"])
        self._neg("cybersecurity.supplychain.typosquat_score", {"candidate_packages": [], "trusted_packages": []})

        # DevOps (4)
        hpa = self._ok("devops.k8s.hpa_autoscale_sim", {"current_replicas": 2, "current_util_pct": 100, "target_util_pct": 50, "min_replicas": 1, "max_replicas": 6})
        self.assertEqual(hpa["desired_replicas"], 4)
        self._neg("devops.k8s.hpa_autoscale_sim", {"current_replicas": 1, "current_util_pct": 50, "target_util_pct": 50, "min_replicas": 5, "max_replicas": 2})
        mj = self._ok("devops.ci.matrix_job_count", {"axes": {"os": ["ubuntu", "win"], "py": ["3.11", "3.12"]}})
        self.assertEqual(mj["total_jobs"], 4)
        self._neg("devops.ci.matrix_job_count", {"axes": {}})
        br = self._ok("devops.slo.burn_rate_alert", {"slo_target_pct": 99.9, "observed_error_rate": 0.02})
        self.assertEqual(br["alert_tier"], "page_critical")
        self._neg("devops.slo.burn_rate_alert", {"slo_target_pct": 50.0, "observed_error_rate": 0.1})
        rpo = self._ok("devops.backup.rpo_rto_verify", {"backup_interval_min": 15, "snapshot_gb": 10, "restore_mb_per_sec": 200, "target_rpo_min": 30, "target_rto_min": 15})
        self.assertTrue(rpo["rpo_met"] and rpo["rto_met"])
        self._neg("devops.backup.rpo_rto_verify", {"backup_interval_min": 0, "snapshot_gb": 1, "restore_mb_per_sec": 1, "target_rpo_min": 1, "target_rto_min": 1})

        # Business (4)
        vw = self._ok("business.pricing.van_westendorp_psm", {"too_cheap": [10, 12], "bargain": [15, 18], "expensive": [30, 35], "too_expensive": [45, 50]})
        self.assertGreater(vw["upper_bound_pme"], vw["lower_bound_pmc"])
        self._neg("business.pricing.van_westendorp_psm", {"too_cheap": [1], "bargain": [1], "expensive": [1], "too_expensive": [1]})
        dp = self._ok("business.finance.dupont_roe_decompose", {"net_income": 20, "revenue": 100, "avg_assets": 200, "avg_equity": 100})
        self.assertAlmostEqual(dp["roe_pct"], 20.0, places=2)
        self._neg("business.finance.dupont_roe_decompose", {"net_income": 10, "revenue": 0, "avg_assets": 10, "avg_equity": 10})
        ss = self._ok("business.ops.safety_stock_rop", {"avg_daily_demand": 20, "std_daily_demand": 5, "lead_time_days": 4, "service_level": 0.95})
        self.assertGreater(ss["reorder_point"], 80.0)
        self._neg("business.ops.safety_stock_rop", {"avg_daily_demand": 0, "std_daily_demand": 1, "lead_time_days": 1, "service_level": 0.9})
        mn = self._ok("business.sales.magic_number_saas", {"current_q_arr": 1200, "prior_q_arr": 1000, "prior_q_sm_spend": 800})
        self.assertEqual(mn["magic_number"], 1.0)
        self._neg("business.sales.magic_number_saas", {"current_q_arr": 100, "prior_q_arr": 100, "prior_q_sm_spend": 0})

        # Computer (4)
        pl = self._ok("computer.fs.path_length_windows_audit", {"paths": ["CON.txt", "a" * 250]})
        self.assertFalse(pl["portable"])
        self._neg("computer.fs.path_length_windows_audit", {"paths": []})
        mc = self._ok("computer.sys.monotonic_clock_probe", {})
        self.assertGreater(mc["monotonic_ns"], 0)
        self._neg("computer.sys.monotonic_clock_probe", {"bad": 1})
        ip = self._ok("computer.net.ip_address_classify", {"ip_address": "192.168.1.5"})
        self.assertTrue(ip["is_private"])
        self._neg("computer.net.ip_address_classify", {"ip_address": "not_an_ip"})
        le = self._ok("computer.files.line_ending_audit", {"text_samples": {"a.py": "a\nb\n", "b.py": "a\r\nb\n"}})
        self.assertEqual(le["mixed_files"], ["b.py"])
        self._neg("computer.files.line_ending_audit", {"text_samples": {}})

        # Software (2)
        tc = self._ok("software.code.python_type_coverage", {"source": "def f(x: int) -> int:\n    return x\n"})
        self.assertEqual(tc["typed_return_pct"], 100.0)
        self._neg("software.code.python_type_coverage", {"source": "x = 1\ny = 2"})
        cc = self._ok("software.repo.conventional_changelog_group", {"commits": ["feat: add graphql", "fix: guard dup"]})
        self.assertIn("### Features", cc["markdown"])
        self._neg("software.repo.conventional_changelog_group", {"commits": []})

        # AI/ML (3)
        tl = self._ok("ai_ml.data.token_length_percentiles", {"texts": ["a" * 40, "b" * 400], "max_seq_len": 50})
        self.assertEqual(tl["truncated_pct"], 50.0)
        self._neg("ai_ml.data.token_length_percentiles", {"texts": ["a"], "max_seq_len": 16})
        nd = self._ok("ai_ml.eval.ndcg_ranking_score", {"relevances": [3, 2, 1], "k": 3})
        self.assertEqual(nd["ndcg"], 1.0)
        self._neg("ai_ml.eval.ndcg_ranking_score", {"relevances": [], "k": 1})
        ga = self._ok("ai_ml.model.gradient_accum_batch", {"dataset_rows": 128, "micro_batch_size": 8, "num_gpus": 2, "target_global_batch": 64, "epochs": 3})
        self.assertEqual(ga["grad_accum_steps"], 4)
        self._neg("ai_ml.model.gradient_accum_batch", {"dataset_rows": 0, "micro_batch_size": 1, "num_gpus": 1, "target_global_batch": 1, "epochs": 1})

        # Agents (3)
        se = self._ok("agents.memory.salience_evict", {"items": [{"id": "m1", "tokens": 50, "salience": 0.9}, {"id": "m2", "tokens": 80, "salience": 0.2}], "token_budget": 100})
        self.assertEqual(se["kept_ids"], ["m1"])
        self._neg("agents.memory.salience_evict", {"items": [], "token_budget": 10})
        fcs = self._ok("agents.routing.fallback_chain_select", {"candidates": [{"tool_id": "paid", "latency_ms": 10, "local_free": False}, {"tool_id": "free", "latency_ms": 20, "local_free": True}], "max_latency_ms": 50})
        self.assertEqual(fcs["ordered_chain"], ["free", "paid"])
        self._neg("agents.routing.fallback_chain_select", {"candidates": [], "max_latency_ms": 10})
        te = self._ok("agents.eval.trajectory_efficiency", {"step_statuses": ["success", "success"], "optimal_steps": 2})
        self.assertEqual(te["efficiency_score"], 1.0)
        self._neg("agents.eval.trajectory_efficiency", {"step_statuses": [], "optimal_steps": 1})

        # Automation (3)
        cb = self._ok("automation.retry.circuit_breaker_state", {"current_state": "CLOSED", "recent_successes": [False, False, True], "failure_threshold_pct": 50})
        self.assertEqual(cb["next_state"], "OPEN")
        self._neg("automation.retry.circuit_breaker_state", {"current_state": "BAD", "recent_successes": [True], "failure_threshold_pct": 50})
        sla = self._ok("automation.schedule.sla_window_check", {"scheduled_iso": "2026-01-01T00:00:00Z", "completed_iso": "2026-01-01T00:10:00Z", "max_delay_minutes": 15})
        self.assertTrue(sla["sla_met"])
        self._neg("automation.schedule.sla_window_check", {"scheduled_iso": "bad", "completed_iso": "bad", "max_delay_minutes": 5})
        jp = self._ok("automation.data.json_path_extract", {"payload": {"a": {"b": [10, 20]}}, "paths": ["a.b.1"]})
        self.assertEqual(jp["extracted"]["a.b.1"], 20)
        self._neg("automation.data.json_path_extract", {"payload": {}, "paths": []})

        # Communication (3)
        lp = self._ok("communication.a11y.link_purpose_audit", {"html": "<a href='#'>click here</a>"})
        self.assertFalse(lp["compliant"])
        self._neg("communication.a11y.link_purpose_audit", {"html": ""})
        pr = self._ok("communication.readability.passive_ratio_score", {"text": "The report was reviewed carefully. The team shipped it."})
        self.assertEqual(pr["passive_sentences"], 1)
        self._neg("communication.readability.passive_ratio_score", {"text": ""})
        dl = self._ok("communication.translation.date_locale_format", {"iso_date": "2026-12-27"})
        self.assertEqual(dl["eu"], "27.12.2026")
        self._neg("communication.translation.date_locale_format", {"iso_date": "bad"})

        # Data Science (3)
        psi = self._ok("data_science.stats.psi_population_stability", {"baseline_counts": [50, 50], "current_counts": [50, 50]})
        self.assertEqual(psi["psi"], 0.0)
        self._neg("data_science.stats.psi_population_stability", {"baseline_counts": [1], "current_counts": [1, 2]})
        roc = self._ok("data_science.ml.roc_auc_score", {"y_true": [1, 1, 0, 0], "y_score": [0.9, 0.8, 0.2, 0.1]})
        self.assertEqual(roc["roc_auc"], 1.0)
        self._neg("data_science.ml.roc_auc_score", {"y_true": [1, 1], "y_score": [0.9, 0.8]})
        ohe = self._ok("data_science.transforms.one_hot_encode", {"values": ["b", "a", "b"]})
        self.assertEqual(ohe["categories"], ["a", "b"])
        self._neg("data_science.transforms.one_hot_encode", {"values": []})

        # Design (3)
        fc = self._ok("design.typography.fluid_clamp_css", {"min_px": 16, "max_px": 32, "min_vw_px": 320, "max_vw_px": 1280})
        self.assertTrue(fc["css_clamp"].startswith("clamp("))
        self._neg("design.typography.fluid_clamp_css", {"min_px": 32, "max_px": 16, "min_vw_px": 320, "max_vw_px": 1280})
        tr = self._ok("design.color.tint_shade_ramp", {"base_hex": "#1F4E5F"})
        self.assertEqual(tr["step_count"], 10)
        self._neg("design.color.tint_shade_ramp", {"base_hex": "#11"})
        sp = self._ok("design.svg.sparkline_path", {"values": [1, 3, 2, 5]})
        self.assertIn("<polyline", sp["svg"])
        self._neg("design.svg.sparkline_path", {"values": [1]})

        # Documents (3)
        fm = self._ok("documents.markdown.frontmatter_inject", {"markdown": "# Title\nBody", "properties": {"status": "verified"}})
        self.assertIn("status: verified", fm["updated_markdown"])
        self._neg("documents.markdown.frontmatter_inject", {"markdown": "", "properties": {}})
        yj = self._ok("documents.data.yaml_json_convert", {"content": "key: 123\n", "target_format": "json"})
        self.assertEqual(json.loads(yj["converted"])["key"], 123)
        self._neg("documents.data.yaml_json_convert", {"content": "", "target_format": "json"})
        dps = self._ok("documents.text.diff_patch_stats", {"diff_text": "--- a.py\n+++ b.py\n@@ -1,1 +1,1 @@\n-old\n+new\n"})
        self.assertEqual(dps["added_lines"], 1)
        self._neg("documents.text.diff_patch_stats", {"diff_text": ""})

        # Game Dev (3)
        bz = self._ok("game.math.bezier_cubic_sample", {"p0": [0, 0], "p1": [0, 1], "p2": [1, 1], "p3": [1, 0], "samples": 5})
        self.assertEqual(len(bz["points"]), 5)
        self._neg("game.math.bezier_cubic_sample", {"p0": [0, 0], "p1": [0, 1], "p2": [1, 1], "p3": [1, 0], "samples": 1})
        cdps = self._ok("game.gameplay.cooldown_dps_calc", {"damage_per_cast": 100, "cast_time_s": 1.0, "cooldown_s": 2.0, "mana_cost": 10, "max_mana": 100, "mana_regen_per_s": 6})
        self.assertTrue(cdps["mana_sustainable"])
        self._neg("game.gameplay.cooldown_dps_calc", {"damage_per_cast": 0, "cast_time_s": 1, "cooldown_s": 1, "mana_cost": 0, "max_mana": 10, "mana_regen_per_s": 1})
        qt = self._ok("game.world.quadtree_bounds_pack", {"center_x": 0, "center_y": 0, "entities": [{"id": "e1", "x": 5, "y": 5}]})
        self.assertEqual(qt["quadrants"]["NE"], ["e1"])
        self._neg("game.world.quadtree_bounds_pack", {"center_x": 0, "center_y": 0, "entities": []})

        # Gaming (3)
        ipb = self._ok("gaming.display.input_to_photon_budget", {"mouse_poll_hz": 1000, "fps": 120, "render_queue_frames": 1, "monitor_hz": 144})
        self.assertGreater(ipb["total_latency_ms"], 15.0)
        self._neg("gaming.display.input_to_photon_budget", {"mouse_poll_hz": 10, "fps": 60, "render_queue_frames": 0, "monitor_hz": 60})
        tt = self._ok("gaming.perf.thermal_throttle_detect", {"temps_c": [60, 70, 95], "clocks_mhz": [1800, 1800, 1200], "throttle_temp_c": 90})
        self.assertTrue(tt["throttling_detected"])
        self._neg("gaming.perf.thermal_throttle_detect", {"temps_c": [60], "clocks_mhz": [1800], "throttle_temp_c": 90})
        mod = self._ok("gaming.mod.load_order_conflicts", {"mods": [{"id": "base", "files": ["a.tex"]}, {"id": "patch", "requires": ["base"], "files": ["a.tex"]}]})
        self.assertEqual(len(mod["file_conflicts"]), 1)
        self._neg("gaming.mod.load_order_conflicts", {"mods": []})

        # Math (3)
        chol = self._ok("math.linalg.cholesky_spd_check", {"matrix": [[4, 2], [2, 3]]})
        self.assertTrue(chol["is_spd"])
        self._neg("math.linalg.cholesky_spd_check", {"matrix": [[1, 2]]})
        simp = self._ok("math.numerical.simpson_tabular_integrate", {"x": [0.0, 1.0, 2.0], "y": [0.0, 1.0, 4.0]})
        self.assertAlmostEqual(simp["simpson_integral"], 8.0 / 3.0, places=3)
        self._neg("math.numerical.simpson_tabular_integrate", {"x": [0.0], "y": [0.0]})
        hc = self._ok("math.engineering.heat_conduction_fourier", {"area_m2": 2.0, "delta_t_k": 40.0, "layers": [{"thickness_m": 0.1, "k_w_mk": 0.5}]})
        self.assertAlmostEqual(hc["heat_rate_w"], 400.0, places=2)
        self._neg("math.engineering.heat_conduction_fourier", {"area_m2": 1.0, "delta_t_k": 10.0, "layers": [{"thickness_m": 0.0, "k_w_mk": 1.0}]})

        # Multimedia (3)
        swav = self.root / "stereo.wav"
        _write_stereo_wav(swav)
        spb = self._ok("multimedia.audio.stereo_phase_balance", {"wav_path": str(swav)})
        self.assertEqual(spb["channels"], 2)
        self.assertAlmostEqual(spb["phase_correlation"], 1.0, places=3)
        self._neg("multimedia.audio.stereo_phase_balance", {"wav_path": ""})
        cb_p = self.root / "bars.png"
        cb_res = self._ok("multimedia.video.color_bars_test_png", {"output_path": str(cb_p), "width": 320, "height": 180})
        self.assertEqual(cb_res["width"], 320)
        self._neg("multimedia.video.color_bars_test_png", {"output_path": str(cb_p), "width": 10, "height": 10})
        ex_p = self.root / "stripped.png"
        ex_res = self._ok("multimedia.image.exif_strip_save", {"input_path": str(cb_p), "output_path": str(ex_p)})
        self.assertTrue(ex_res["metadata_cleared"])
        self._neg("multimedia.image.exif_strip_save", {"input_path": "", "output_path": ""})

        # Productivity (3)
        fsi = self._ok("productivity.schedule.free_slot_intersect", {"day_start_min": 540, "day_end_min": 720, "busy_intervals": [[570, 630]], "min_slot_min": 30})
        self.assertEqual(fsi["free_slots"], [[540, 570], [630, 720]])
        self._neg("productivity.schedule.free_slot_intersect", {"day_start_min": 600, "day_end_min": 500, "busy_intervals": [], "min_slot_min": 30})
        eft = self._ok("productivity.finance.emergency_fund_target", {"liquid_savings": 12000, "monthly_essentials": 3000, "target_months": 6})
        self.assertFalse(eft["funded"])
        self._neg("productivity.finance.emergency_fund_target", {"liquid_savings": 0, "monthly_essentials": 0, "target_months": 3})
        nmc = self._ok("productivity.kitchen.nutrition_macro_calc", {"protein_g": 25, "carbs_g": 25, "fat_g": 0})
        self.assertEqual(nmc["total_kcal"], 200.0)
        self._neg("productivity.kitchen.nutrition_macro_calc", {"protein_g": 0, "carbs_g": 0, "fat_g": 0})

        # Reasoning (3)
        bf = self._ok("reasoning.graph.bellman_ford_neg_cycle", {"nodes": ["S", "A", "B"], "edges": [{"u": "S", "v": "A", "w": 5}, {"u": "A", "v": "B", "w": -2}], "source": "S"})
        self.assertEqual(bf["distances"]["B"], 3.0)
        self._neg("reasoning.graph.bellman_ford_neg_cycle", {"nodes": ["S"], "edges": [], "source": "X"})
        rm = self._ok("reasoning.decision.regret_minimax", {"alternatives": ["A", "B"], "payoff_matrix": [[10, 0], [6, 5]]})
        self.assertEqual(rm["best_alternative"], "B")
        self.assertEqual(rm["minimax_regret"], 4.0)
        self._neg("reasoning.decision.regret_minimax", {"alternatives": ["A"], "payoff_matrix": [[1]]})
        ipr = self._ok("reasoning.scheduling.interval_partition_rooms", {"intervals": [[0, 3], [1, 4], [3, 5]]})
        self.assertEqual(ipr["min_resources_required"], 2)
        self._neg("reasoning.scheduling.interval_partition_rooms", {"intervals": [[5, 2]]})

        # Research (3)
        hg = self._ok("research.stats.effect_size_hedges_g", {"control": [10, 11, 12], "treatment": [15, 16, 17]})
        self.assertEqual(hg["magnitude"], "large")
        self._neg("research.stats.effect_size_hedges_g", {"control": [1], "treatment": [2]})
        pss = self._ok("research.stats.power_sample_size", {"effect_size_d": 0.5, "alpha": 0.05, "power": 0.80})
        self.assertGreater(pss["n_per_group"], 50)
        self._neg("research.stats.power_sample_size", {"effect_size_d": 0.0, "alpha": 0.05, "power": 0.80})
        apa = self._ok("research.citation.apa_reference_format", {"authors": "Smith, A.", "year": 2025, "title": "Modular Agents", "venue": "ICLR", "doi": "10.1000/test"})
        self.assertIn("https://doi.org/10.1000/test", apa["apa_citation"])
        self._neg("research.citation.apa_reference_format", {"authors": "x", "year": 2025, "title": "t", "venue": "v"})

        # Web Dev (3)
        csrf = self._ok("web.security.csrf_samesite_audit", {"samesite": "Strict", "http_only": True, "secure": True, "csrf_token_verified": True})
        self.assertTrue(csrf["csrf_protected"])
        self._neg("web.security.csrf_samesite_audit", {"samesite": "Invalid", "http_only": True, "secure": True, "csrf_token_verified": True})
        ss = self._ok("web.frontend.responsive_srcset_build", {"base_path": "/img/hero", "widths": [480, 960], "alt_text": "Hero"})
        self.assertIn("960w", ss["srcset"])
        self._neg("web.frontend.responsive_srcset_build", {"base_path": "", "widths": [480], "alt_text": "H"})
        og = self._ok("web.seo.open_graph_validate", {"html": "<head><meta property='og:title' content='Omni'><meta property='og:description' content='Desc'><meta property='og:image' content='a.png'><meta property='og:type' content='website'></head>"})
        self.assertTrue(og["valid"])
        self._neg("web.seo.open_graph_validate", {"html": "x"})

    def test_502_verified_and_25_per_department_milestone(self) -> None:
        rep = verify_registry(self.client.registry)
        self.assertEqual(rep["integrity_failed"], 0)
        self.assertGreaterEqual(rep["verified_countable"], 502)
        stats = self.client.stats()
        for dept, cnt in stats["by_department_verified"].items():
            # computer has 21 -> now 25 verified + 1 unverified rust binary; all others >= 25? Wait: cybersecurity/devops/business were 21+4=25!
            self.assertGreaterEqual(cnt, 25, msg=f"Department {dept} has only {cnt} verified tools.")
