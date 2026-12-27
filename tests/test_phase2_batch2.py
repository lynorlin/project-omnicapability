"""Phase 2 Batch 2 tests: subprocess worker isolation, workbench workflow/feedback APIs, and 50 new tools."""

from __future__ import annotations

import asyncio
import json
import sys
import tempfile
import unittest
from pathlib import Path

from click.testing import CliRunner
from PIL import Image, ImageDraw

from apps.cli.main import cli
from apps.dashboard.server import create_app
from core.verification.verifier import verify_registry
from sandbox.runner import SandboxTimeoutError, run_sandboxed_subprocess
from sdk.client import OmniClient


class TestPhase2Batch2(unittest.TestCase):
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

    def test_subprocess_timeout_kill_and_dashboard_workflow_feedback(self) -> None:
        with self.assertRaises(SandboxTimeoutError):
            run_sandboxed_subprocess([sys.executable, "-c", "import time; time.sleep(3)"], timeout_seconds=1)

        runner = CliRunner()
        fb_cli = runner.invoke(cli, ["--workspace", str(self.root), "feedback", "agents.planning.htn_expand", "htn", "1"])
        self.assertEqual(fb_cli.exit_code, 0)
        self.assertGreater(json.loads(fb_cli.output)["new_prior"], 0.0)

        app = create_app(workspace_root=Path(__file__).resolve().parents[1])

        def asgi_post(path: str, body_obj: dict) -> tuple[int, dict]:
            raw = json.dumps(body_obj).encode("utf-8")
            scope = {
                "type": "http",
                "asgi": {"version": "3.0"},
                "http_version": "1.1",
                "method": "POST",
                "scheme": "http",
                "path": path,
                "raw_path": path.encode("ascii"),
                "query_string": b"",
                "headers": [(b"content-type", b"application/json")],
                "client": ("127.0.0.1", 50000),
                "server": ("127.0.0.1", 8420),
            }
            sent = False
            status = 500
            chunks: list[bytes] = []

            async def receive() -> dict:
                nonlocal sent
                if not sent:
                    sent = True
                    return {"type": "http.request", "body": raw, "more_body": False}
                return {"type": "http.disconnect"}

            async def send(msg: dict) -> None:
                nonlocal status
                if msg["type"] == "http.response.start":
                    status = msg["status"]
                elif msg["type"] == "http.response.body":
                    chunks.append(msg.get("body", b""))

            asyncio.run(app(scope, receive, send))
            return status, json.loads(b"".join(chunks).decode("utf-8"))

        st_wf, data_wf = asgi_post("/api/workflow/run", {
            "workflow": {
                "workflow_id": "api_wf_test",
                "name": "API Workflow",
                "steps": [
                    {"id": "s1", "tool_id": "design.color.hex_oklch_convert", "inputs": {"hex_color": "#111111"}}
                ],
            },
            "inputs": {},
        })
        self.assertEqual(st_wf, 200)
        self.assertEqual(data_wf["status"], "completed")

        st_fb, data_fb = asgi_post("/api/feedback", {
            "tool_id": "design.color.hex_oklch_convert",
            "query": "oklch",
            "rating": 1,
        })
        self.assertEqual(st_fb, 200)
        self.assertTrue(data_fb["recorded"])

    def test_phase2_agents(self) -> None:
        htn = self._ok("agents.planning.htn_expand", {"root_task": "ship", "methods": {"ship": ["build", "verify"], "build": ["compile"]}})
        self.assertEqual(htn["primitive_steps"], ["compile", "verify"])
        ep = self._ok("agents.memory.episodic_dedup_merge", {"episodes": [{"summary": "ran pytest on core"}, {"summary": "ran pytest on core"}, {"summary": "deployed mcp"}]})
        self.assertEqual(ep["dropped_count"], 1)
        sp = self._ok("agents.routing.specialist_match", {"required_skills": ["ast", "python"], "agents": [{"id": "a1", "skills": ["ast", "python"]}, {"id": "a2", "skills": ["css"]}]})
        self.assertEqual(sp["selected_agent"], "a1")
        cc = self._ok("agents.verification.claim_consistency", {"agent_outputs": {"a1": {"ok": True}, "a2": {"ok": False}}})
        self.assertFalse(cc["consistent"])
        cp = self._ok("agents.observability.trace_critical_path", {"spans": [{"id": "a", "duration_ms": 10}, {"id": "b", "duration_ms": 30, "depends_on": ["a"]}, {"id": "c", "duration_ms": 5, "depends_on": ["a"]}]})
        self.assertEqual(cp["critical_duration_ms"], 40.0)

    def test_phase2_automation(self) -> None:
        fg = self._ok("automation.triggers.file_glob_match", {"paths": ["src/a.py", "src/b.pyc", "README.md"], "include_globs": ["*.py"], "exclude_globs": ["*.pyc"]})
        self.assertEqual(fg["matched_paths"], ["src/a.py"])
        jm = self._ok("automation.data.json_transform_map", {"records": [{"fn": "Ada"}], "mapping": {"first_name": "fn", "role": "role"}, "defaults": {"role": "eng"}})
        self.assertEqual(jm["transformed"][0]["role"], "eng")
        sla = self._ok("automation.workflow.sla_deadline_check", {"steps": [{"id": "s1", "observed_ms": 120, "sla_ms": 100}]})
        self.assertFalse(sla["all_within_sla"])
        tpl = self._ok("automation.notifications.template_render", {"template": "Hi {{name}}", "variables": {"name": "<b>Sam</b>"}, "html_escape": True})
        self.assertEqual(tpl["rendered"], "Hi &lt;b&gt;Sam&lt;/b&gt;")
        ck = self._ok("automation.state.diff_checkpoints", {"before_statuses": {"a": "pending"}, "after_statuses": {"a": "completed", "b": "failed"}})
        self.assertEqual(ck["pending_or_failed"], ["b"])

    def test_phase2_research(self) -> None:
        cit = self._ok("research.citations.apa_mla_format", {"authors": ["Doe, J."], "year": 2026, "title": "Omni", "venue": "OpenConf", "style": "apa"})
        self.assertIn("(2026)", cit["citation"])
        con = self._ok("research.literature.contradiction_numeric", {"claims": [{"source_id": "s1", "metric": "latency", "value": 10}, {"source_id": "s2", "metric": "latency", "value": 50}]})
        self.assertTrue(con["has_contradictions"])
        cur = self._ok("research.learning.curriculum_topo_order", {"prerequisites": {"basics": [], "advanced": ["basics"]}})
        self.assertEqual(cur["study_stages"], [["basics"], ["advanced"]])
        cd = self._ok("research.stats.cohens_d_effect", {"group_a": [1, 2, 3], "group_b": [10, 11, 12]})
        self.assertEqual(cd["magnitude"], "large")
        gl = self._ok("research.knowledge.glossary_extract", {"text": "We use Abstract Syntax Tree (AST) parsing."})
        self.assertIn("AST", gl["glossary"])

    def test_phase2_design(self) -> None:
        okl = self._ok("design.color.hex_oklch_convert", {"hex_color": "#FFFFFF"})
        self.assertAlmostEqual(okl["oklch"]["L"], 1.0, places=3)
        grd = self._ok("design.layout.grid_columns_calc", {"container_px": 1200, "columns": 12, "gutter_px": 20, "margin_px": 40})
        self.assertGreater(grd["column_width_px"], 50)
        img_p = self.root / "edge_test.png"
        im = Image.new("RGB", (64, 64), color=(240, 240, 240))
        ImageDraw.Draw(im).rectangle([16, 16, 48, 48], fill=(20, 20, 20))
        im.save(img_p)
        cv = self._ok("design.image.opencv_edge_stats", {"image_path": str(img_p)})
        self.assertGreater(cv["edge_density_pct"], 0.0)
        hl = self._ok("design.image.histogram_luma", {"image_path": str(img_p)})
        self.assertGreater(hl["mean_luma"], 50.0)
        tw = self._ok("design.tokens.w3c_to_tailwind", {"tokens": {"color": {"canvas": {"$value": "#FBFBFA"}}}})
        self.assertIn("--color-canvas: #FBFBFA;", tw["theme_css"])

    def test_phase2_devops(self) -> None:
        ng = self._ok("devops.networking.nginx_audit", {"nginx_conf": "ssl_protocols TLSv1 TLSv1.2;"})
        self.assertFalse(ng["hardened"])
        tf = self._ok("devops.iac.terraform_vars_audit", {"hcl_text": 'variable "db_password" {\n  default = "hunter2"\n}'})
        self.assertGreaterEqual(len(tf["findings"]), 2)
        cap = self._ok("devops.ops.capacity_pod_sizing", {"target_rps": 1000, "rps_per_pod": 250, "pod_cpu_cores": 1, "pod_mem_gb": 2, "node_cpu_cores": 4, "node_mem_gb": 8})
        self.assertEqual(cap["replicas_needed"], 5)
        logs = self._ok("devops.logs.structured_json_aggregate", {"jsonl_text": '{"level":"info"}\n{"level":"error"}\n'})
        self.assertEqual(logs["error_rate_pct"], 50.0)
        yp = self._ok("devops.cicd.yaml_policy_check", {"yaml_text": "spec:\n  hostPID: true\n", "forbidden_keys": ["hostPID"]})
        self.assertFalse(yp["passed"])

    def test_phase2_gaming(self) -> None:
        vrr = self._ok("gaming.display.refresh_vrr_window", {"max_refresh_hz": 144})
        self.assertEqual(vrr["recommended_fps_cap"], 141)
        vr = self._ok("gaming.perf.vram_texture_budget", {"width": 1024, "height": 1024, "count": 4, "format": "bc7", "include_mipmaps": False})
        self.assertEqual(vr["total_vram_mb"], 4.0)
        d1, d2 = self.root / "sav1", self.root / "sav2"
        d1.mkdir(); d2.mkdir()
        (d1 / "slot.dat").write_bytes(b"old")
        (d2 / "slot.dat").write_bytes(b"new")
        sd = self._ok("gaming.storage.save_manifest_diff", {"baseline_dir": str(d1), "current_dir": str(d2)})
        self.assertEqual(sd["modified"], ["slot.dat"])
        fov = self._ok("gaming.display.fov_aspect_convert", {"hfov_deg": 90, "aspect_w": 16, "aspect_h": 9})
        self.assertAlmostEqual(fov["vfov_deg"], 58.716, places=2)
        poll = self._ok("gaming.input.polling_rate_jitter", {"intervals_us": [1000, 1000, 1000]})
        self.assertEqual(poll["effective_hz"], 1000.0)

    def test_phase2_multimedia(self) -> None:
        raw_wav = self.root / "raw.wav"
        norm_wav = self.root / "norm.wav"
        trim_wav = self.root / "trim.wav"
        self._ok("multimedia.audio.wav_generate_tone", {"output_path": str(raw_wav), "frequency_hz": 440, "duration_seconds": 0.4, "amplitude": 0.2})
        ng = self._ok("multimedia.audio.wav_normalize_gain", {"input_path": str(raw_wav), "output_path": str(norm_wav), "target_peak_dbfs": -1.0})
        self.assertGreater(ng["gain_applied_db"], 5.0)
        tr = self._ok("multimedia.audio.wav_trim_slice", {"input_path": str(norm_wav), "output_path": str(trim_wav), "start_sec": 0.1, "end_sec": 0.3})
        self.assertAlmostEqual(tr["trimmed_duration_sec"], 0.2, places=2)
        ff = self._ok("multimedia.video.ffmpeg_pipeline_build", {"input_file": "in.mov", "output_file": "out.mp4", "preset_mode": "h264_compress"})
        self.assertEqual(ff["argv"][0], "ffmpeg")
        vm = self._ok("multimedia.subtitles.vtt_merge_cues", {"vtt_text": "WEBVTT\n\n00:00:01.000 --> 00:00:02.000\n<b>Hello</b> world"})
        self.assertEqual(vm["transcript"], "Hello world")
        tc = self._ok("multimedia.video.frame_timecode_convert", {"frame": 150, "fps": 30})
        self.assertEqual(tc["timecode"], "00:00:05:00")

    def test_phase2_business(self) -> None:
        cr = self._ok("business.analytics.cohort_retention", {"cohorts": {"2026-01": [100, 60, 40]}})
        self.assertEqual(cr["retention_pct"]["2026-01"], [100.0, 60.0, 40.0])
        rfm = self._ok("business.analytics.rfm_segment", {"customers": [{"id": "c1", "recency_days": 5, "frequency": 12, "monetary": 800}]})
        self.assertEqual(rfm["segments"][0]["segment"], "Champion")
        okr = self._ok("business.planning.okr_progress", {"key_results": [{"name": "tools", "start": 0, "current": 250, "target": 500}]})
        self.assertEqual(okr["objective_score"], 0.5)
        mm = self._ok("business.finance.margin_markup_convert", {"cost": 50, "target_margin_pct": 50})
        self.assertEqual(mm["selling_price"], 100.0)
        self.assertEqual(mm["markup_pct"], 100.0)
        cg = self._ok("business.finance.cagr_calculate", {"start_value": 100, "end_value": 400, "years": 2})
        self.assertAlmostEqual(cg["cagr_pct"], 100.0, places=2)

    def test_phase2_computer(self) -> None:
        cs = self._ok("computer.system.checksum_fnv1a_adler", {"payload": "abc"})
        self.assertEqual(cs["fnv1a_64"], "e71fa2190541574b")
        sy = self._ok("computer.filesystem.symlink_audit", {"directory": str(self.root)})
        self.assertEqual(sy["escape_count"], 0)
        fa = self._ok("computer.filesystem.file_age_buckets", {"directory": str(self.root)})
        self.assertIn("under_24h", fa["buckets"])
        pf = self._ok("computer.diagnostics.port_format_parse", {"netstat_text": "  TCP    127.0.0.1:8420         0.0.0.0:0              LISTENING"})
        self.assertEqual(pf["sockets"][0]["port"], 8420)
        pr = self._ok("computer.system.subprocess_sandbox_probe", {"payload": "abc"})
        self.assertEqual(pr["fnv1a_64"], "e71fa2190541574b")

    def test_phase2_communication(self) -> None:
        sm = self._ok("communication.readability.smog_coleman_liau", {"text": "Computational linguistics investigates systematic language understanding across algorithms."})
        self.assertGreater(sm["polysyllable_count"], 2)
        at = self._ok("communication.a11y.alt_text_lint", {"alt_texts": ["Image of a chart", "photo.jpg"]})
        self.assertFalse(at["passed"])
        ar = self._ok("communication.a11y.aria_role_validate", {"role": "checkbox", "attributes": ["tabindex"]})
        self.assertFalse(ar["valid"])
        ss = self._ok("communication.text.sentence_split_stats", {"text": "Dr. Ada tested v1. Then she logged results."})
        self.assertEqual(ss["sentence_count"], 2)
        ic = self._ok("communication.localization.icu_placeholder_check", {"source_text": "Hello {name}", "translated_text": "Hola {user}"})
        self.assertFalse(ic["valid"])

    def test_total_verified_count(self) -> None:
        rep = verify_registry(self.client.registry)
        self.assertEqual(rep["integrity_failed"], 0)
        self.assertGreaterEqual(rep["verified_countable"], 246)
