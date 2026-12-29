"""Phase 3 tests: CognitiveOrchestrator, ModelGateway, BundleManager, ToolFactory Stage A-G, CLI, and 137 new tools."""

from __future__ import annotations

import hashlib
import json
import math
import shutil
import struct
import tempfile
import unittest
import wave
from pathlib import Path

from click.testing import CliRunner

from apps.cli.main import cli
from core.schema import SchemaValidationError
from core.verification.verifier import verify_registry
from packages.manager import BundleManager
from sdk.client import OmniClient
from security.permissions import PermissionPolicy


def _write_test_wav(path: Path, sample_rate: int = 8000, freq_hz: float = 440.0, seconds: float = 0.25) -> None:
    n = int(sample_rate * seconds)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        frames = bytearray()
        for i in range(n):
            val = int(0.5 * 32767 * math.sin(2.0 * math.pi * freq_hz * i / sample_rate))
            frames.extend(struct.pack("<h", val))
        wf.writeframes(bytes(frames))


class TestPhase3Ecosystem(unittest.TestCase):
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

    def test_phase3_infrastructure_and_cli(self) -> None:
        # ModelGateway upgrades
        rec = self.client.gateway.hardware_aware_recommendation()
        self.assertIn(rec["tier"], ("gpu_workstation", "cpu_multi", "cpu_light"))
        servers = self.client.gateway.discover_local_servers()
        self.assertEqual(len(servers), 3)
        chunks = list(self.client.gateway.generate_stream("hello gateway", chunk_size=10))
        self.assertGreater(len("".join(chunks)), 10)
        parsed = self.client.gateway.generate_structured(
            '{"ok": true, "score": 95}',
            {"type": "object", "required": ["ok", "score"], "properties": {"ok": {"type": "boolean"}, "score": {"type": "integer"}}},
        )
        self.assertTrue(parsed["ok"])
        with self.assertRaises(SchemaValidationError):
            self.client.gateway.generate_structured("not json text", {"type": "object"})
        fb = self.client.gateway.generate_with_fallback(
            "fallback prompt",
            providers=[("nonexistent_provider", "x"), ("deterministic_offline", "local-deterministic")],
        )
        self.assertEqual(fb.provider, "deterministic_offline")

        # CognitiveOrchestrator beam + compound + cross_verify
        plan = self.client.orchestrator.plan("compute networkx pagerank graph scores", top_k=3)
        self.assertTrue(len(plan.beam_candidates) >= 1)
        self.assertGreater(plan.beam_candidates[0]["beam_score"], 0.0)
        comp = self.client.orchestrator.execute_compound_objective(
            "checksum fnv1a adler and then contrast check",
            step_inputs={
                "step_1": {"payload": "omni"},
                "step_2": {"foreground": "#000000", "background": "#FFFFFF"},
            },
            checkpoint_dir=self.root / ".omni" / "checkpoints",
        )
        self.assertTrue(comp.verified)
        self.assertEqual(comp.workflow_result.status, "completed")
        cv = self.client.orchestrator.cross_verify_candidates(
            "checksum",
            {"payload": "phase3"},
            compare_key="fnv1a_64",
            tool_ids=["computer.system.checksum_fnv1a_adler", "computer.system.subprocess_sandbox_probe"],
        )
        self.assertTrue(cv.agreed)

        # BundleManager + Factory Stage A/D/E/G
        repo_root = Path(__file__).resolve().parents[1]
        bundles_yaml = repo_root / "packages" / "bundles.yaml"
        mgr = BundleManager(bundles_yaml, self.client.registry)
        self.assertIn("ai_and_data", mgr.list_bundles())
        resolved = mgr.resolve_bundle("ai_and_data")
        self.assertEqual(resolved.missing_dependencies, [])
        self.assertGreaterEqual(resolved.verified_tool_count, 80)
        manifest_path = self.root / "ai_bundle.json"
        mgr.export_bundle_manifest("ai_and_data", manifest_path)
        self.assertTrue(manifest_path.exists())

        gaps = self.client.factory.discover_taxonomy_gaps(repo_root / "registry" / "taxonomy" / "departments.yaml")
        self.assertEqual(len(gaps), 20)
        sweep = self.client.factory.run_maintenance_sweep()
        self.assertEqual(sweep["integrity_failed"], 0)
        prop_cases = self.client.factory.synthesize_property_tests(
            self.client.registry.get("business.metrics.rule_of_40_score"),
            {"revenue_growth_pct": 25, "ebitda_margin_pct": 20},
        )
        self.assertEqual(len(prop_cases), 2)

        # CLI new commands
        runner = CliRunner()
        r_plan = runner.invoke(cli, ["--workspace", str(self.root), "plan", "calculate net present value npv"])
        self.assertEqual(r_plan.exit_code, 0, msg=r_plan.output)
        self.assertIn("beam_candidates", r_plan.output)
        r_gw = runner.invoke(cli, ["--workspace", str(self.root), "gateway", "status"])
        self.assertEqual(r_gw.exit_code, 0, msg=r_gw.output)

    def test_agents_and_automation_ext2(self) -> None:
        dag = self._ok("agents.planning.dependency_order", {"tasks": [{"id": "a"}, {"id": "b", "depends_on": ["a"]}]})
        self.assertEqual(dag["flat_order"], ["a", "b"])
        self._neg("agents.planning.dependency_order", {"tasks": [{"id": "a", "depends_on": ["missing"]}]})

        sc = self._ok("agents.routing.schema_compat", {
            "upstream_output_schema": {"properties": {"summary": {"type": "string"}}},
            "downstream_input_schema": {"required": ["summary"], "properties": {"summary": {"type": "string"}}},
        })
        self.assertTrue(sc["compatible"])
        self._neg("agents.routing.schema_compat", {"upstream_output_schema": "bad"})

        lg = self._ok("agents.execution.loop_guard", {"action_history": ["a", "b", "a", "b"]})
        self.assertTrue(lg["loop_detected"])
        self._neg("agents.execution.loop_guard", {"action_history": []})

        wm = self._ok("agents.memory.watermark_check", {"context_limit": 1000, "segment_tokens": {"sys": 300, "hist": 550}})
        self.assertTrue(wm["needs_compaction"])
        self._neg("agents.memory.watermark_check", {"context_limit": 100, "segment_tokens": {}})

        pe = self._ok("agents.security.policy_enforce", {"required_permissions": ["filesystem:read"], "allowed_permissions": ["filesystem:read"]})
        self.assertTrue(pe["permitted"])
        self._neg("agents.security.policy_enforce", {"required_permissions": "bad"})

        cv = self._ok("agents.execution.call_validate", {"arguments": {"x": 1}, "input_schema": {"required": ["x"], "properties": {"x": {"type": "integer"}}}})
        self.assertTrue(cv["valid"])
        self._neg("agents.execution.call_validate", {"arguments": {}})

        hp = self._ok("agents.collaboration.handoff_pack", {"from_agent": "planner", "to_agent": "coder", "goal": "ship", "completed_steps": ["spec"]})
        self.assertEqual(hp["summary_lines"], 2)
        self._neg("agents.collaboration.handoff_pack", {"from_agent": "", "to_agent": "b", "goal": "g", "completed_steps": []})

        sd = self._ok("agents.observability.state_diff", {"before_state": {"a": 1, "b": 2}, "after_state": {"b": 3, "c": 4}})
        self.assertEqual(sd["added"], ["c"])
        self._neg("agents.observability.state_diff", {"before_state": "bad"})

        cp = self._ok("agents.reasoning.critique_parse", {"review_text": "[BLOCKER] Missing test\n[WARN] Rename var"})
        self.assertFalse(cp["gate_passed"])
        self._neg("agents.reasoning.critique_parse", {"review_text": ""})

        gd = self._ok("agents.planning.gap_detect", {"required_capabilities": ["ast", "sat"], "available_capabilities": ["ast"]})
        self.assertEqual(gd["missing_capabilities"], ["sat"])
        self._neg("agents.planning.gap_detect", {"required_capabilities": [], "available_capabilities": []})

        mwa = self._ok("automation.schedule.maintenance_window_allow", {"timestamp_iso": "2026-01-05T03:00:00Z", "allowed_weekdays": [0, 6], "start_hour_utc": 2, "end_hour_utc": 5})
        self.assertTrue(mwa["allowed"])
        self._neg("automation.schedule.maintenance_window_allow", {"timestamp_iso": "   ", "allowed_weekdays": [], "start_hour_utc": 2, "end_hour_utc": 5})

        dlr = self._ok("automation.webhook.dead_letter_replay_batch", {"records": [{"delivery_id": "d1", "http_status": 503, "attempts": 2}, {"delivery_id": "d2", "http_status": 400, "attempts": 1}]})
        self.assertEqual(dlr["replay_ids"], ["d1"])
        self.assertEqual(dlr["terminal_ids"], ["d2"])
        self._neg("automation.webhook.dead_letter_replay_batch", {"records": []})

        ic = self._ok("automation.reliability.idempotency_check", {"events": [{"idempotency_key": "k1"}, {"idempotency_key": "k2"}], "already_processed": ["k1"]})
        self.assertEqual(ic["accepted_keys"], ["k2"])
        self._neg("automation.reliability.idempotency_check", {"events": []})

        bp = self._ok("automation.retry.backoff_plan", {"attempts": 3, "base_seconds": 1.0})
        self.assertEqual(bp["delays_seconds"], [1.0, 2.0, 4.0])
        self._neg("automation.retry.backoff_plan", {"attempts": 0, "base_seconds": 1.0})

        dlq = self._ok("automation.queue.dlq_triage", {"failures": [{"id": "1", "error": "429 timeout"}, {"id": "2", "error": "400 validation"}]})
        self.assertEqual(dlq["retryable_ids"], ["1"])
        self._neg("automation.queue.dlq_triage", {"failures": []})

        cs = self._ok("automation.batch.chunk_split", {"items": [1, 2, 3, 4, 5], "batch_size": 2})
        self.assertEqual(cs["batch_count"], 3)
        self._neg("automation.batch.chunk_split", {"items": [1], "batch_size": 0})

        esc = self._ok("automation.trigger.event_schema_required_check", {"event_payload": {"repo": {"name": "omni"}}, "required_paths": ["repo.name", "actor.id"]})
        self.assertFalse(esc["valid"])
        self.assertEqual(esc["missing_paths"], ["actor.id"])
        self._neg("automation.trigger.event_schema_required_check", {"event_payload": {}, "required_paths": []})

        fsm = self._ok("automation.workflow.fsm_validate", {"initial_state": "init", "terminal_states": ["done"], "transitions": {"init": {"go": "done"}}, "event_sequence": ["go"]})
        self.assertTrue(fsm["reached_terminal"])
        self._neg("automation.workflow.fsm_validate", {"initial_state": "", "terminal_states": [], "transitions": {}, "event_sequence": []})

        tb = self._ok("automation.throttle.token_bucket", {"capacity": 2, "refill_per_sec": 1, "timestamps_sec": [0.0, 0.1, 0.2]})
        self.assertEqual(tb["throttled_count"], 1)
        self._neg("automation.throttle.token_bucket", {"capacity": 0, "refill_per_sec": 1, "timestamps_sec": [0.0]})

        ef = self._ok("automation.routing.event_filter", {"event": {"kind": "push"}, "routes": [{"target": "ci", "match": {"kind": "push"}}]})
        self.assertEqual(ef["matched_targets"], ["ci"])
        self._neg("automation.routing.event_filter", {"event": {}, "routes": []})

    def test_research_and_gaming_ext2(self) -> None:
        jvp = self._ok("research.citation.journal_volume_page_parse", {"citation_ref": "Journal of Systems 14(2): 105-128"})
        self.assertEqual(jvp["volume"], "14")
        self.assertEqual(jvp["page_count"], 24)
        self._neg("research.citation.journal_volume_page_parse", {"citation_ref": "invalid ref"})

        ids = self._ok("research.citation.id_extract", {"text": "See 10.1000/xyz123 and arXiv:2501.12345 and PMID:1234567"})
        self.assertEqual(ids["arxiv_ids"], ["2501.12345"])
        self._neg("research.citation.id_extract", {"text": ""})

        co = self._ok("research.evidence.claim_overlap", {"claim_a": "Drug X improves sleep duration", "claim_b": "Drug X does not improve sleep duration"})
        self.assertTrue(co["polarity_conflict"])
        self._neg("research.evidence.claim_overlap", {"claim_a": "a", "claim_b": "b"})

        pr = self._ok("research.review.prisma_count", {"identified": 100, "duplicates_removed": 20, "title_abstract_excluded": 50, "fulltext_excluded": 20, "included": 10})
        self.assertTrue(pr["balanced"])
        self._neg("research.review.prisma_count", {"identified": 0, "duplicates_removed": 0, "fulltext_excluded": 0, "included": 0})

        ck = self._ok("research.stats.cohens_kappa", {"rater_a": ["y", "y", "n", "n"], "rater_b": ["y", "y", "n", "n"]})
        self.assertEqual(ck["kappa"], 1.0)
        self._neg("research.stats.cohens_kappa", {"rater_a": ["y"], "rater_b": ["y", "n"]})

        lb = self._ok("research.learning.leitner_box_advance", {"current_box": 1, "outcomes": [True, True, False, True]})
        self.assertEqual(lb["final_box"], 2)
        self._neg("research.learning.leitner_box_advance", {"current_box": 9, "outcomes": [True]})

        bl = self._ok("research.education.bloom_classify", {"objective_text": "Design and build a modular API"})
        self.assertEqual(bl["cognitive_level"], "create")
        self._neg("research.education.bloom_classify", {"objective_text": "x"})

        bf = self._ok("research.stats.bonferroni_adjust", {"p_values": [0.005, 0.04, 0.5]})
        self.assertTrue(bf["holm_rejected"][0])
        self._neg("research.stats.bonferroni_adjust", {"p_values": []})

        sx = self._ok("research.review.synthesis_matrix", {"papers": [{"id": "p1", "method": "GNN", "year": 2024}, {"id": "p2", "method": "GNN", "year": 2025}]})
        self.assertEqual(sx["year_span"], [2024, 2025])
        self._neg("research.review.synthesis_matrix", {"papers": []})

        ccg = self._ok("research.knowledge.concept_cooccurrence_graph", {"text": "RAG improves LLM retrieval. RAG and LLM work together.", "concepts": ["RAG", "LLM", "Agents"]})
        self.assertGreaterEqual(len(ccg["edges"]), 1)
        self._neg("research.knowledge.concept_cooccurrence_graph", {"text": "hi", "concepts": ["A"]})

        fp = self._ok("gaming.perf.frametime_percentiles", {"frametimes_ms": [8.0, 8.2, 8.1, 16.0, 20.0]})
        self.assertGreater(fp["avg_fps"], 50.0)
        self._neg("gaming.perf.frametime_percentiles", {"frametimes_ms": [8.0]})

        br = self._ok("gaming.hardware.bottleneck_ratio", {"cpu_ms": 6.0, "gpu_ms": 14.0, "target_fps": 60})
        self.assertEqual(br["bound_by"], "gpu_bound")
        self._neg("gaming.hardware.bottleneck_ratio", {"cpu_ms": 0, "gpu_ms": 10})

        vb = self._ok("gaming.gpu.vram_budget", {"width": 1920, "height": 1080, "texture_pool_mb": 1500, "vram_gb": 6})
        self.assertTrue(vb["fits_comfortably"])
        self._neg("gaming.gpu.vram_budget", {"width": 100, "height": 100, "texture_pool_mb": 0, "vram_gb": 1})

        hn = self._ok("gaming.display.hdr_nits_pq_eotf_nits", {"pq_signal": 0.7518})
        self.assertAlmostEqual(hn["luminance_nits"], 1000.0, delta=25.0)
        self._neg("gaming.display.hdr_nits_pq_eotf_nits", {"pq_signal": 1.5})

        fv = self._ok("gaming.display.fov_convert", {"fov_degrees": 90, "aspect_width": 16, "aspect_height": 9, "direction": "h_to_v"})
        self.assertAlmostEqual(fv["vertical_fov_deg"], 58.716, places=2)
        self._neg("gaming.display.fov_convert", {"fov_degrees": 90, "aspect_width": 16, "aspect_height": 9, "direction": "bad"})

        qos = self._ok("gaming.network.qos_score", {"rtts_ms": [20.0, 22.0, 21.0], "packets_sent": 3})
        self.assertEqual(qos["grade"], "A")
        self._neg("gaming.network.qos_score", {"rtts_ms": [10.0, 20.0], "packets_sent": 1})

        sh = self._ok("gaming.saves.snapshot_hash", {"slots": {"slot1": "hero_lv5"}})
        self.assertEqual(sh["slot_count"], 1)
        self._neg("gaming.saves.snapshot_hash", {"slots": {}})

        dz = self._ok("gaming.input.deadzone_curve", {"x": 0.05, "y": 0.05, "inner_deadzone": 0.15})
        self.assertEqual(dz["magnitude"], 0.0)
        self._neg("gaming.input.deadzone_curve", {"x": 2.0, "y": 0.0})

        vrr = self._ok("gaming.display.vrr_window", {"fps_samples": [50, 60, 120, 160], "vrr_min_hz": 48, "vrr_max_hz": 144})
        self.assertEqual(vrr["in_vrr_pct"], 75.0)
        self._neg("gaming.display.vrr_window", {"fps_samples": [60], "vrr_min_hz": 144, "vrr_max_hz": 48})

        ss = self._ok("gaming.perf.shader_spike", {"frametimes_ms": [8.0, 8.1, 45.0, 8.0, 8.2]})
        self.assertEqual(ss["hitch_count"], 1)
        self._neg("gaming.perf.shader_spike", {"frametimes_ms": [8.0]})

    def test_multimedia_comm_design_computer_ext2(self) -> None:
        wav1 = self.root / "tone.wav"
        wav2 = self.root / "faded.wav"
        wav3 = self.root / "resampled.wav"
        _write_test_wav(wav1, 8000, 440.0, 0.25)

        fft = self._ok("multimedia.audio.fft_spectrum", {"wav_path": str(wav1)})
        self.assertGreater(fft["spectral_centroid_hz"], 200.0)
        self._neg("multimedia.audio.fft_spectrum", {})

        fe = self._ok("multimedia.audio.fade_envelope", {"input_wav": str(wav1), "output_wav": str(wav2), "fade_in_ms": 20, "fade_out_ms": 20})
        self.assertTrue(wav2.exists())
        self.assertGreater(fe["frames_processed"], 1000)
        self._neg("multimedia.audio.fade_envelope", {"input_wav": "", "output_wav": "x.wav", "fade_in_ms": 1, "fade_out_ms": 1})

        cd = self._ok("multimedia.audio.clipping_detect", {"wav_path": str(wav1)})
        self.assertTrue(cd["clean"])
        self._neg("multimedia.audio.clipping_detect", {"wav_path": ""})

        rs = self._ok("multimedia.audio.resample_scipy", {"input_wav": str(wav1), "output_wav": str(wav3), "target_sample_rate": 16000})
        self.assertGreater(rs["output_frames"], 3500)
        self._neg("multimedia.audio.resample_scipy", {"input_wav": str(wav1), "output_wav": str(wav3), "target_sample_rate": 100})

        srt = "1\n00:00:01,000 --> 00:00:03,000\nHello world\n"
        st = self._ok("multimedia.subtitles.srt_timeshift", {"srt_text": srt, "offset_ms": 500})
        self.assertIn("00:00:01,500", st["shifted_srt"])
        self._neg("multimedia.subtitles.srt_timeshift", {"srt_text": "no timestamps", "offset_ms": 100})

        cl = self._ok("multimedia.subtitles.cps_reading_lint", {"srt_text": srt})
        self.assertTrue(cl["compliant"])
        self._neg("multimedia.subtitles.cps_reading_lint", {"srt_text": "bad"})

        # Design images + charts + fonts
        chart_p = self.root / "chart.png"
        cr = self._ok("design.charts.matplotlib_render", {"output_path": str(chart_p), "title": "Depts", "labels": ["A", "B"], "values": [10, 20]})
        self.assertTrue(chart_p.exists())
        self.assertEqual(cr["point_count"], 2)
        self._neg("design.charts.matplotlib_render", {"output_path": str(chart_p), "title": "X", "labels": ["A"], "values": [1, 2]})

        card_p = self.root / "card.png"
        scard = self._ok("design.assets.social_card_png", {"output_path": str(card_p), "title": "Omni", "subtitle": "Verified ecosystem", "metrics": [{"value": "437", "label": "Tools"}]})
        self.assertEqual(scard["width"], 1200)
        self._neg("design.assets.social_card_png", {"output_path": "", "title": "A", "subtitle": "B"})

        wm_p = self.root / "wm.png"
        self._ok("multimedia.image.watermark_stamp", {"input_path": str(card_p), "output_path": str(wm_p), "label": "Apache-2.0"})
        sheet_p = self.root / "sheet.png"
        csheet = self._ok("multimedia.image.contact_sheet", {"image_paths": [str(card_p), str(wm_p)], "output_path": str(sheet_p)})
        self.assertEqual(csheet["tile_count"], 2)
        dh = self._ok("multimedia.image.dhash_compare", {"image_a": str(card_p), "image_b": str(card_p)})
        self.assertEqual(dh["hamming_distance"], 0)
        self._neg("multimedia.image.dhash_compare", {"image_a": "", "image_b": ""})
        self._neg("multimedia.image.contact_sheet", {"image_paths": [], "output_path": str(sheet_p)})
        self._neg("multimedia.image.watermark_stamp", {"input_path": "", "output_path": str(wm_p), "label": "x"})

        gop = self._ok("multimedia.video.gop_keyframe_plan", {"fps": 30, "segment_seconds": 2, "video_bitrate_kbps": 4000})
        self.assertEqual(gop["keyint_frames"], 60)
        self._neg("multimedia.video.gop_keyframe_plan", {"fps": 0, "segment_seconds": 2, "video_bitrate_kbps": 1000})

        # Communication
        apca = self._ok("communication.a11y.apca_contrast", {"text_hex": "#111111", "bg_hex": "#FFFFFF"})
        self.assertTrue(apca["body_text_ok"])
        self._neg("communication.a11y.apca_contrast", {"text_hex": "#111", "bg_hex": "#FFFFFF"})
        fol = self._ok("communication.a11y.focus_order_lint", {"html": "<button tabindex='2'>Bad</button>"})
        self.assertFalse(fol["accessible"])
        self._neg("communication.a11y.focus_order_lint", {"html": ""})
        bidi = self._ok("communication.i18n.bidi_isolation_check", {"text": "Hello \u202eWorld"})
        self.assertFalse(bidi["balanced"])
        self._neg("communication.i18n.bidi_isolation_check", {"text": ""})
        vtt = self._ok("communication.captions.vtt_timing_lint", {"vtt_text": "WEBVTT\n\n00:00:01.000 --> 00:00:02.000\nHi\n"})
        self.assertTrue(vtt["valid"])
        self._neg("communication.captions.vtt_timing_lint", {"vtt_text": "bad"})
        tone = self._ok("communication.writing.tone_politeness_score", {"text": "Please review this carefully."})
        self.assertEqual(tone["tone_label"], "courteous")
        self._neg("communication.writing.tone_politeness_score", {"text": ""})
        inc = self._ok("communication.writing.inclusive_terms_lint", {"text": "Check the whitelist first."})
        self.assertFalse(inc["clean"])
        self._neg("communication.writing.inclusive_terms_lint", {"text": ""})
        kt = self._ok("communication.text.key_takeaway_rank", {"text": "Agents discover verified tools. Workflows execute steps cleanly.", "max_sentences": 1})
        self.assertEqual(len(kt["top_sentences"]), 1)
        self._neg("communication.text.key_takeaway_rank", {"text": "hi"})
        ac = self._ok("communication.text.acronym_expand_check", {"text": "We use RBAC and Abstract Syntax Tree (AST)."})
        self.assertIn("RBAC", ac["undefined_acronyms"])
        self._neg("communication.text.acronym_expand_check", {"text": ""})
        th = self._ok("communication.a11y.table_headers_audit", {"html": "<table><caption>Data</caption><tr><th scope='col'>Name</th></tr></table>"})
        self.assertTrue(th["compliant"])
        self._neg("communication.a11y.table_headers_audit", {"html": "x"})
        gl = self._ok("communication.translation.glossary_enforce", {"source_text": "Install OmniCLI v1", "translated_text": "Instalar OmniCLI v1", "protected_terms": ["OmniCLI"]})
        self.assertTrue(gl["passed"])
        self._neg("communication.translation.glossary_enforce", {"source_text": "", "translated_text": "x", "protected_terms": []})

        # Remaining design tools (including TTF font inspect staged in workspace under strict path confinement)
        sys_font = next((p for p in ["C:/Windows/Fonts/arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"] if Path(p).exists()), None)
        if sys_font:
            # Outside workspace root must be denied by ToolRuntime path confinement
            self._neg("design.typography.font_metrics_inspect", {"font_path": sys_font})
            staged_font = self.root / Path(sys_font).name
            shutil.copy2(sys_font, staged_font)
            fm = self._ok("design.typography.font_metrics_inspect", {"font_path": str(staged_font)})
            self.assertGreater(fm["glyph_count"], 100)
        self._neg("design.typography.font_metrics_inspect", {"font_path": ""})
        cvd = self._ok("design.a11y.cvd_contrast_audit", {"fg_hex": "#111111", "bg_hex": "#FBFBFA"})
        self.assertTrue(cvd["cvd_safe_aa"])
        self._neg("design.a11y.cvd_contrast_audit", {"fg_hex": "bad", "bg_hex": "#FFFFFF"})
        ar = self._ok("design.layout.aspect_ratio_snap", {"width": 1200, "aspect_ratio": "16:9"})
        self.assertEqual(ar["snapped_height"], 672)
        self._neg("design.layout.aspect_ratio_snap", {"width": 1200, "aspect_ratio": "99:1"})
        sp = self._ok("design.tokens.spacing_scale_audit", {"spacing_values_px": [4, 8, 12, 16]})
        self.assertTrue(sp["compliant"])
        self._neg("design.tokens.spacing_scale_audit", {"spacing_values_px": []})
        svgv = self._ok("design.vector.svg_viewbox_normalize", {"svg_text": "<svg viewBox='0 0 100 50'><rect width='10' height='10'/></svg>"})
        self.assertEqual(svgv["aspect_ratio"], 2.0)
        self._neg("design.vector.svg_viewbox_normalize", {"svg_text": "bad"})
        vrd = self._ok("design.image.visual_regression_diff", {"baseline_path": str(card_p), "candidate_path": str(card_p)})
        self.assertTrue(vrd["identical"])
        self._neg("design.image.visual_regression_diff", {"baseline_path": "", "candidate_path": ""})
        el = self._ok("design.components.elevation_tokens", {"levels": 3})
        self.assertEqual(len(el["tokens"]), 3)
        self._neg("design.components.elevation_tokens", {"levels": 0})

        # Computer ext2
        dup_dir = self.root / "dup_scan"
        dup_dir.mkdir(exist_ok=True)
        (dup_dir / "a.txt").write_text("identical bytes", encoding="utf-8")
        (dup_dir / "b.txt").write_text("identical bytes", encoding="utf-8")
        fd = self._ok("computer.files.find_duplicate_hashes", {"root_path": str(dup_dir)})
        self.assertEqual(len(fd["duplicate_groups"]), 1)
        self._neg("computer.files.find_duplicate_hashes", {"root_path": str(self.root / "no_dir")})

        inv = self._ok("computer.pkg.python_inventory", {"check_packages": ["pydantic", "PyYAML"]})
        self.assertEqual(inv["missing"], [])
        self._neg("computer.pkg.python_inventory", {"check_packages": "bad"})

        sls = self._ok("computer.env.secret_leak_scan", {"env_map": {"OPENAI_API_KEY": "secret", "LOG_LEVEL": "INFO"}})
        self.assertEqual(sls["flagged_keys"], ["OPENAI_API_KEY"])
        self._neg("computer.env.secret_leak_scan", {"env_map": "bad"})

        # Network egress gated by default -> denied without network policy, succeeds with explicit allow_network
        self._neg("computer.net.tcp_port_probe", {"host": "127.0.0.1", "port": 59999, "timeout_seconds": 0.1})
        net_policy = PermissionPolicy(
            granted_permissions={"none", "filesystem:read", "network:outbound", "system:inspect"},
            allowed_roots=[self.root],
            allow_network=True,
        )
        tpp_res = self.client.run(
            "computer.net.tcp_port_probe",
            {"host": "127.0.0.1", "port": 59999, "timeout_seconds": 0.1},
            policy_override=net_policy,
        )
        self.assertEqual(tpp_res.status, "success")
        self.assertIn("reachable", tpp_res.output)
        self._neg("computer.net.tcp_port_probe", {"host": "127.0.0.1", "port": 99999})

        dns_res = self.client.run("computer.net.dns_resolve_check", {"hostname": "localhost"}, policy_override=net_policy)
        self.assertEqual(dns_res.status, "success")
        self.assertGreaterEqual(len(dns_res.output["addresses"]), 1)
        self._neg("computer.net.dns_resolve_check", {"hostname": ""})

        tbp = self._ok("computer.disk.temp_bloat_preview", {"root_path": str(dup_dir)})
        self.assertEqual(tbp["reclaimable_bytes"], 0)
        self._neg("computer.disk.temp_bloat_preview", {"root_path": ""})

        rts = self._ok("computer.process.runtime_snapshot", {})
        self.assertGreater(rts["pid"], 0)
        self._neg("computer.process.runtime_snapshot", {"unexpected_param": 1})

        eh = self._ok("computer.fs.extension_histogram", {"root_path": str(dup_dir)})
        self.assertEqual(eh["total_files"], 2)
        self._neg("computer.fs.extension_histogram", {"root_path": ""})

        loc = self._ok("computer.sys.locale_encoding_check", {})
        self.assertIn("fs_encoding", loc)
        lte = self._ok("computer.diagnostics.log_tail_errors", {"log_text": "INFO boot\nERROR db timeout\nWARN slow"})
        self.assertEqual(lte["error_count"], 1)
        self._neg("computer.diagnostics.log_tail_errors", {"log_text": ""})

    def test_batch_phase3_12_departments(self) -> None:
        # Software
        cg = self._ok("software.code.python_call_graph", {"source": "def a(): return b()\ndef b(): return 1"})
        self.assertEqual(cg["edges"]["a"], ["b"])
        self._neg("software.code.python_call_graph", {"source": ""})
        sk = self._ok("software.code.python_security_sinks", {"source": "eval('1+1')"})
        self.assertFalse(sk["clean"])
        self._neg("software.code.python_security_sinks", {"source": ""})
        gi = self._ok("software.repo.gitignore_coverage_audit", {"gitignore_text": "__pycache__/\n.env\n*.db\n"})
        self.assertGreater(gi["hygiene_score_pct"], 20.0)
        self._neg("software.repo.gitignore_coverage_audit", {"gitignore_text": ""})
        jx = self._ok("software.test.junit_xml_parse", {"xml_text": "<testsuite><testcase name='t1'/><testcase name='t2'><failure/></testcase></testsuite>"})
        self.assertEqual(jx["failures"], 1)
        self._neg("software.test.junit_xml_parse", {"xml_text": "<testsuite/>"})
        ec = self._ok("software.code.env_contract_diff", {"source": "k = os.getenv(\"APP_PORT\")", "env_example_text": "APP_PORT=8080\nOLD_VAR=1"})
        self.assertEqual(ec["unused_in_code"], ["OLD_VAR"])
        self._neg("software.code.env_contract_diff", {"source": "", "env_example_text": ""})

        # AI/ML
        pm = self._ok("ai_ml.model.pytorch_param_counter", {"layer_dims": [4, 8, 2]})
        self.assertEqual(pm["total_params"], (4 * 8 + 8) + (8 * 2 + 2))
        self._neg("ai_ml.model.pytorch_param_counter", {"layer_dims": [4]})
        pr = self._ok("ai_ml.eval.f1_pr_auc_curve", {"y_true": [1, 0, 1, 0], "y_prob": [0.9, 0.2, 0.8, 0.1]})
        self.assertEqual(pr["best_f1"], 1.0)
        self._neg("ai_ml.eval.f1_pr_auc_curve", {"y_true": [0, 0], "y_prob": [0.1, 0.2]})
        jl = self._ok("ai_ml.data.jsonl_chat_validate", {"jsonl_text": '{"messages":[{"role":"user","content":"hi"},{"role":"assistant","content":"hello"}]}'})
        self.assertTrue(jl["all_valid"])
        self._neg("ai_ml.data.jsonl_chat_validate", {"jsonl_text": ""})
        sp = self._ok("ai_ml.inference.speculative_speedup", {"alpha_accept": 0.8, "gamma_draft_tokens": 4, "draft_to_target_cost": 0.05})
        self.assertGreater(sp["estimated_speedup"], 2.0)
        self._neg("ai_ml.inference.speculative_speedup", {"alpha_accept": 0.8, "gamma_draft_tokens": 0, "draft_to_target_cost": 0.1})
        sv = self._ok("ai_ml.research.seed_variance_summary", {"seed_scores": [0.80, 0.82, 0.81]})
        self.assertAlmostEqual(sv["mean"], 0.81, places=3)
        self._neg("ai_ml.research.seed_variance_summary", {"seed_scores": [0.8]})

        # Game dev
        qs = self._ok("game.math.quaternion_slerp", {"q1": [0, 0, 0, 1], "q2": [0, 0, 1, 0], "t": 0.5})
        self.assertAlmostEqual(qs["norm"], 1.0, places=3)
        self._neg("game.math.quaternion_slerp", {"q1": [0, 0, 0, 0], "q2": [0, 0, 0, 1], "t": 0.5})
        lod = self._ok("game.assets.lod_triangle_budget", {"base_triangles": 1000, "levels": 3})
        self.assertEqual(lod["lods"][1]["target_triangles"], 500)
        self._neg("game.assets.lod_triangle_budget", {"base_triangles": 10, "levels": 3})
        pd = self._ok("game.world.poisson_disc_sample", {"width": 50, "height": 50, "min_radius": 8, "seed": 1})
        self.assertGreaterEqual(pd["min_observed_distance"], 8.0)
        self._neg("game.world.poisson_disc_sample", {"width": 1, "height": 1, "min_radius": 1})
        dm = self._ok("game.gameplay.damage_mitigation_calc", {"raw_damage": 100, "armor": 100, "max_hp": 1000})
        self.assertEqual(dm["hp_damage"], 50.0)
        self._neg("game.gameplay.damage_mitigation_calc", {"raw_damage": -1, "armor": 0, "max_hp": 100})
        rp = self._ok("game.roblox.remote_payload_validate", {"sample_payload": {"hp": 100}, "events_per_sec": 5, "player_count": 10})
        self.assertTrue(rp["within_50kbps_budget"])
        self._neg("game.roblox.remote_payload_validate", {"sample_payload": {}, "events_per_sec": 1, "player_count": 0})

        # Web dev
        cc = self._ok("web.frontend.css_contrast_token_audit", {"css_text": ":root { --fg: #111111; --bg: #FFFFFF; }", "pairs": [["--fg", "--bg"]]})
        self.assertTrue(cc["all_aa_pass"])
        self._neg("web.frontend.css_contrast_token_audit", {"css_text": ":root {}", "pairs": [["--a", "--b"]]})
        ob = self._ok("web.backend.openapi_breaking_diff", {"old_spec": {"paths": {"/a": {"get": {}}, "/b": {"get": {}}}}, "new_spec": {"paths": {"/a": {"get": {}}}}})
        self.assertFalse(ob["backward_compatible"])
        self._neg("web.backend.openapi_breaking_diff", {"old_spec": "bad"})
        cp = self._ok("web.security.cors_preflight_eval", {"request_origin": "https://a.com", "request_method": "GET", "allowed_origins": ["*"], "allowed_methods": ["GET"], "allow_credentials": True})
        self.assertTrue(cp["spec_violation"])
        self._neg("web.security.cors_preflight_eval", {"request_origin": "", "request_method": "GET", "allowed_origins": [], "allowed_methods": []})
        ab = self._ok("web.perf.asset_bundle_budget", {"assets": [{"name": "app.js", "kb": 120}], "max_total_kb": 150})
        self.assertTrue(ab["within_budget"])
        self._neg("web.perf.asset_bundle_budget", {"assets": [], "max_total_kb": 100})
        hl = self._ok("web.seo.hreflang_matrix_audit", {"page_clusters": {"https://e.com/en": {"en": "https://e.com/en", "x-default": "https://e.com/en"}}})
        self.assertTrue(hl["valid"])
        self._neg("web.seo.hreflang_matrix_audit", {"page_clusters": "bad"})
        pc = self._ok("web.api.pagination_cursor_codec", {"action": "encode", "secret": "my_secret", "payload": "id=42"})
        pc_dec = self._ok("web.api.pagination_cursor_codec", {"action": "decode", "secret": "my_secret", "cursor": pc["cursor"]})
        self.assertEqual(pc_dec["payload"], "id=42")
        self._neg("web.api.pagination_cursor_codec", {"action": "encode", "secret": "x"})

        # Productivity
        ag = self._ok("productivity.meetings.agenda_timebox", {"total_minutes": 30, "topics": [{"title": "Sync", "weight": 1}, {"title": "Demo", "weight": 2}]})
        self.assertEqual(ag["allocated_minutes"], 30)
        self._neg("productivity.meetings.agenda_timebox", {"total_minutes": 2, "topics": []})
        da = self._ok("productivity.finance.debt_avalanche_plan", {"debts": [{"name": "A", "balance": 1000, "apr_pct": 24, "min_payment": 50}, {"name": "B", "balance": 800, "apr_pct": 6, "min_payment": 50}], "monthly_budget": 300})
        self.assertGreaterEqual(da["interest_saved"], 0.0)
        self._neg("productivity.finance.debt_avalanche_plan", {"debts": [{"name": "A", "balance": 100, "apr_pct": 5, "min_payment": 50}], "monthly_budget": 10})
        rt = self._ok("productivity.writing.reading_time_stats", {"text": "One two three.\n\nFour five."})
        self.assertEqual(rt["paragraph_count"], 2)
        self._neg("productivity.writing.reading_time_stats", {"text": ""})
        ei = self._ok("productivity.tasks.eisenhower_prioritize", {"tasks": [{"title": "Fix bug", "urgent": True, "important": True}]})
        self.assertEqual(ei["do_first"], ["Fix bug"])
        self._neg("productivity.tasks.eisenhower_prioritize", {"tasks": []})
        wl = self._ok("productivity.notes.wikilink_graph_audit", {"notes": {"Home": "See [[Missing]]"}})
        self.assertEqual(len(wl["broken_links"]), 1)
        self._neg("productivity.notes.wikilink_graph_audit", {"notes": {}})
        eb = self._ok("productivity.health.ergonomic_break_plan", {"session_minutes": 60})
        self.assertEqual(eb["eye_breaks"], [20, 40, 60])
        self._neg("productivity.health.ergonomic_break_plan", {"session_minutes": 5})

        # Data science
        ks = self._ok("data_science.stats.ks_two_sample", {"baseline": [1, 2, 3, 2, 1], "current": [10, 11, 12, 11, 10]})
        self.assertTrue(ks["drift_detected"])
        self._neg("data_science.stats.ks_two_sample", {"baseline": [1], "current": [2]})
        pca = self._ok("data_science.ml.pca_variance_ratio", {"matrix": [[1, 2], [2, 4], [3, 6], [4, 8]]})
        self.assertGreater(pca["explained_variance_ratio"][0], 0.99)
        self._neg("data_science.ml.pca_variance_ratio", {"matrix": [[1]]})
        sdr = self._ok("data_science.quality.schema_drift_detect", {"baseline_rows": [{"a": 1, "b": 2}], "new_rows": [{"a": 1, "c": 3}]})
        self.assertTrue(sdr["drift_detected"])
        self._neg("data_science.quality.schema_drift_detect", {"baseline_rows": [], "new_rows": []})
        es = self._ok("data_science.timeseries.exponential_smoothing", {"series": [10, 12, 14, 16], "alpha": 0.5})
        self.assertGreater(es["next_forecast"], 12.0)
        self._neg("data_science.timeseries.exponential_smoothing", {"series": [1], "alpha": 0.5})
        cm = self._ok("data_science.eval.confusion_matrix_stats", {"y_true": ["a", "b", "a"], "y_pred": ["a", "b", "b"]})
        self.assertGreater(cm["accuracy"], 0.6)
        self._neg("data_science.eval.confusion_matrix_stats", {"y_true": ["a"], "y_pred": ["a", "b"]})

        # Cybersecurity
        sh = self._ok("cybersecurity.headers.security_headers_audit", {"headers": {"Strict-Transport-Security": "max-age=31536000"}})
        self.assertEqual(sh["score_pct"], 20.0)
        self._neg("cybersecurity.headers.security_headers_audit", {"headers": "bad"})
        lh = self._ok("cybersecurity.supplychain.lockfile_hash_audit", {"requirements_text": "pkg==1.0 --hash=sha256:abc"})
        self.assertTrue(lh["hash_pinned_all"])
        self._neg("cybersecurity.supplychain.lockfile_hash_audit", {"requirements_text": ""})
        cp_tls = self._ok("cybersecurity.tls.cipher_policy_audit", {"protocols": ["TLSv1.0", "TLSv1.3"], "ciphers": ["TLS_AES_256_GCM_SHA384"]})
        self.assertFalse(cp_tls["compliant"])
        self._neg("cybersecurity.tls.cipher_policy_audit", {"protocols": "bad", "ciphers": []})

        prev = "0" * 64
        body = {"tool_id": "test", "ok": True, "prev_hash": prev}
        canon = json.dumps(body, sort_keys=True, ensure_ascii=False)
        ehash = hashlib.sha256(canon.encode("utf-8")).hexdigest()
        line = json.dumps({**body, "entry_hash": ehash}, ensure_ascii=False)
        lc = self._ok("cybersecurity.audit.log_chain_verify", {"jsonl_lines": [line]})
        self.assertTrue(lc["valid"])
        self._neg("cybersecurity.audit.log_chain_verify", {"jsonl_lines": []})

        pii = self._ok("cybersecurity.privacy.pii_exposure_scan", {"text": "Contact dev@example.com"})
        self.assertFalse(pii["clean"])
        self._neg("cybersecurity.privacy.pii_exposure_scan", {"text": ""})

        # DevOps
        kq = self._ok("devops.k8s.resource_quota_fit", {"pods": [{"name": "api", "cpu_m": 500, "mem_mib": 512, "replicas": 2}], "node_cpu_millicores": 2000, "node_memory_mib": 2048})
        self.assertTrue(kq["fits_single_node"])
        self._neg("devops.k8s.resource_quota_fit", {"pods": [], "node_cpu_millicores": 1000, "node_memory_mib": 1024})
        cr = self._ok("devops.deploy.canary_rollout_steps", {"weights_pct": [10, 50, 100], "soak_minutes_per_stage": 15})
        self.assertEqual(cr["total_rollout_minutes"], 30)
        self._neg("devops.deploy.canary_rollout_steps", {"weights_pct": [50, 10], "soak_minutes_per_stage": 5})
        mt = self._ok("devops.sre.mttr_mtbf_calc", {"observation_hours": 100, "outage_durations_minutes": [30, 30]})
        self.assertEqual(mt["availability_pct"], 99.0)
        self._neg("devops.sre.mttr_mtbf_calc", {"observation_hours": 0, "outage_durations_minutes": [1]})
        df = self._ok("devops.docker.image_layer_audit", {"dockerfile_text": "FROM python:3.12-slim AS builder\nFROM python:3.12-slim\nUSER appuser"})
        self.assertTrue(df["is_multistage"] and df["sets_nonroot_user"])
        self._neg("devops.docker.image_layer_audit", {"dockerfile_text": ""})
        cs = self._ok("devops.release.changelog_semver_check", {"commits": ["feat: add discovery"]})
        self.assertEqual(cs["recommended_bump"], "minor")
        self._neg("devops.release.changelog_semver_check", {"commits": []})

        # Business
        bs = self._ok("business.finance.black_scholes_option", {"spot": 100, "strike": 100, "time_years": 1.0, "rate": 0.05, "volatility": 0.2})
        self.assertGreater(bs["call_price"], 8.0)
        self._neg("business.finance.black_scholes_option", {"spot": 0, "strike": 100, "time_years": 1, "rate": 0.05, "volatility": 0.2})
        ltv = self._ok("business.analytics.ltv_cac_payback", {"arpu_monthly": 100, "gross_margin_pct": 80, "monthly_churn_pct": 2, "cac": 800})
        self.assertEqual(ltv["ltv"], 4000.0)
        self._neg("business.analytics.ltv_cac_payback", {"arpu_monthly": 0, "gross_margin_pct": 80, "monthly_churn_pct": 2, "cac": 100})
        mc = self._ok("business.ops.monte_carlo_runway", {"starting_cash": 100000, "mean_monthly_net": 1000, "std_monthly_net": 500, "months": 6, "trials": 50})
        self.assertEqual(mc["survival_rate_pct"], 100.0)
        self._neg("business.ops.monte_carlo_runway", {"starting_cash": -10, "mean_monthly_net": 0, "std_monthly_net": 0, "months": 1})
        dcf = self._ok("business.finance.dcf_enterprise_value", {"fcfs": [100, 110], "wacc": 0.1, "terminal_growth": 0.02})
        self.assertGreater(dcf["enterprise_value"], 1000.0)
        self._neg("business.finance.dcf_enterprise_value", {"fcfs": [100], "wacc": 0.02, "terminal_growth": 0.05})
        r40 = self._ok("business.metrics.rule_of_40_score", {"revenue_growth_pct": 30, "ebitda_margin_pct": 15})
        self.assertTrue(r40["meets_benchmark"])
        self._neg("business.metrics.rule_of_40_score", {"revenue_growth_pct": "bad", "ebitda_margin_pct": 0})

        # Documents
        ph = self._ok("documents.pdf.print_html_build", {"output_path": str(self.root / "print.html"), "title": "Brief", "sections": [{"heading": "Intro", "body": "Text"}]})
        self.assertEqual(ph["section_count"], 1)
        self._neg("documents.pdf.print_html_build", {"output_path": "", "title": "T", "sections": []})

        xlsx_p = self.root / "phase3.xlsx"
        self._ok("documents.spreadsheets.xlsx_build", {"output_path": str(xlsx_p), "sheet_name": "Data", "headers": ["K", "V"], "rows": [["a", 1]]})
        xi = self._ok("documents.spreadsheets.xlsx_inspect", {"xlsx_path": str(xlsx_p)})
        self.assertEqual(xi["sheet_names"], ["Data"])
        self._neg("documents.spreadsheets.xlsx_inspect", {"xlsx_path": str(self.root / "missing.xlsx")})

        cr = self._ok("documents.markdown.cross_ref_validate", {"markdown": "# Overview\nSee [top](#overview)"})
        self.assertTrue(cr["all_valid"])
        self._neg("documents.markdown.cross_ref_validate", {"markdown": ""})

        jc = self._ok("documents.data.jsonl_to_csv_convert", {"jsonl_text": '{"a":1,"b":2}\n{"a":3,"b":4}'})
        self.assertEqual(jc["row_count"], 2)
        self._neg("documents.data.jsonl_to_csv_convert", {"jsonl_text": ""})

        f_ok = self.root / "mfile.txt"
        f_ok.write_text("ok", encoding="utf-8")
        dig = hashlib.sha256(b"ok").hexdigest()
        mv = self._ok("documents.files.checksum_manifest_verify", {"root_path": str(self.root), "manifest": {"mfile.txt": dig}})
        self.assertTrue(mv["all_ok"])
        mv_bad = self._ok("documents.files.checksum_manifest_verify", {"root_path": str(self.root), "manifest": {"no.txt": dig}})
        self.assertFalse(mv_bad["all_ok"])
        self._neg("documents.files.checksum_manifest_verify", {"root_path": str(self.root / "missing_dir"), "manifest": {"mfile.txt": dig}})

        # Mathematics
        svd = self._ok("math.linalg.svd_condition_rank", {"matrix": [[2, 0], [0, 1]]})
        self.assertEqual(svd["matrix_rank"], 2)
        self._neg("math.linalg.svd_condition_rank", {"matrix": []})
        ba = self._ok("math.stats.bayes_ab_posterior", {"a_success": 10, "a_trials": 100, "b_success": 40, "b_trials": 100})
        self.assertGreater(ba["prob_b_beats_a"], 0.99)
        self._neg("math.stats.bayes_ab_posterior", {"a_success": 200, "a_trials": 100, "b_success": 1, "b_trials": 10})
        jac = self._ok("math.calculus.jacobian_symbolic", {"expressions": ["x**2 + y", "x*y"], "variables": ["x", "y"], "point": {"x": 2, "y": 3}})
        self.assertEqual(jac["numeric_jacobian"], [[4.0, 1.0], [3.0, 2.0]])
        self._neg("math.calculus.jacobian_symbolic", {"expressions": [], "variables": [], "point": {}})
        ci = self._ok("math.geometry.circle_line_intersect", {"p1": [-5, 0], "p2": [5, 0], "center": [0, 0], "radius": 3})
        self.assertEqual(ci["intersection_count"], 2)
        self._neg("math.geometry.circle_line_intersect", {"p1": [0, 0], "p2": [0, 0], "center": [0, 0], "radius": 1})

        # Reasoning
        nm = self._ok("reasoning.game.nash_2x2_mixed", {"row_payoffs": [[1, -1], [-1, 1]], "col_payoffs": [[-1, 1], [1, -1]]})
        self.assertTrue(nm["has_interior_mixed"])
        self.assertAlmostEqual(nm["row_p"], 0.5, places=3)
        self._neg("reasoning.game.nash_2x2_mixed", {"row_payoffs": [[1]]})

        cpm = self._ok("reasoning.schedule.critical_path_cpm", {"tasks": [{"id": "A", "duration": 3}, {"id": "B", "duration": 2, "depends_on": ["A"]}, {"id": "C", "duration": 5, "depends_on": ["A"]}]})
        self.assertEqual(cpm["project_duration"], 8.0)
        self.assertEqual(cpm["critical_path"], ["A", "C"])
        self._neg("reasoning.schedule.critical_path_cpm", {"tasks": [{"id": "A", "duration": 1, "depends_on": ["missing"]}]})

        bsg = self._ok("reasoning.search.beam_search_graph", {"start": "S", "goal": "G", "edges": {"S": [{"to": "A", "cost": 2}], "A": [{"to": "G", "cost": 3}]}, "heuristics": {"S": 4, "A": 2, "G": 0}, "beam_width": 2})
        self.assertEqual(bsg["path"], ["S", "A", "G"])
        self._neg("reasoning.search.beam_search_graph", {"start": "", "goal": "G", "edges": {}, "heuristics": {}, "beam_width": 1})

        ttv = self._ok("reasoning.logic.truth_table_verify", {"variables": ["A"], "formula": "A | ~A"})
        self.assertEqual(ttv["classification"], "tautology")
        self._neg("reasoning.logic.truth_table_verify", {"variables": [], "formula": "A"})

    def test_437_verified_milestone(self) -> None:
        rep = verify_registry(self.client.registry)
        self.assertEqual(rep["integrity_failed"], 0)
        self.assertGreaterEqual(rep["verified_countable"], 439)

    def test_end_to_end_showcase_pipeline(self) -> None:
        from examples.create_release_showcase import build_release_showcase

        out_dir = self.root / "showcase_out"
        dossier = build_release_showcase(workspace_root=self.root, output_dir=out_dir)
        self.assertTrue((out_dir / "index.html").exists())
        self.assertTrue((out_dir / "OMNICAPABILITY_TELEMETRY.xlsx").exists())
        self.assertTrue((out_dir / "OMNICAPABILITY_EXECUTIVE_DECK.pptx").exists())
        self.assertTrue((out_dir / "charts" / "department_distribution.png").exists())
        self.assertTrue((out_dir / "assets" / "omnicapability_hero_card.png").exists())
        self.assertTrue(dossier["orchestration_proof"]["audit_chain_valid"])
        self.assertTrue(dossier["orchestration_proof"]["mcp_tool_call_ok"])
        self.assertTrue(dossier["orchestration_proof"]["cvd_safe_aa"])
