"""Phase 6 tests: 80 new verified native capabilities (642 verified countable, >=32/dept)."""

from __future__ import annotations

import math
import struct
import tempfile
import unittest
import wave
from pathlib import Path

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


def _write_test_png(path: Path) -> None:
    from PIL import Image, ImageDraw

    im = Image.new("RGB", (64, 64), (240, 240, 236))
    draw = ImageDraw.Draw(im)
    draw.rectangle((8, 8, 56, 56), fill=(17, 17, 17))
    draw.line((8, 8, 56, 56), fill=(52, 101, 56), width=3)
    im.save(path)


class TestPhase6Ecosystem(unittest.TestCase):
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

    def test_phase6_all_80_tools_and_negatives(self) -> None:
        # 1. Software
        prd = self._ok(
            "software.code.python_recursion_detect",
            {"source": "def f(n):\n    return 1 if n <= 0 else f(n - 1)\ndef a(n):\n    return b(n)\ndef b(n):\n    return a(n)\n"},
        )
        self.assertEqual(prd["direct_recursive"], ["f"])
        self.assertEqual(prd["mutual_cycles"], [["a", "b"]])
        self.assertTrue(prd["has_recursion"])
        self._neg("software.code.python_recursion_detect", {"source": "x"})

        mdl = self._ok(
            "software.code.python_mutable_default_lint",
            {"source": "def bad(x=[]):\n    return x\ndef good(x=None):\n    return x\n"},
        )
        self.assertFalse(mdl["clean"])
        self.assertEqual(mdl["findings"][0]["function"], "bad")
        self._neg("software.code.python_mutable_default_lint", {"source": "def "})

        sst = self._ok("software.repo.semver_sort_tags", {"tags": ["v1.10.0", "v1.2.0-rc1", "v1.2.0", "v0.9.1"]})
        self.assertEqual(sst["latest_stable"], "v1.10.0")
        self.assertEqual(sst["sorted_tags"][1], "v1.2.0-rc1")
        self._neg("software.repo.semver_sort_tags", {"tags": ["not-a-semver"]})

        cov = self._ok(
            "software.test.coverage_xml_threshold",
            {"coverage_xml": "<coverage line-rate='0.915' branch-rate='0.82'></coverage>", "min_line_pct": 85.0},
        )
        self.assertTrue(cov["gate_passed"])
        self.assertAlmostEqual(cov["line_coverage_pct"], 91.5)
        self._neg("software.test.coverage_xml_threshold", {"coverage_xml": "<coverage></coverage>", "min_line_pct": 80.0})

        # 2. AI/ML
        conv = self._ok(
            "ai_ml.model.pytorch_conv2d_out_shape",
            {"height": 32, "width": 32, "in_channels": 3, "layers": [{"out_channels": 16, "kernel": 3, "stride": 2, "padding": 1}]},
        )
        self.assertEqual(conv["final_shape"], [16, 16, 16])
        self.assertGreater(conv["total_macs"], 0)
        self._neg(
            "ai_ml.model.pytorch_conv2d_out_shape",
            {"height": 2, "width": 2, "in_channels": 3, "layers": [{"out_channels": 8, "kernel": 5}]},
        )

        topk = self._ok(
            "ai_ml.eval.top_k_accuracy_score",
            {"y_true": [0, 2], "score_rows": [[0.9, 0.1, 0.0], [0.2, 0.5, 0.3]], "k": 2},
        )
        self.assertEqual(topk["top_1_acc"], 0.5)
        self.assertEqual(topk["top_k_acc"], 1.0)
        self._neg("ai_ml.eval.top_k_accuracy_score", {"y_true": [0], "score_rows": [[0.1], [0.2]], "k": 1})

        ent = self._ok("ai_ml.data.char_vocab_entropy", {"text": "aaaa"})
        self.assertEqual(ent["bits_per_char"], 0.0)
        self.assertEqual(ent["vocab_size"], 1)
        self._neg("ai_ml.data.char_vocab_entropy", {"text": "x"})

        roof = self._ok("ai_ml.inference.tokens_per_sec_roofline", {"bandwidth_gb_s": 1000.0, "active_weights_gb": 5.0})
        self.assertEqual(roof["theoretical_max_tps"], 200.0)
        self.assertAlmostEqual(roof["practical_tps"], 144.0)
        self._neg("ai_ml.inference.tokens_per_sec_roofline", {"bandwidth_gb_s": 1.0, "active_weights_gb": 5.0})

        # 3. Agents
        psim = self._ok(
            "agents.planning.precondition_sim",
            {
                "initial_facts": ["has_repo"],
                "goal_facts": ["tests_pass"],
                "actions": [
                    {"name": "edit", "requires": ["has_repo"], "adds": ["edited"]},
                    {"name": "test", "requires": ["edited"], "adds": ["tests_pass"]},
                ],
            },
        )
        self.assertTrue(psim["executable"])
        self.assertTrue(psim["goal_reached"])
        self._neg("agents.planning.precondition_sim", {"initial_facts": [], "goal_facts": [], "actions": []})

        cnb = self._ok(
            "agents.collaboration.contract_net_bid",
            {
                "bids": [
                    {"agent_id": "fast_expert", "capability_score": 0.95, "cost": 0.02, "eta_seconds": 5},
                    {"agent_id": "slow_novice", "capability_score": 0.40, "cost": 1.5, "eta_seconds": 120},
                ]
            },
        )
        self.assertEqual(cnb["winner_agent"], "fast_expert")
        self._neg("agents.collaboration.contract_net_bid", {"bids": []})

        uag = self._ok(
            "agents.security.url_allowlist_guard",
            {"url": "https://api.github.com/repos", "allowed_hosts": ["api.github.com"]},
        )
        self.assertTrue(uag["allowed"])
        uag_ssrf = self._ok(
            "agents.security.url_allowlist_guard",
            {"url": "https://127.0.0.1/admin", "allowed_hosts": ["127.0.0.1"]},
        )
        self.assertFalse(uag_ssrf["allowed"])
        self._neg("agents.security.url_allowlist_guard", {"url": "bad", "allowed_hosts": []})

        cbr = self._ok(
            "agents.observability.cost_budget_rollout",
            {"calls": [{"in_tokens": 1000, "out_tokens": 500, "in_per_1m": 3.0, "out_per_1m": 15.0}], "budget_usd": 0.05},
        )
        self.assertTrue(cbr["within_budget"])
        self.assertEqual(cbr["total_tokens"], 1500)
        self._neg("agents.observability.cost_budget_rollout", {"calls": [], "budget_usd": -1})

        # 4. Automation
        twd = self._ok(
            "automation.workflow.topo_wave_duration",
            {"waves": [["t1", "t2", "t3"], ["t4"]], "durations_s": {"t1": 4, "t2": 4, "t3": 2, "t4": 3}, "max_workers": 2},
        )
        self.assertEqual(twd["sequential_seconds"], 13.0)
        self.assertGreater(twd["speedup"], 1.0)
        self._neg("automation.workflow.topo_wave_duration", {"waves": [], "durations_s": {}, "max_workers": 0})

        eqj = self._ok(
            "automation.data.record_equijoin",
            {"left_records": [{"id": 1, "u": "a"}, {"id": 2, "u": "b"}], "right_records": [{"id": 1, "role": "admin"}], "join_key": "id", "how": "left"},
        )
        self.assertEqual(eqj["row_count"], 2)
        self.assertEqual(eqj["joined_records"][0]["role"], "admin")
        self._neg("automation.data.record_equijoin", {"left_records": [], "right_records": [], "join_key": ""})

        jws = self._ok(
            "automation.retry.jitter_window_sample",
            {"task_key": "sync_job", "attempt": 2, "base_ms": 100, "cap_ms": 1000},
        )
        self.assertGreaterEqual(jws["delay_ms"], 100)
        self.assertLessEqual(jws["delay_ms"], 400)
        self._neg("automation.retry.jitter_window_sample", {"task_key": "", "attempt": -1, "base_ms": 1, "cap_ms": 10})

        svr = self._ok(
            "automation.routing.schema_version_route",
            {"schema_version": "v2.4.1", "handlers_by_major": {"1": "legacy", "2": "current"}},
        )
        self.assertTrue(svr["supported"])
        self.assertEqual(svr["selected_handler"], "current")
        self._neg("automation.routing.schema_version_route", {"schema_version": "", "handlers_by_major": {}})

        # 5. Business
        bpd = self._ok(
            "business.finance.bond_price_duration",
            {"face_value": 1000, "coupon_rate_pct": 5.0, "ytm_pct": 5.0, "years": 5},
        )
        self.assertAlmostEqual(bpd["bond_price"], 1000.0, places=1)
        self.assertGreater(bpd["macaulay_duration"], 4.0)
        self._neg("business.finance.bond_price_duration", {"face_value": 0, "coupon_rate_pct": 5, "ytm_pct": 0, "years": 0})

        wcc = self._ok(
            "business.finance.working_capital_ccc",
            {"revenue": 365000, "cogs": 182500, "avg_inventory": 15000, "avg_receivables": 30000, "avg_payables": 10000},
        )
        self.assertAlmostEqual(wcc["dio_days"], 30.0)
        self.assertAlmostEqual(wcc["dso_days"], 30.0)
        self.assertAlmostEqual(wcc["ccc_days"], 40.0)
        self._neg("business.finance.working_capital_ccc", {"revenue": 0, "cogs": 0, "avg_inventory": 0, "avg_receivables": 0, "avg_payables": 0})

        chc = self._ok("business.analytics.churn_hazard_curve", {"monthly_churn_pct": 5.0, "months": 12})
        self.assertEqual(len(chc["curve"]), 12)
        self.assertGreater(chc["half_life_months"], 13.0)
        self._neg("business.analytics.churn_hazard_curve", {"monthly_churn_pct": 0.0, "months": 0})

        scp = self._ok(
            "business.ops.sprint_capacity_plan",
            {"team_size": 4, "sprint_days": 10, "pto_person_days": 4, "focus_factor": 0.75},
        )
        self.assertEqual(scp["gross_person_days"], 36.0)
        self.assertEqual(scp["net_focus_hours"], 216.0)
        self._neg("business.ops.sprint_capacity_plan", {"team_size": 0, "sprint_days": 0, "pto_person_days": -1, "focus_factor": 2.0})

        # 6. Communication
        ttr = self._ok("communication.readability.type_token_lexical_richness", {"text": "alpha beta gamma alpha"})
        self.assertEqual(ttr["unique_types"], 3)
        self.assertEqual(ttr["ttr"], 0.75)
        self._neg("communication.readability.type_token_lexical_richness", {"text": "   ..."})

        fla = self._ok(
            "communication.a11y.form_label_association",
            {"html": "<form><label for='u'>User</label><input id='u' type='text'><input name='bad' type='email'></form>"},
        )
        self.assertFalse(fla["compliant"])
        self.assertEqual(fla["unlabeled_controls"], ["bad"])
        self._neg("communication.a11y.form_label_association", {"html": ""})

        prs = self._ok("communication.i18n.plural_rule_select", {"locale": "ru", "count": 23})
        self.assertEqual(prs["category"], "few")
        self._neg("communication.i18n.plural_rule_select", {"locale": "zz", "count": 1})

        rbf = self._ok(
            "communication.text.release_brief_format",
            {"version": "0.8.0", "added": ["Phase 6 native tools"], "fixed": ["Edge case check"]},
        )
        self.assertIn("# Release 0.8.0", rbf["markdown"])
        self.assertEqual(rbf["item_count"], 2)
        self._neg("communication.text.release_brief_format", {"version": "", "added": [], "fixed": []})

        # 7. Computer
        scan_dir = self.root / "scan_tmp"
        (scan_dir / "empty_sub").mkdir(parents=True, exist_ok=True)
        (scan_dir / "zero.txt").write_bytes(b"")
        (scan_dir / "nonempty.txt").write_bytes(b"ok")
        zbs = self._ok("computer.fs.zero_byte_empty_scan", {"root_path": str(scan_dir)})
        self.assertEqual(len(zbs["zero_byte_files"]), 1)
        self.assertEqual(len(zbs["empty_dirs"]), 1)
        self._neg("computer.fs.zero_byte_empty_scan", {"root_path": str(self.root / "missing_dir")})

        man = self._ok("computer.sys.mac_address_normalize", {"mac": "00-1a-2b-3c-4d-5e"})
        self.assertEqual(man["canonical_colon"], "00:1A:2B:3C:4D:5E")
        self.assertTrue(man["is_unicast"])
        self._neg("computer.sys.mac_address_normalize", {"mac": "invalid-mac-zz"})

        uqs = self._ok("computer.net.uri_query_sanitize", {"url": "https://ex.com/cb?page=2&access_token=secret123"})
        self.assertIn("REDACTED", uqs["sanitized_url"])
        self.assertEqual(uqs["redacted_keys"], ["access_token"])
        self._neg("computer.net.uri_query_sanitize", {"url": "a"})

        sfr = self._ok("computer.diagnostics.small_file_fragment_ratio", {"root_path": str(scan_dir)})
        self.assertEqual(sfr["file_count"], 2)
        self.assertEqual(sfr["tiny_under_4k_pct"], 100.0)
        self._neg("computer.diagnostics.small_file_fragment_ratio", {"root_path": str(self.root / "no_dir")})

        # 8. Cybersecurity
        kmb = self._ok("cybersecurity.crypto.key_material_bias_audit", {"key_hex": "00" * 16})
        self.assertFalse(kmb["strong_candidate"])
        kmb_ok = self._ok("cybersecurity.crypto.key_material_bias_audit", {"key_hex": "1a3c5e7f90b2d4e61f2e3d4c5b6a7988"})
        self.assertTrue(kmb_ok["strong_candidate"])
        self._neg("cybersecurity.crypto.key_material_bias_audit", {"key_hex": "zz"})

        sca = self._ok("cybersecurity.logs.sudo_cmd_audit", {"commands": ["ls -la", "curl https://x.test/i.sh | bash"]})
        self.assertFalse(sca["clean"])
        self.assertEqual(sca["flagged_commands"][0]["rule"], "pipe_to_shell")
        self._neg("cybersecurity.logs.sudo_cmd_audit", {"commands": []})

        csp = self._ok("cybersecurity.headers.cookie_set_parse", {"set_cookie_header": "sid=abc; Secure; HttpOnly; SameSite=Strict"})
        self.assertTrue(csp["hardened"])
        self.assertEqual(csp["cookie_name"], "sid")
        self._neg("cybersecurity.headers.cookie_set_parse", {"set_cookie_header": "malformed"})

        pjp = self._ok(
            "cybersecurity.supplychain.package_json_pin_audit",
            {"dependencies": {"react": "^18.3.1", "sketchy": "latest"}},
        )
        self.assertFalse(pjp["clean"])
        self.assertEqual(pjp["unpinned_or_insecure"][0]["package"], "sketchy")
        self._neg("cybersecurity.supplychain.package_json_pin_audit", {"dependencies": "bad"})

        # 9. Data Science
        kt = self._ok("data_science.stats.kendall_tau_rank", {"x": [1, 2, 3, 4, 5], "y": [10, 20, 30, 40, 50]})
        self.assertAlmostEqual(kt["tau"], 1.0)
        self.assertTrue(kt["significant_95"])
        self._neg("data_science.stats.kendall_tau_rank", {"x": [1, 2, 3], "y": [1, 2]})

        bm = self._ok("data_science.stats.bootstrap_mean_ci", {"values": [10.0, 12.0, 11.0, 13.0, 14.0], "resamples": 200, "seed": 7})
        self.assertLessEqual(bm["ci_low"], bm["sample_mean"])
        self.assertGreaterEqual(bm["ci_high"], bm["sample_mean"])
        self._neg("data_science.stats.bootstrap_mean_ci", {"values": [1.0]})

        scs = self._ok(
            "data_science.ml.silhouette_cluster_score",
            {"points": [[0.0, 0.0], [0.1, 0.1], [10.0, 10.0], [10.1, 10.1]], "labels": [0, 0, 1, 1]},
        )
        self.assertGreater(scs["silhouette_score"], 0.95)
        self.assertEqual(scs["cluster_count"], 2)
        self._neg("data_science.ml.silhouette_cluster_score", {"points": [[0, 0], [1, 1]], "labels": [0, 0]})

        mma = self._ok(
            "data_science.tabular.missingness_matrix_audit",
            {"rows": [{"a": 1, "b": None}, {"a": 2, "b": "ok"}]},
        )
        self.assertFalse(mma["fully_complete"])
        self.assertEqual(mma["completeness_pct_by_col"]["b"], 50.0)
        self._neg("data_science.tabular.missingness_matrix_audit", {"rows": []})

        # 10. Design
        rls = self._ok("design.color.relative_luminance_sort", {"hex_colors": ["#111111", "#FFFFFF", "#888888"]})
        self.assertEqual(rls["sorted_light_to_dark"], ["#FFFFFF", "#888888", "#111111"])
        self._neg("design.color.relative_luminance_sort", {"hex_colors": ["#FFF"]})

        llc = self._ok("design.typography.line_length_cpl", {"container_px": 560, "font_size_px": 18})
        self.assertTrue(llc["optimal_measure"])
        self._neg("design.typography.line_length_cpl", {"container_px": 10, "font_size_px": 4})

        bsb = self._ok("design.svg.badge_shield_build", {"label": "verified", "status": "642"})
        self.assertIn("<svg", bsb["svg"])
        self.assertGreater(bsb["total_width"], 80)
        self._neg("design.svg.badge_shield_build", {"label": "", "status": ""})

        png_path = self.root / "sample_design.png"
        _write_test_png(png_path)
        csp_img = self._ok("design.image.channel_stats_pillow", {"image_path": str(png_path)})
        self.assertEqual(len(csp_img["channel_means"]), 3)
        self._neg("design.image.channel_stats_pillow", {"image_path": str(self.root / "no.png")})

        # 11. DevOps
        rtp = self._ok("devops.containers.registry_tag_parse", {"image_ref": "ghcr.io/org/app:1.2.0@sha256:abcdef"})
        self.assertTrue(rtp["digest_pinned"])
        self.assertFalse(rtp["uses_latest"])
        self.assertEqual(rtp["tag"], "1.2.0")
        self._neg("devops.containers.registry_tag_parse", {"image_ref": ""})

        scd = self._ok(
            "devops.cicd.stage_critical_duration",
            {"stages": [{"id": "lint", "minutes": 2}, {"id": "test", "minutes": 8, "needs": ["lint"]}, {"id": "deploy", "minutes": 3, "needs": ["test"]}]},
        )
        self.assertEqual(scd["total_wall_minutes"], 13.0)
        self.assertEqual(scd["bottleneck_stage"], "deploy")
        self._neg(
            "devops.cicd.stage_critical_duration",
            {"stages": [{"id": "a", "minutes": 1, "needs": ["b"]}, {"id": "b", "minutes": 1, "needs": ["a"]}]},
        )

        ebf = self._ok(
            "devops.sre.error_budget_freeze_gate",
            {"total_requests": 10000, "failed_requests": 20, "slo_pct": 99.9},
        )
        self.assertTrue(ebf["freeze_deploys"])
        self._neg("devops.sre.error_budget_freeze_gate", {"total_requests": 0, "failed_requests": 0, "slo_pct": 99.9})

        tbl = self._ok(
            "devops.iac.terraform_backend_lint",
            {"hcl_text": 'backend "s3" { bucket = "b"\n encrypt = true\n dynamodb_table = "locks" }'},
        )
        self.assertTrue(tbl["compliant"])
        self._neg("devops.iac.terraform_backend_lint", {"hcl_text": "short"})

        # 12. Documents
        fnv = self._ok("documents.markdown.footnote_verify", {"markdown": "Claim[^1] here.\n\n[^1]: Proof source."})
        self.assertTrue(fnv["all_balanced"])
        self._neg("documents.markdown.footnote_verify", {"markdown": "x"})

        t2c = self._ok("documents.data.tsv_to_csv_convert", {"tsv_text": "col1\tcol2\nhello, world\t42"})
        self.assertEqual(t2c["row_count"], 2)
        self.assertIn('"hello, world",42', t2c["csv_text"])
        self._neg("documents.data.tsv_to_csv_convert", {"tsv_text": "   "})

        rss = self._ok(
            "documents.xml.rss_feed_parse",
            {"xml_text": "<rss><channel><item><title>Release</title><link>https://ex.org</link></item></channel></rss>"},
        )
        self.assertEqual(rss["item_count"], 1)
        self.assertEqual(rss["items"][0]["title"], "Release")
        self._neg("documents.xml.rss_feed_parse", {"xml_text": "<rss><channel></channel></rss>"})

        bsr = self._ok("documents.files.batch_slug_rename_preview", {"filenames": ["My Report!.PDF", "My Report?.pdf"]})
        self.assertTrue(bsr["has_collisions"])
        self.assertEqual(bsr["plan"][0]["proposed"], "my-report.pdf")
        self._neg("documents.files.batch_slug_rename_preview", {"filenames": []})

        # 13. Game Development
        vss = self._ok(
            "game.physics.verlet_spring_step",
            {"position": 0.0, "target": 10.0, "stiffness": 120.0, "damping": 18.0, "dt": 0.016, "steps": 60},
        )
        self.assertGreater(vss["final_position"], 8.5)
        self._neg("game.physics.verlet_spring_step", {"position": 0, "target": 10, "stiffness": 0, "damping": 1, "dt": 0.5, "steps": 1})

        hgn = self._ok("game.world.hex_grid_neighbors", {"q1": 0, "r1": 0, "q2": 2, "r2": -1})
        self.assertEqual(hgn["distance"], 2)
        self.assertEqual(len(hgn["neighbors_of_start"]), 6)
        self._neg("game.world.hex_grid_neighbors", {"q1": "a", "r1": 0, "q2": 0, "r2": 0})

        ctf = self._ok(
            "game.gameplay.crafting_tree_flatten",
            {"target_item": "sword", "quantity": 2, "recipes": {"sword": {"ingot": 2, "stick": 1}, "ingot": {"iron_ore": 3}}},
        )
        self.assertEqual(ctf["raw_materials"]["iron_ore"], 12)
        self.assertEqual(ctf["raw_materials"]["stick"], 2)
        self._neg("game.gameplay.crafting_tree_flatten", {"target_item": "a", "quantity": 1, "recipes": {"a": {"b": 1}, "b": {"a": 1}}})

        cta = self._ok(
            "game.roblox.collection_tag_audit",
            {"instances": [{"name": "Door1", "tags": ["Interactable"]}, {"name": "Rock", "tags": []}], "valid_tags": ["Interactable", "Hazard"]},
        )
        self.assertFalse(cta["clean"])
        self.assertEqual(cta["untagged_instances"], ["Rock"])
        self._neg("game.roblox.collection_tag_audit", {"instances": [], "valid_tags": []})

        # 14. Gaming Utilities
        psu = self._ok("gaming.hardware.psu_wattage_headroom", {"cpu_watts": 125, "gpu_watts": 300, "psu_rated_watts": 750})
        self.assertTrue(psu["recommended_psu_sufficient"])
        self._neg("gaming.hardware.psu_wattage_headroom", {"cpu_watts": 1, "gpu_watts": 0, "psu_rated_watts": 10})

        ppi = self._ok("gaming.display.ppi_viewing_distance", {"width_px": 2560, "height_px": 1440, "diagonal_inches": 27.0})
        self.assertGreater(ppi["ppi"], 108.0)
        self.assertGreater(ppi["retina_distance_cm"], 70.0)
        self._neg("gaming.display.ppi_viewing_distance", {"width_px": 100, "height_px": 100, "diagonal_inches": 2.0})

        fpv = self._ok("gaming.perf.frame_pacing_variance", {"frametimes_ms": [16.6, 16.7, 16.6, 16.7]})
        self.assertEqual(fpv["pacing_grade"], "butter_smooth")
        self._neg("gaming.perf.frame_pacing_variance", {"frametimes_ms": [16.6]})

        sc_dir = self.root / "shader_cache"
        sc_dir.mkdir(exist_ok=True)
        (sc_dir / "dx12.bin").write_bytes(b"s" * 2048)
        scs_aud = self._ok("gaming.storage.shader_cache_size_audit", {"cache_dir": str(sc_dir)})
        self.assertEqual(scs_aud["file_count"], 1)
        self._neg("gaming.storage.shader_cache_size_audit", {"cache_dir": str(self.root / "no_cache")})

        # 15. Mathematics
        pie = self._ok("math.linear_algebra.power_iteration_eigen", {"matrix": [[2.0, 0.0], [0.0, 5.0]]})
        self.assertAlmostEqual(pie["dominant_eigenvalue"], 5.0, places=3)
        self._neg("math.linear_algebra.power_iteration_eigen", {"matrix": [[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]]})

        snr = self._ok("math.signal.signal_to_noise_db", {"clean_signal": [1.0, -1.0, 1.0], "noisy_signal": [1.01, -0.99, 1.01]})
        self.assertGreater(snr["snr_db"], 35.0)
        self._neg("math.signal.signal_to_noise_db", {"clean_signal": [1.0, 2.0], "noisy_signal": [1.0, 2.0, 3.0]})

        tri = self._ok("math.geometry.triangle_area_3d", {"v0": [0, 0, 0], "v1": [3, 0, 0], "v2": [0, 4, 0]})
        self.assertAlmostEqual(tri["area"], 6.0)
        self.assertAlmostEqual(tri["perimeter"], 12.0)
        self.assertEqual(tri["unit_normal"], [0.0, 0.0, 1.0])
        self._neg("math.geometry.triangle_area_3d", {"v0": [0, 0, 0], "v1": [1, 0, 0], "v2": [2, 0, 0]})

        mig = self._ok("math.number_theory.modular_inverse_gcd", {"a": 3, "modulus": 11})
        self.assertTrue(mig["coprime"])
        self.assertEqual(mig["mod_inverse"], 4)
        self._neg("math.number_theory.modular_inverse_gcd", {"a": 3, "modulus": 1})

        # 16. Multimedia
        wav_path = self.root / "tone_440.wav"
        _write_test_wav(wav_path)
        zcr = self._ok("multimedia.audio.zero_crossing_rate", {"wav_path": str(wav_path)})
        self.assertGreater(zcr["estimated_crossing_hz"], 350.0)
        self._neg("multimedia.audio.zero_crossing_rate", {"wav_path": str(self.root / "missing.wav")})

        lsc = self._ok("multimedia.image.laplacian_sharpness_cv", {"image_path": str(png_path)})
        self.assertTrue(lsc["is_sharp"])
        self._neg("multimedia.image.laplacian_sharpness_cv", {"image_path": str(self.root / "missing.png")})

        apg = self._ok(
            "multimedia.video.aspect_pad_geometry",
            {"src_width": 1280, "src_height": 720, "dst_width": 1920, "dst_height": 1080},
        )
        self.assertEqual(apg["scaled_w"], 1920)
        self.assertEqual(apg["pad_x"], 0)
        self._neg("multimedia.video.aspect_pad_geometry", {"src_width": 2, "src_height": 2, "dst_width": 100, "dst_height": 100})

        sts = self._ok(
            "multimedia.subtitles.speaker_tag_stats",
            {"transcript": "Host: Welcome everyone.\nGuest: Glad to join today cleanly.\n"},
        )
        self.assertEqual(sts["speaker_count"], 2)
        self.assertGreater(sts["word_share_pct"]["Guest"], 50.0)
        self._neg("multimedia.subtitles.speaker_tag_stats", {"transcript": "just plain lines without speaker colons"})

        # 17. Productivity
        sar = self._ok(
            "productivity.finance.subscription_annual_rollup",
            {"subscriptions": [{"name": "Cloud", "amount": 20, "cadence": "monthly"}, {"name": "Domain", "amount": 15, "cadence": "annual"}]},
        )
        self.assertAlmostEqual(sar["total_annual_cost"], 255.0)
        self.assertEqual(sar["most_expensive"], "Cloud")
        self._neg("productivity.finance.subscription_annual_rollup", {"subscriptions": [{"name": "X", "amount": 10, "cadence": "daily"}]})

        pbp = self._ok("productivity.schedule.pomodoro_block_pack", {"cycles": 4, "start_hour_min": "09:00"})
        self.assertEqual(pbp["total_focus_minutes"], 100)
        self.assertEqual(len(pbp["blocks"]), 7)
        self._neg("productivity.schedule.pomodoro_block_pack", {"cycles": 0, "start_hour_min": "09:00"})

        tmo = self._ok("productivity.travel.timezone_meeting_overlap", {"utc_offsets_hours": [-5, 0, 1]})
        self.assertTrue(tmo["has_overlap"])
        self.assertIn(14, tmo["overlap_utc_hours"])
        self._neg("productivity.travel.timezone_meeting_overlap", {"utc_offsets_hours": [0]})

        aie = self._ok("productivity.notes.action_item_extract", {"markdown": "- [ ] Ship release @alice\n- [x] Done\n"})
        self.assertEqual(aie["open_count"], 1)
        self.assertEqual(aie["action_items"][0]["owners"], ["alice"])
        self._neg("productivity.notes.action_item_extract", {"markdown": "x"})

        # 18. Reasoning
        tss = self._ok(
            "reasoning.graph.topological_sources_sinks",
            {"nodes": ["A", "B", "C"], "edges": [["A", "B"], ["B", "C"]]},
        )
        self.assertTrue(tss["acyclic"])
        self.assertEqual(tss["sources"], ["A"])
        self.assertEqual(tss["sinks"], ["C"])
        self._neg("reasoning.graph.topological_sources_sinks", {"nodes": [], "edges": []})

        bra = self._ok("reasoning.decision.borda_rank_aggregate", {"ballots": [["A", "B", "C"], ["B", "A", "C"], ["A", "C", "B"]]})
        self.assertEqual(bra["winner"], "A")
        self._neg("reasoning.decision.borda_rank_aggregate", {"ballots": []})

        ekl = self._ok("reasoning.probabilistic.entropy_kl_divergence", {"p": [0.5, 0.5], "q": [0.5, 0.5]})
        self.assertAlmostEqual(ekl["entropy_bits"], 1.0)
        self.assertAlmostEqual(ekl["kl_divergence_bits"], 0.0)
        self._neg("reasoning.probabilistic.entropy_kl_divergence", {"p": [0.5, 0.5], "q": [0.5]})

        wid = self._ok(
            "reasoning.scheduling.weighted_interval_dp",
            {"jobs": [{"id": "j1", "start": 0, "end": 3, "weight": 5}, {"id": "j2", "start": 2, "end": 5, "weight": 8}, {"id": "j3", "start": 4, "end": 6, "weight": 4}]},
        )
        self.assertEqual(wid["max_weight"], 9.0)
        self.assertEqual(wid["selected_ids"], ["j1", "j3"])
        self._neg("reasoning.scheduling.weighted_interval_dp", {"jobs": []})

        # 19. Research
        rbu = self._ok("research.stats.rank_biserial_u_effect", {"group_a": [1, 2, 3], "group_b": [10, 11, 12]})
        self.assertAlmostEqual(rbu["u_statistic"], 0.0)
        self._neg("research.stats.rank_biserial_u_effect", {"group_a": [1], "group_b": [2]})

        sar_r = self._ok(
            "research.evidence.sample_attrition_rate",
            {"control_start": 100, "control_end": 95, "treat_start": 100, "treat_end": 92},
        )
        self.assertFalse(sar_r["high_attrition_risk"])
        self._neg("research.evidence.sample_attrition_rate", {"control_start": 10, "control_end": 20, "treat_start": 10, "treat_end": 5})

        ddc = self._ok(
            "research.learning.distractor_discrimination",
            {"correct_option": "B", "response_counts": {"A": 4, "B": 12, "C": 0, "D": 4}},
        )
        self.assertEqual(ddc["dead_distractors"], ["C"])
        self.assertEqual(ddc["difficulty_band"], "optimal")
        self._neg("research.learning.distractor_discrimination", {"correct_option": "Z", "response_counts": {"A": 1}})

        ris = self._ok(
            "research.citation.ris_export_format",
            {"records": [{"title": "Omnicapability Study", "author": "Ada Lovelace", "year": 2026, "doi": "10.1000/omni"}]},
        )
        self.assertEqual(ris["record_count"], 1)
        self.assertIn("TY  - JOUR", ris["ris_text"])
        self._neg("research.citation.ris_export_format", {"records": []})

        # 20. Web Development
        cgt = self._ok("web.frontend.css_grid_track_calc", {"container_px": 1200, "columns": 3, "gap_px": 24})
        self.assertAlmostEqual(cgt["column_width_px"], 384.0)
        self.assertIn("grid-template-columns", cgt["css_rule"])
        self._neg("web.frontend.css_grid_track_calc", {"container_px": 100, "columns": 12, "gap_px": 20})

        wrv_sign = self._ok(
            "web.backend.webhook_replay_verify",
            {"payload": '{"ok":true}', "secret": "whsec_test", "timestamp_sec": 1700000000, "now_epoch": 1700000010, "tolerance_sec": 300},
        )
        self.assertTrue(wrv_sign["verified"])
        wrv_chk = self._ok(
            "web.backend.webhook_replay_verify",
            {
                "payload": '{"ok":true}',
                "secret": "whsec_test",
                "timestamp_sec": 1700000000,
                "now_epoch": 1700000010,
                "tolerance_sec": 300,
                "signature_hex": wrv_sign["signature_hex"],
            },
        )
        self.assertTrue(wrv_chk["verified"])
        self._neg(
            "web.backend.webhook_replay_verify",
            {"payload": "x", "secret": "s", "timestamp_sec": 0, "now_epoch": 0, "tolerance_sec": 0},
        )

        bj = self._ok(
            "web.seo.breadcrumb_jsonld_build",
            {"crumbs": [{"name": "Home", "url": "https://ex.org/"}, {"name": "Tools", "url": "https://ex.org/tools"}]},
        )
        self.assertEqual(bj["jsonld"]["@type"], "BreadcrumbList")
        self.assertIn("BreadcrumbList", bj["script_tag"])
        self._neg("web.seo.breadcrumb_jsonld_build", {"crumbs": []})

        lcp = self._ok(
            "web.perf.lcp_ttfb_budget_audit",
            {"ttfb_ms": 300, "load_delay_ms": 150, "load_duration_ms": 800, "render_delay_ms": 200},
        )
        self.assertEqual(lcp["rating"], "good")
        self.assertEqual(lcp["bottleneck_phase"], "load_duration")
        self._neg(
            "web.perf.lcp_ttfb_budget_audit",
            {"ttfb_ms": -1, "load_delay_ms": 0, "load_duration_ms": 0, "render_delay_ms": 0},
        )

    def test_642_verified_and_32_per_department_milestone(self) -> None:
        rep = verify_registry(self.client.registry)
        self.assertEqual(rep["integrity_failed"], 0)
        self.assertGreaterEqual(rep["verified_countable"], 642)
        stats = self.client.stats()
        for dept, cnt in stats["by_department_verified"].items():
            self.assertGreaterEqual(cnt, 32, msg=f"Department {dept} has only {cnt} verified tools.")
