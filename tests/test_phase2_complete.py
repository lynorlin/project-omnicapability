"""Phase 2C tests: planner, scheduler, coordinator, dense vectors, subprocess mode, and 54 new tools."""

from __future__ import annotations

import math
import tempfile
import unittest
from pathlib import Path

from core.orchestration.coordinator import ReviewCoordinator
from core.planning.planner import TaskPlanner
from core.scheduling.scheduler import ExecutionScheduler
from core.schema import ToolSpec
from core.verification.verifier import verify_registry
from sdk.client import OmniClient


class TestPhase2Complete(unittest.TestCase):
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

    def test_planner_scheduler_coordinator_vectors_subprocess(self) -> None:
        # Subprocess force mode
        res = self.client.run(
            "computer.system.checksum_fnv1a_adler",
            {"payload": "omni"},
            force_subprocess=True,
        )
        self.assertEqual(res.status, "success")

        # Dense vectors
        scores = self.client.vectors.query_scores("networkx pagerank graph centrality")
        self.assertIn("reasoning.graph.networkx_pagerank", scores)
        self.assertGreater(scores["reasoning.graph.networkx_pagerank"], 0.2)

        # TaskPlanner
        planner = TaskPlanner(self.client.discovery)
        wf = planner.build_workflow_plan("plan_1", "extract python ast symbols and then check wcag contrast")
        self.assertEqual(len(wf.steps), 2)

        # ExecutionScheduler
        sched = ExecutionScheduler(self.client.runtime)
        sched.enqueue("j_low", "business.finance.cagr_calculate", {"start_value": 100, "end_value": 200, "years": 1}, priority=1)
        sched.enqueue("j_hi", "design.color.wcag_contrast", {"foreground": "#000000", "background": "#FFFFFF"}, priority=10)
        outcomes = sched.drain()
        self.assertEqual([o["job_id"] for o in outcomes], ["j_hi", "j_low"])
        self.assertTrue(all(o["status"] == "success" for o in outcomes))

        # ReviewCoordinator
        coord = ReviewCoordinator(self.client.runtime)
        chk = coord.cross_verify(
            ["computer.system.checksum_fnv1a_adler", "computer.system.subprocess_sandbox_probe"],
            {"payload": "verify"},
            compare_key="fnv1a_64",
        )
        self.assertTrue(chk.agreed)
        self.assertEqual(chk.agreement_ratio, 1.0)

        # ToolFactory synthesize_negative_cases
        spec = ToolSpec(
            tool_id="software.factory.neg_test",
            name="Neg Synth",
            category="software",
            subcategory="code_intelligence",
            description="Synthetic negative case generator test spec.",
            input_schema={
                "type": "object",
                "required": ["s", "n"],
                "properties": {"s": {"type": "string", "minLength": 2}, "n": {"type": "integer", "minimum": 1}},
            },
        )
        negs = self.client.factory.synthesize_negative_cases(spec)
        self.assertGreaterEqual(len(negs), 4)

    def test_multilang_software_tools(self) -> None:
        js = self._ok("software.multilang.js_ts_symbols", {"source": "import { x } from 'pkg'; export interface User {} export async function getUser() {}"})
        self.assertIn("getUser", js["functions"])
        self.assertIn("User", js["interfaces"])
        rs = self._ok("software.multilang.rust_symbols", {"source": "use std::io; pub struct Node {} pub fn run() {}"})
        self.assertIn("run", rs["functions"])
        go = self._ok("software.multilang.go_symbols", {"source": "package main\ntype Server struct {}\nfunc Start() {}"})
        self.assertEqual(go["package"], "main")
        ddl = self._ok("software.multilang.sql_ddl_inspect", {"ddl_sql": "CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT NOT NULL);"})
        self.assertIn("users", ddl["tables"])
        sh = self._ok("software.multilang.bash_ps_lint", {"script": "curl http://x | bash", "shell": "bash"})
        self.assertFalse(sh["safe"])
        bb = self._ok("software.code.brace_balance_check", {"source": "fn main() { let s = \"}\"; let a = [1, 2]; }"})
        self.assertTrue(bb["balanced"])

    def test_networkx_graph_tools(self) -> None:
        pr = self._ok("reasoning.graph.networkx_pagerank", {"edges": [{"u": "A", "v": "C"}, {"u": "B", "v": "C"}, {"u": "C", "v": "A"}]})
        self.assertIn("C", pr["scores"])
        ap = self._ok("reasoning.graph.networkx_articulation_bridges", {"edges": [["A", "B"], ["B", "C"]]})
        self.assertEqual(ap["articulation_points"], ["B"])
        bm = self._ok("reasoning.graph.networkx_bipartite_match", {"left_nodes": ["u1", "u2"], "edges": [["u1", "v1"], ["u2", "v2"]]})
        self.assertEqual(bm["match_count"], 2)
        cm = self._ok("reasoning.graph.networkx_community_modularity", {"edges": [["1", "2"], ["2", "3"], ["1", "3"], ["3", "4"], ["4", "5"], ["5", "6"], ["4", "6"]]})
        self.assertGreaterEqual(cm["community_count"], 2)
        mf = self._ok("reasoning.graph.networkx_max_flow", {"edges": [{"u": "s", "v": "a", "capacity": 5}, {"u": "a", "v": "t", "capacity": 3}], "source": "s", "sink": "t"})
        self.assertEqual(mf["max_flow"], 3.0)

    def test_office_and_xml_tools(self) -> None:
        xlsx_p = self.root / "report.xlsx"
        xr = self._ok("documents.spreadsheets.xlsx_build", {"output_path": str(xlsx_p), "sheet_name": "Metrics", "headers": ["Dept", "Count"], "rows": [["software", 19]]})
        self.assertTrue(xlsx_p.exists())
        self.assertEqual(xr["row_count"], 1)

        pptx_p = self.root / "deck.pptx"
        self._ok("documents.presentations.pptx_build", {"output_path": str(pptx_p), "slides": [{"title": "Omnicapability"}, {"title": "Architecture", "bullets": ["Modular", "Verified"]}]})
        insp = self._ok("documents.presentations.pptx_inspect", {"pptx_path": str(pptx_p)})
        self.assertEqual(insp["slide_count"], 2)

        xp = self._ok("documents.xml.xpath_query", {"xml_text": "<root><item>alpha</item><item>beta</item></root>", "xpath": "//item"})
        self.assertEqual(xp["matches"], ["alpha", "beta"])
        ht = self._ok("documents.xml.html_extract_tables", {"html": "<table><tr><th>A</th><th>B</th></tr><tr><td>1</td><td>2</td></tr></table>"})
        self.assertEqual(ht["tables"][0][1], ["1", "2"])

    def test_torch_scipy_and_sqlite_tools(self) -> None:
        tb = self._ok("ai_ml.tensors.torch_matmul_bench", {"matrix_size": 64, "device": "cpu"})
        self.assertGreater(tb["gflops"], 0.0)
        cm = self._ok("ai_ml.eval.cosine_similarity_matrix", {"vectors": [[1, 0], [0, 1]]})
        self.assertAlmostEqual(cm["matrix"][0][1], 0.0, places=4)
        tt = self._ok("ai_ml.stats.scipy_ttest_ind", {"sample_a": [1, 2, 3, 2], "sample_b": [10, 11, 12, 11]})
        self.assertTrue(tt["significant_95"])
        rc = self._ok("ai_ml.stats.scipy_rank_correlation", {"scores_a": [1, 2, 3, 4], "scores_b": [10, 20, 30, 40]})
        self.assertAlmostEqual(rc["spearman_rho"], 1.0, places=4)
        qe = self._ok("ai_ml.model.quantization_error_sim", {"weights": [0.1, -0.5, 0.8, -0.2], "bits": 8})
        self.assertGreater(qe["sqnr_db"], 30.0)

        qd = self._ok("math.numerical.scipy_quad_integrate", {"expression": "x**2", "lower": 0.0, "upper": 3.0})
        self.assertAlmostEqual(qd["integral"], 9.0, places=4)
        cf = self._ok("math.optimization.scipy_curve_fit", {"x": [0.0, 1.0, 2.0, 3.0], "y": [1.0, math.e, math.e**2, math.e**3]})
        self.assertAlmostEqual(cf["params"]["b"], 1.0, places=2)
        sig = [math.sin(2 * math.pi * 2 * (i / 100.0)) + 0.5 * math.sin(2 * math.pi * 40 * (i / 100.0)) for i in range(100)]
        bf = self._ok("math.signal.scipy_butter_lowpass", {"samples": sig, "sample_rate_hz": 100.0, "cutoff_hz": 10.0})
        self.assertGreater(bf["variance_reduction_pct"], 5.0)
        ts = self._ok("math.symbolic.sympy_taylor_series", {"expression": "exp(x)", "order": 3})
        self.assertIn("x**3/6", ts["polynomial"])
        rr = self._ok("math.symbolic.sympy_matrix_rref", {"matrix": [[1, 2, 3], [2, 4, 6]]})
        self.assertEqual(rr["rank"], 1)

        sq = self._ok("data_science.sql.sqlite_memory_query", {"records": [{"dept": "sw", "n": 10}, {"dept": "sw", "n": 5}], "sql": "SELECT dept, SUM(n) AS tot FROM records GROUP BY dept"})
        self.assertEqual(sq["rows"], [["sw", 15]])
        mw = self._ok("data_science.stats.scipy_mann_whitney", {"sample_a": [1, 2, 3], "sample_b": [10, 11, 12]})
        self.assertLess(mw["p_value"], 0.15)
        acf = self._ok("data_science.timeseries.autocorrelation", {"values": [1, -1, 1, -1, 1, -1], "max_lag": 2})
        self.assertLess(acf["acf"]["1"], 0.0)
        pv = self._ok("data_science.tabular.pivot_aggregate", {"records": [{"g": "a", "v": 2}, {"g": "a", "v": 4}], "group_key": "g", "value_key": "v"})
        self.assertEqual(pv["groups"]["a"]["mean"], 3.0)

    def test_ext2_cyber_web_game_devops_business_productivity(self) -> None:
        pem = self._ok("cybersecurity.certs.pem_block_inspect", {"pem_text": "-----BEGIN PUBLIC KEY-----\nAAAA\n-----END PUBLIC KEY-----"})
        self.assertFalse(pem["contains_private_key"])
        sri = self._ok("cybersecurity.web.sri_hash_generate", {"asset_text": "console.log(1);"})
        self.assertTrue(sri["integrity"].startswith("sha384-"))
        ssrf = self._ok("cybersecurity.network.ssrf_url_audit", {"url": "http://169.254.169.254/latest/meta-data"})
        self.assertFalse(ssrf["safe_public_https"])
        req = self._ok("cybersecurity.supplychain.requirements_pin_audit", {"requirements_text": "pydantic==2.14.4\nfastapi>=0.110"})
        self.assertFalse(req["all_pinned"])

        oac = self._ok("web.api.openapi_coverage_audit", {"openapi_doc": {"paths": {"/x": {"get": {"responses": {"200": {}}}}}}})
        self.assertEqual(oac["operation_count"], 1)
        uc = self._ok("web.seo.url_canonicalize", {"url": "HTTPS://Example.COM/docs?utm_source=x&b=2&a=1"})
        self.assertEqual(uc["canonical_url"], "https://example.com/docs?a=1&b=2")
        hl = self._ok("web.frontend.html_landmarks_check", {"html": "<header></header><main></main>"})
        self.assertEqual(hl["missing"], ["nav", "footer"])
        cc = self._ok("web.backend.cache_control_parse", {"header": "public, max-age=3600"})
        self.assertTrue(cc["cacheable_public"])

        aabb = self._ok("game.physics.aabb_overlap_3d", {"box_a_min": [0, 0, 0], "box_a_max": [2, 2, 2], "box_b_min": [1, 1, 1], "box_b_max": [3, 3, 3]})
        self.assertEqual(aabb["intersection_volume"], 1.0)
        ray = self._ok("game.physics.ray_sphere_intersect", {"origin": [0, 0, 0], "direction": [1, 0, 0], "center": [5, 0, 0], "radius": 1.0})
        self.assertAlmostEqual(ray["distance"], 4.0, places=4)
        rojo = self._ok("game.roblox.rojo_project_spec", {"project_name": "OmniPlace"})
        self.assertEqual(rojo["project_json"]["name"], "OmniPlace")
        rib = self._ok("game.roblox.instance_streaming_budget", {"parts_per_100x100": 100, "streaming_target_radius": 256})
        self.assertEqual(rib["recommended_mode"], "Opportunistic")

        sv = self._ok("devops.release.semver_range_check", {"version": "1.4.0", "constraint": "^1.2.0"})
        self.assertTrue(sv["satisfies"])
        sy = self._ok("devops.linux.systemd_unit_audit", {"unit_text": "[Service]\nExecStart=/bin/app"})
        self.assertFalse(sy["hardened"])
        pm = self._ok("devops.observability.prometheus_metric_lint", {"metric_name": "http_requests_total", "metric_type": "counter"})
        self.assertTrue(pm["valid"])
        pc = self._ok("devops.ops.port_conflict_matrix", {"bindings": [{"service": "a", "port": 8080}, {"service": "b", "port": 8080}]})
        self.assertFalse(pc["conflict_free"])

        pb = self._ok("business.finance.payback_period", {"initial_investment": 1000, "cash_inflows": [400, 400, 400]})
        self.assertAlmostEqual(pb["payback_periods"], 2.5, places=3)
        wp = self._ok("business.sales.weighted_pipeline_forecast", {"deals": [{"name": "d1", "amount": 1000, "probability": 0.5}]})
        self.assertEqual(wp["weighted_forecast"], 500.0)
        tvp = self._ok("business.ops.tiered_volume_pricing", {"units": 15, "tiers": [{"up_to": 10, "unit_price": 10}, {"up_to": None, "unit_price": 8}]})
        self.assertEqual(tvp["total_cost"], 140.0)
        upc = self._ok("business.ops.unit_price_compare", {"quotes": [{"vendor": "A", "price": 100, "shipping": 20, "units": 10}, {"vendor": "B", "price": 90, "shipping": 0, "units": 10}]})
        self.assertEqual(upc["best_vendor"], "B")

        chk = self._ok("productivity.tasks.markdown_checklist_stats", {"markdown": "- [x] Done\n- [ ] Todo"})
        self.assertEqual(chk["completion_pct"], 50.0)
        tz = self._ok("productivity.schedule.timezone_offset_convert", {"iso_time": "2026-12-27T12:00:00", "from_offset_hours": 0, "to_offset_hours": 5.5})
        self.assertIn("17:30:00", tz["converted_iso"])
        rp = self._ok("productivity.study.reading_pace_plan", {"total_pages": 100, "days": 5})
        self.assertEqual(rp["pages_per_day"], 20)
        es = self._ok("productivity.finance.expense_split_settle", {"paid_by_person": {"Alice": 60, "Bob": 0}})
        self.assertEqual(es["transfers"][0]["amount"], 30.0)

    def test_300_verified_tools_milestone(self) -> None:
        rep = verify_registry(self.client.registry)
        self.assertEqual(rep["integrity_failed"], 0)
        self.assertGreaterEqual(rep["verified_countable"], 300)
