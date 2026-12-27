"""Phase 5 tests: Upgraded Workbench UI, expanded benchmarks, and 60 new tools (562 verified, >=28/dept)."""

from __future__ import annotations

import asyncio
import math
import struct
import tempfile
import unittest
import wave
from pathlib import Path

from apps.dashboard.server import create_app
from benchmarks.run_benchmarks import benchmark_orchestrator_and_vectors
from core.verification.verifier import verify_registry
from sdk.client import OmniClient


def _write_test_wav(path: Path, sample_rate: int = 8000, seconds: float = 0.2) -> None:
    n = int(sample_rate * seconds)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        buf = bytearray()
        for i in range(n):
            v = int(0.5 * 32767 * math.sin(2.0 * math.pi * 440.0 * i / sample_rate))
            buf.extend(struct.pack("<h", v))
        wf.writeframes(bytes(buf))


class TestPhase5Ecosystem(unittest.TestCase):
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

    def test_workbench_ui_planner_factory_and_benchmarks(self) -> None:
        app = create_app(workspace_root=Path(__file__).resolve().parents[1])

        async def _get_html() -> tuple[int, str]:
            status = {"code": 0}
            body: list[bytes] = []

            async def receive() -> dict:
                return {"type": "http.request", "body": b"", "more_body": False}

            async def send(msg: dict) -> None:
                if msg["type"] == "http.response.start":
                    status["code"] = msg["status"]
                elif msg["type"] == "http.response.body":
                    body.append(msg.get("body", b""))

            await app({"type": "http", "method": "GET", "path": "/", "query_string": b"", "headers": []}, receive, send)
            return status["code"], b"".join(body).decode("utf-8")

        code, html_body = asyncio.run(_get_html())
        self.assertEqual(code, 200)
        self.assertIn("panel-planner", html_body)
        self.assertIn("panel-factory", html_body)
        self.assertIn("/api/bundles", html_body)

        bench = benchmark_orchestrator_and_vectors(self.root)
        self.assertGreaterEqual(bench["live_registered_tools"], 563)
        self.assertGreater(bench["avg_beam_plan_ms"], 0.0)

    def test_phase5_all_60_tools_and_negatives(self) -> None:
        # Agents
        gc = self._ok("agents.planning.goal_conflict_detect", {"constraints": [{"offline_only": True}, {"requires_network": True}]})
        self.assertFalse(gc["feasible"])
        self._neg("agents.planning.goal_conflict_detect", {"constraints": []})
        cc = self._ok("agents.routing.confidence_calibrate", {"scores": {"tool_a": 0.9, "tool_b": 0.2}})
        self.assertEqual(cc["selected_id"], "tool_a")
        self._neg("agents.routing.confidence_calibrate", {"scores": {}})
        ets = self._ok("agents.memory.episodic_timeline_slice", {"records": [{"id": "e1", "timestamp_iso": "2026-01-01T00:00:00Z", "tags": ["ast"]}], "required_tags": ["ast"]})
        self.assertEqual(ets["matched_ids"], ["e1"])
        self._neg("agents.memory.episodic_timeline_slice", {"records": []})

        # AI/ML
        bl = self._ok("ai_ml.eval.bleu_ngram_score", {"reference": "the quick brown fox jumps over", "hypothesis": "the quick brown fox jumps"})
        self.assertGreater(bl["bleu_4"], 0.5)
        self._neg("ai_ml.eval.bleu_ngram_score", {"reference": "", "hypothesis": "a"})
        skf = self._ok("ai_ml.data.stratified_kfold_indices", {"labels": ["a", "a", "b", "b", "a", "b"], "n_splits": 2})
        self.assertEqual(skf["fold_counts"]["0"], 3)
        self._neg("ai_ml.data.stratified_kfold_indices", {"labels": ["a", "b", "a", "b"], "n_splits": 10})
        kvc = self._ok("ai_ml.inference.kv_vram_concurrency", {"gpu_vram_gb": 6.0, "model_weights_gb": 4.0, "kv_mb_per_request": 128, "reserve_gb": 1.0})
        self.assertEqual(kvc["max_concurrent_requests"], 8)
        self._neg("ai_ml.inference.kv_vram_concurrency", {"gpu_vram_gb": 0.1, "model_weights_gb": 1.0, "kv_mb_per_request": 1})

        # Automation
        co = self._ok("automation.workflow.cron_overlap_detect", {"schedules": [{"job": "j1", "hour": 2, "minute": 0}, {"job": "j2", "hour": 2, "minute": 0}]})
        self.assertFalse(co["collision_free"])
        self._neg("automation.workflow.cron_overlap_detect", {"schedules": [{"job": "only_one", "hour": 0, "minute": 0}]})
        rkd = self._ok("automation.data.record_key_dedup", {"records": [{"id": 1, "v": "a"}, {"id": 1, "v": "b"}], "key_fields": ["id"]})
        self.assertEqual(rkd["removed_count"], 1)
        self._neg("automation.data.record_key_dedup", {"records": [], "key_fields": []})
        pas = self._ok("automation.queue.priority_aging_score", {"jobs": [{"id": "low", "base_priority": 1, "wait_minutes": 100}, {"id": "hi", "base_priority": 5, "wait_minutes": 1}], "aging_per_minute": 0.5})
        self.assertEqual(pas["dispatch_order"][0], "low")
        self._neg("automation.queue.priority_aging_score", {"jobs": [], "aging_per_minute": 0.1})

        # Business
        wa = self._ok("business.finance.wacc_cost_capital", {"equity_value": 800, "debt_value": 200, "cost_of_equity_pct": 10, "cost_of_debt_pct": 5, "tax_rate_pct": 20})
        self.assertAlmostEqual(wa["wacc_pct"], 8.8, places=2)
        self._neg("business.finance.wacc_cost_capital", {"equity_value": 0, "debt_value": 0, "cost_of_equity_pct": 10, "cost_of_debt_pct": 5, "tax_rate_pct": 20})
        nrr = self._ok("business.analytics.nrr_net_retention", {"starting_arr": 1000, "expansion_arr": 250, "contraction_arr": 50, "churned_arr": 50})
        self.assertEqual(nrr["nrr_pct"], 115.0)
        self._neg("business.analytics.nrr_net_retention", {"starting_arr": 0, "expansion_arr": 0, "contraction_arr": 0, "churned_arr": 0})
        abc = self._ok("business.ops.pareto_abc_classify", {"items": [{"sku": "S1", "value": 900}, {"sku": "S2", "value": 80}, {"sku": "S3", "value": 20}]})
        self.assertEqual(abc["classified"][0]["class"], "A")
        self._neg("business.ops.pareto_abc_classify", {"items": [{"sku": "x", "value": 1}]})

        # Communication
        gf = self._ok("communication.readability.gunning_fog_index", {"text": "Sophisticated engineering infrastructure eliminates duplication cleanly."})
        self.assertGreater(gf["fog_index"], 8.0)
        self._neg("communication.readability.gunning_fog_index", {"text": "hi"})
        sl = self._ok("communication.a11y.skip_link_verify", {"html": "<a href='#main'>Skip to main content</a><main id='main'>Hi</main>"})
        self.assertTrue(sl["compliant"])
        self._neg("communication.a11y.skip_link_verify", {"html": "x"})
        mo = self._ok("communication.text.markdown_outline_tree", {"markdown": "# H1\n### Skipped"})
        self.assertFalse(mo["well_structured"])
        self._neg("communication.text.markdown_outline_tree", {"markdown": ""})

        # Computer
        ew = self._ok("computer.sys.endianness_wordsize_info", {})
        self.assertIn(ew["byteorder"], ("little", "big"))
        self._neg("computer.sys.endianness_wordsize_info", {"unexpected": 1})
        dot_dir = self.root / "dot_check"
        dot_dir.mkdir(exist_ok=True)
        (dot_dir / ".env.sample").write_text("X=1", encoding="utf-8")
        hd = self._ok("computer.fs.hidden_dotfiles_audit", {"root_path": str(dot_dir)})
        self.assertEqual(hd["dotfiles"], [".env.sample"])
        self._neg("computer.fs.hidden_dotfiles_audit", {"root_path": str(self.root / "missing")})
        evr = self._ok("computer.diagnostics.env_var_resolve_expand", {"template": "http://${HOST}:8080/${MISS}", "variables": {"HOST": "localhost"}})
        self.assertEqual(evr["unresolved"], ["MISS"])
        self._neg("computer.diagnostics.env_var_resolve_expand", {"template": "", "variables": {}})

        # Cybersecurity
        pb = self._ok("cybersecurity.crypto.pbkdf2_derive_verify", {"password": "pw", "salt_hex": "0011223344556677"})
        pb2 = self._ok("cybersecurity.crypto.pbkdf2_derive_verify", {"password": "pw", "salt_hex": "0011223344556677", "expected_hex": pb["derived_hex"]})
        self.assertTrue(pb2["verified"])
        self._neg("cybersecurity.crypto.pbkdf2_derive_verify", {"password": "", "salt_hex": "00"})
        opr = self._ok("cybersecurity.net.open_ports_risk_score", {"ports": [23, 443]})
        self.assertEqual(opr["risk_grade"], "HIGH_EXPOSURE")
        self._neg("cybersecurity.net.open_ports_risk_score", {"ports": []})
        lcg = self._ok("cybersecurity.sbom.license_copyleft_gate", {"packages": [{"name": "a", "license": "MIT"}, {"name": "b", "license": "GPL-3.0"}]})
        self.assertFalse(lcg["compliant"])
        self._neg("cybersecurity.sbom.license_copyleft_gate", {"packages": []})

        # Data Science
        an = self._ok("data_science.stats.anova_oneway_f", {"groups": [[1, 2, 1], [10, 11, 10], [20, 21, 20]]})
        self.assertTrue(an["significant_95"])
        self._neg("data_science.stats.anova_oneway_f", {"groups": [[1, 2]]})
        sh = self._ok("data_science.stats.shapiro_normality", {"values": [1.0, 2.0, 3.0, 4.0, 5.0]})
        self.assertIn("w_statistic", sh)
        self._neg("data_science.stats.shapiro_normality", {"values": [1.0]})
        qb = self._ok("data_science.transforms.quantile_bin_discretize", {"values": [10, 20, 30, 40], "n_bins": 2})
        self.assertEqual(len(qb["bin_indices"]), 4)
        self._neg("data_science.transforms.quantile_bin_discretize", {"values": [1], "n_bins": 1})

        # Design
        wlm = self._ok("design.color.wcag_large_text_matrix", {"foregrounds": ["#111111", "#CCCCCC"], "backgrounds": ["#FFFFFF"]})
        self.assertEqual(wlm["passing_aa_count"], 1)
        self._neg("design.color.wcag_large_text_matrix", {"foregrounds": [], "backgrounds": []})
        crc = self._ok("design.tokens.css_raw_color_lint", {"css_text": ":root { --a: #111; } body { color: #FF0000; }"})
        self.assertFalse(crc["clean"])
        self._neg("design.tokens.css_raw_color_lint", {"css_text": ""})
        sdn = self._ok("design.charts.svg_donut_chart", {"segments": [{"label": "Pass", "value": 9, "color": "#346538"}, {"label": "Warn", "value": 1, "color": "#956400"}]})
        self.assertIn("<svg", sdn["svg"])
        self._neg("design.charts.svg_donut_chart", {"segments": []})

        # DevOps
        ptb = self._ok("devops.k8s.probe_timing_budget", {"app_boot_seconds": 10, "initial_delay_s": 5, "period_s": 5, "failure_threshold": 3})
        self.assertTrue(ptb["boot_safe"])
        self._neg("devops.k8s.probe_timing_budget", {"app_boot_seconds": 0, "initial_delay_s": 0, "period_s": 0, "failure_threshold": 0})
        lpp = self._ok("devops.logs.latency_p50_p95_p99", {"latencies_ms": [10, 20, 30, 800], "sla_ms": 500})
        self.assertEqual(lpp["sla_breach_pct"], 25.0)
        self._neg("devops.logs.latency_p50_p95_p99", {"latencies_ms": [10]})
        ess = self._ok("devops.iac.env_secret_separation", {"env_entries": {"DB_PASSWORD": "hardcoded_pw", "LOG_LEVEL": "INFO"}})
        self.assertFalse(ess["compliant"])
        self._neg("devops.iac.env_secret_separation", {"env_entries": {}})

        # Documents
        ww = self._ok("documents.text.word_wrap_columns", {"text": "This is a moderately long sentence wrapped cleanly.", "width": 20})
        self.assertGreater(ww["line_count"], 1)
        self._neg("documents.text.word_wrap_columns", {"text": "", "width": 20})
        ccr = self._ok("documents.data.csv_column_reorder", {"csv_text": "a,b\n1,2\n", "columns": ["b", "a"], "rename_map": {"b": "B"}})
        self.assertEqual(ccr["output_columns"], ["B", "a"])
        self._neg("documents.data.csv_column_reorder", {"csv_text": "a,b\n1,2", "columns": ["missing"]})
        ipf = self._ok("documents.files.ignore_pattern_filter", {"paths": ["a.py", "build/out.bin"], "ignore_patterns": ["build"]})
        self.assertEqual(ipf["kept"], ["a.py"])
        self._neg("documents.files.ignore_pattern_filter", {"paths": [], "ignore_patterns": []})

        # Game Dev
        ppa = self._ok("game.physics.projectile_parabola_arc", {"speed_m_s": 20, "angle_deg": 45})
        self.assertGreater(ppa["range_m"], 40.0)
        self._neg("game.physics.projectile_parabola_arc", {"speed_m_s": 0, "angle_deg": 45})
        gpe = self._ok("game.economy.gacha_pity_expectation", {"base_prob": 0.01, "soft_pity_start": 74, "hard_pity": 90})
        self.assertGreater(gpe["expected_pulls"], 40.0)
        self._neg("game.economy.gacha_pity_expectation", {"base_prob": 0.01, "soft_pity_start": 95, "hard_pity": 90})
        sme = self._ok("game.roblox.streaming_memory_estimate", {"density_parts_per_100m2": 50, "target_radius_studs": 128, "avg_kb_per_instance": 4})
        self.assertTrue(sme["low_ram_mobile_safe"])
        self._neg("game.roblox.streaming_memory_estimate", {"density_parts_per_100m2": 0, "target_radius_studs": 10, "avg_kb_per_instance": 1})

        # Gaming
        mbp = self._ok("gaming.display.motion_blur_persistence", {"refresh_hz": 120, "pan_pixels_per_sec": 960})
        self.assertAlmostEqual(mbp["blur_smear_pixels"], 8.0, places=2)
        self._neg("gaming.display.motion_blur_persistence", {"refresh_hz": 10, "pan_pixels_per_sec": 100})
        dur = self._ok("gaming.perf.dlss_upscale_ratio", {"output_width": 2560, "output_height": 1440, "preset": "quality"})
        self.assertGreater(dur["pixel_reduction_pct"], 50.0)
        self._neg("gaming.perf.dlss_upscale_ratio", {"output_width": 100, "output_height": 100, "preset": "invalid"})
        tiw = self._ok("gaming.network.tick_interpolation_window", {"server_tick_hz": 64, "jitter_ms": 2.0})
        self.assertGreater(tiw["recommended_interp_ms"], 30.0)
        self._neg("gaming.network.tick_interpolation_window", {"server_tick_hz": 1, "jitter_ms": 0})

        # Math
        mss = self._ok("math.probability.markov_steady_state", {"transition_matrix": [[0.9, 0.1], [0.5, 0.5]]})
        self.assertAlmostEqual(mss["stationary_distribution"][0], 5.0 / 6.0, places=3)
        self._neg("math.probability.markov_steady_state", {"transition_matrix": [[1, 0]]})
        nr = self._ok("math.calculus.newton_raphson_root", {"expression": "x**2 - 9", "initial_x": 2.0})
        self.assertAlmostEqual(nr["root"], 3.0, places=5)
        self._neg("math.calculus.newton_raphson_root", {"expression": "", "initial_x": 0})
        pip = self._ok("math.geometry.point_in_polygon_wn", {"point": [1.0, 1.0], "polygon": [[0, 0], [4, 0], [4, 4], [0, 4]]})
        self.assertTrue(pip["inside"])
        self._neg("math.geometry.point_in_polygon_wn", {"point": [0], "polygon": []})

        # Multimedia
        wav_p = self.root / "mono5.wav"
        _write_test_wav(wav_p)
        dmp = self._ok("multimedia.audio.dbfs_rms_peak_meter", {"wav_path": str(wav_p)})
        self.assertLess(dmp["peak_dbfs"], 0.0)
        self._neg("multimedia.audio.dbfs_rms_peak_meter", {"wav_path": ""})
        bar_p = self.root / "wide.png"
        crop_p = self.root / "sq.png"
        self._ok("multimedia.video.color_bars_test_png", {"output_path": str(bar_p), "width": 320, "height": 180})
        cac = self._ok("multimedia.image.crop_aspect_center", {"input_path": str(bar_p), "output_path": str(crop_p), "aspect_ratio": "1:1"})
        self.assertEqual(cac["width"], cac["height"])
        self._neg("multimedia.image.crop_aspect_center", {"input_path": "", "output_path": "", "aspect_ratio": "1:1"})
        v2s = self._ok("multimedia.subtitles.vtt_to_srt_convert", {"vtt_text": "WEBVTT\n\n00:01.000 --> 00:02.500\nLine one\n"})
        self.assertIn("00:00:01,000 --> 00:00:02,500", v2s["srt_text"])
        self._neg("multimedia.subtitles.vtt_to_srt_convert", {"vtt_text": "WEBVTT"})

        # Productivity
        gpa = self._ok("productivity.study.gpa_weighted_calc", {"courses": [{"name": "CS", "credits": 4, "grade": "A"}, {"name": "Art", "credits": 2, "grade": "B"}]})
        self.assertAlmostEqual(gpa["gpa"], 3.667, places=2)
        self._neg("productivity.study.gpa_weighted_calc", {"courses": [{"name": "X", "credits": 3, "grade": "Z"}]})
        ics = self._ok("productivity.schedule.ics_event_duration", {"ics_text": "BEGIN:VCALENDAR\nBEGIN:VEVENT\nDTSTART:20261227T090000\nDTEND:20261227T103000\nEND:VEVENT\nEND:VCALENDAR"})
        self.assertEqual(ics["total_hours"], 1.5)
        self._neg("productivity.schedule.ics_event_duration", {"ics_text": "BEGIN:VCALENDAR"})
        mep = self._ok("productivity.finance.mortgage_extra_payment", {"principal": 200000, "apr_pct": 6.0, "years": 30, "extra_monthly": 300})
        self.assertGreater(mep["interest_saved"], 50000.0)
        self._neg("productivity.finance.mortgage_extra_payment", {"principal": 0, "apr_pct": 6, "years": 30, "extra_monthly": 0})

        # Reasoning
        fw = self._ok("reasoning.graph.floyd_warshall_all_pairs", {"nodes": ["A", "B", "C"], "edges": [{"u": "A", "v": "B", "w": 2}, {"u": "B", "v": "C", "w": 3}]})
        self.assertEqual(fw["distances"]["A"]["C"], 5.0)
        self._neg("reasoning.graph.floyd_warshall_all_pairs", {"nodes": ["A"], "edges": []})
        nq = self._ok("reasoning.constraints.nqueens_solve", {"n": 4})
        self.assertTrue(nq["solved"])
        self._neg("reasoning.constraints.nqueens_solve", {"n": 3})
        ha = self._ok("reasoning.optimization.hungarian_assignment", {"cost_matrix": [[4, 1, 3], [2, 0, 5], [3, 2, 2]]})
        self.assertEqual(ha["total_cost"], 5.0)
        self._neg("reasoning.optimization.hungarian_assignment", {"cost_matrix": [[1]]})

        # Research
        chi = self._ok("research.stats.chi2_contingency_table", {"observed_table": [[30, 10], [10, 30]]})
        self.assertTrue(chi["significant_95"])
        self._neg("research.stats.chi2_contingency_table", {"observed_table": [[1]]})
        bdm = self._ok("research.citation.bibtex_dedup_merge", {"bibtex": "@article{k1,\n  title={Same Title}\n}\n@article{k2,\n  title={Same Title}\n}"})
        self.assertEqual(bdm["duplicates_removed"], 1)
        self._neg("research.citation.bibtex_dedup_merge", {"bibtex": "invalid"})
        rws = self._ok("research.education.rubric_weighted_score", {"criteria": [{"name": "Code", "earned": 45, "max_points": 50, "weight": 0.6}, {"name": "Tests", "earned": 40, "max_points": 40, "weight": 0.4}]})
        self.assertEqual(rws["letter_grade"], "A")
        self._neg("research.education.rubric_weighted_score", {"criteria": []})

        # Software
        pua = self._ok("software.code.python_unused_args", {"source": "def f(used, dead):\n    return used + 1\n"})
        self.assertEqual(pua["unused_by_function"]["f"], ["dead"])
        self._neg("software.code.python_unused_args", {"source": ""})
        scc = self._ok("software.deps.semver_conflict_check", {"constraints": [{"package": "pydantic", "min_version": "2.0.0", "max_version": "2.5.0"}, {"package": "pydantic", "min_version": "2.8.0", "max_version": "3.0.0"}]})
        self.assertFalse(scc["resolvable"])
        self._neg("software.deps.semver_conflict_check", {"constraints": []})
        ccl = self._ok("software.git.commit_conventional_lint", {"subjects": ["feat(cli): add graphql", "bad commit msg"]})
        self.assertEqual(ccl["invalid_subjects"], ["bad commit msg"])
        self._neg("software.git.commit_conventional_lint", {"subjects": []})

        # Web Dev
        ala = self._ok("web.frontend.aria_live_audit", {"html": "<div role='status' aria-live='polite'>Saved</div>"})
        self.assertTrue(ala["valid_regions"])
        self._neg("web.frontend.aria_live_audit", {"html": ""})
        cla = self._ok("web.seo.canonical_link_audit", {"html": "<head><link rel='canonical' href='https://example.com/'></head>"})
        self.assertTrue(cla["valid"])
        self._neg("web.seo.canonical_link_audit", {"html": "x"})
        rhr = self._ok("web.backend.rate_header_rfc_build", {"limit": 60, "used": 60, "reset_seconds": 30})
        self.assertTrue(rhr["throttled"])
        self._neg("web.backend.rate_header_rfc_build", {"limit": 0, "used": 0, "reset_seconds": 0})

    def test_562_verified_and_28_per_department_milestone(self) -> None:
        rep = verify_registry(self.client.registry)
        self.assertEqual(rep["integrity_failed"], 0)
        self.assertGreaterEqual(rep["verified_countable"], 562)
        stats = self.client.stats()
        for dept, cnt in stats["by_department_verified"].items():
            self.assertGreaterEqual(cnt, 28, msg=f"Department {dept} has only {cnt} verified tools.")
