"""Phase 2 tests: OpenAPI HTTP executor, registry verifier, operational learning, and 48 new capabilities."""

from __future__ import annotations

import json
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from click.testing import CliRunner

from apps.cli.main import cli
from core.verification.verifier import verify_registry
from sdk.client import OmniClient
from security.permissions import PermissionPolicy


class _EchoHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        payload = {"path": self.path, "ok": True}
        raw = json.dumps(payload).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def log_message(self, format: str, *args: object) -> None:
        return


class TestPhase2InfrastructureAndTools(unittest.TestCase):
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

    def test_openapi_live_http_connector_and_network_policy(self) -> None:
        srv = HTTPServer(("127.0.0.1", 0), _EchoHandler)
        port = srv.server_address[1]
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        try:
            doc = {
                "openapi": "3.0.0",
                "servers": [{"url": f"http://127.0.0.1:{port}"}],
                "paths": {
                    "/items/{item_id}": {
                        "get": {
                            "operationId": "getItem",
                            "summary": "Fetch item by ID from local server",
                            "parameters": [
                                {"name": "item_id", "in": "path", "required": True, "schema": {"type": "string"}},
                                {"name": "detail", "in": "query", "schema": {"type": "string"}},
                            ],
                        }
                    }
                },
            }
            specs = self.client.openapi.compile_connectors(doc, namespace="localdemo")
            self.client.registry.register(specs[0], check_duplicates=False)

            # Default local policy blocks network egress
            denied = self.client.run(specs[0].tool_id, {"item_id": "42", "detail": "full"})
            self.assertEqual(denied.status, "denied")

            # Authorized network policy executes and wraps output as untrusted
            net_policy = PermissionPolicy.permissive_local(self.root)
            net_policy.granted_permissions.add("network:outbound")
            net_policy.allow_network = True
            ok_res = self.client.run(
                specs[0].tool_id,
                {"item_id": "42", "detail": "full"},
                policy_override=net_policy,
            )
            self.assertEqual(ok_res.status, "success")
            self.assertEqual(ok_res.output["status_code"], 200)
            self.assertEqual(ok_res.output["body"]["provenance"], "untrusted_external_data")
            self.assertEqual(ok_res.output["body"]["payload"]["path"], "/items/42?detail=full")
        finally:
            srv.shutdown()
            srv.server_close()

    def test_verifier_and_learning_feedback(self) -> None:
        rep = verify_registry(self.client.registry)
        self.assertEqual(rep["integrity_failed"], 0)
        self.assertGreaterEqual(rep["verified_countable"], 196)

        runner = CliRunner()
        r = runner.invoke(cli, ["--workspace", str(self.root), "tools", "verify"])
        self.assertEqual(r.exit_code, 0)

        self.client.learning.record_feedback("software.code.docstring_coverage", "docstring", 1)
        self.assertGreater(self.client.learning.get_ranking_prior("software.code.docstring_coverage"), 0.0)
        with self.assertRaises(ValueError):
            self.client.learning.record_feedback("software.code.docstring_coverage", "docstring", 5)

    def test_phase2_software(self) -> None:
        src = 'def f(x):\n    """Add one."""\n    return x + 1\ndef g(y):\n    return y\n'
        dc = self._ok("software.code.docstring_coverage", {"source": src})
        self.assertEqual(dc["coverage_pct"], 50.0)
        hm = self._ok("software.code.halstead_metrics", {"source": src})
        self.assertGreater(hm["volume"], 0)
        spdx = self._ok("software.repo.license_spdx_identify", {"license_text": "Apache License\nVersion 2.0, January 2004\nGrant of Patent License"})
        self.assertEqual(spdx["spdx_id"], "Apache-2.0")
        jsi = self._ok("software.test.json_schema_infer", {"samples": [{"id": 1, "name": "a"}, {"id": 2, "name": "b", "opt": True}]})
        self.assertEqual(jsi["schema"]["required"], ["id", "name"])
        ch = self._ok("software.cli.help_flag_extract", {"help_text": "Options:\n  -v, --verbose    Enable verbose output\n  --limit INT      Max rows"})
        self.assertEqual(ch["option_count"], 2)

    def test_phase2_ai_ml(self) -> None:
        bpe = self._ok("ai_ml.data.bpe_vocab_estimate", {"corpus": "low lower lowest newer wider", "num_merges": 10})
        self.assertGreater(bpe["compression_ratio"], 1.0)
        cb = self._ok("ai_ml.data.class_balance_audit", {"labels": ["a", "a", "a", "b"]})
        self.assertEqual(cb["imbalance_ratio"], 3.0)
        knn = self._ok("ai_ml.model.cosine_embedding_knn", {"query": [1.0, 0.0], "corpus_vectors": [{"id": "x", "vector": [0.9, 0.1]}, {"id": "y", "vector": [0.0, 1.0]}], "top_k": 1})
        self.assertEqual(knn["neighbors"][0]["id"], "x")
        rl = self._ok("ai_ml.eval.rouge_l_score", {"candidate": "the cat sat on mat", "reference": "the cat sat on the mat"})
        self.assertGreater(rl["f1"], 0.8)
        kv = self._ok("ai_ml.inference.kv_cache_memory", {"num_layers": 32, "num_kv_heads": 8, "head_dim": 128, "seq_len": 4096})
        self.assertGreater(kv["kv_cache_mb"], 500)

    def test_phase2_game_development(self) -> None:
        cave = self._ok("game.world.cellular_cave", {"width": 20, "height": 16, "iterations": 3, "seed": 4})
        self.assertGreater(cave["open_ratio"], 0.1)
        nav = self._ok("game.world.astar_navgrid", {"grid": [[0, 0, 0], [1, 1, 0], [0, 0, 0]], "start": [0, 0], "goal": [2, 0]})
        self.assertTrue(nav["found"])
        xp = self._ok("game.gameplay.xp_progression_curve", {"max_level": 5, "base_xp": 100})
        self.assertEqual(len(xp["levels"]), 4)
        dlg = self._ok("game.gameplay.dialogue_tree_validate", {"start_node": "intro", "nodes": {"intro": ["ask"], "ask": [], "orphan": []}})
        self.assertEqual(dlg["unreachable_nodes"], ["orphan"])
        ds = self._ok("game.roblox.datastore_budget", {"players_per_server": 20, "autosave_interval_sec": 60, "avg_payload_kb": 64})
        self.assertTrue(ds["within_budget"])

    def test_phase2_data_science(self) -> None:
        ma = self._ok("data_science.timeseries.moving_average", {"values": [10, 20, 30, 40], "window": 2})
        self.assertEqual(ma["sma"], [None, 15.0, 25.0, 35.0])
        km = self._ok("data_science.ml.kmeans_cluster", {"points": [[0, 0], [0.5, 0], [10, 10], [10.5, 10]], "k": 2})
        self.assertEqual(len(km["centroids"]), 2)
        sql = self._ok("data_science.sql.query_safety_lint", {"sql": "DELETE FROM users"})
        self.assertFalse(sql["safe"])
        chi = self._ok("data_science.stats.chi_square_gof", {"observed": [10, 10], "expected": [10, 10]})
        self.assertEqual(chi["chi_square"], 0.0)
        sc = self._ok("data_science.transforms.minmax_zscore_scale", {"values": [0, 5, 10], "method": "minmax"})
        self.assertEqual(sc["scaled"], [0.0, 0.5, 1.0])

    def test_phase2_cybersecurity(self) -> None:
        cidr = self._ok("cybersecurity.network.cidr_analyze", {"cidr": "192.168.1.10/24"})
        self.assertEqual(cidr["network"], "192.168.1.0")
        self.assertTrue(cidr["is_private"])
        totp = self._ok("cybersecurity.auth.totp_generate_verify", {"secret_base32": "JBSWY3DPEHPK3PXP", "timestamp": 1700000000})
        ver = self._ok("cybersecurity.auth.totp_generate_verify", {"secret_base32": "JBSWY3DPEHPK3PXP", "timestamp": 1700000000, "candidate_code": totp["code"]})
        self.assertTrue(ver["valid"])
        logs = self._ok("cybersecurity.logs.http_anomaly_scan", {"log_lines": ['1.2.3.4 - - "GET /../../etc/passwd HTTP/1.1" 404 100']})
        self.assertEqual(len(logs["suspicious_events"]), 1)
        rbac = self._ok("cybersecurity.policy.rbac_matrix_audit", {"roles": {"viewer": ["read", "delete_all"]}})
        self.assertFalse(rbac["compliant"])
        sig = self._ok("cybersecurity.crypto.hmac_sign_verify", {"message": "payload", "key": "secret"})
        chk = self._ok("cybersecurity.crypto.hmac_sign_verify", {"message": "payload", "key": "secret", "expected_hex": sig["hmac_sha256"]})
        self.assertTrue(chk["verified"])

    def test_phase2_mathematics(self) -> None:
        ode = self._ok("math.numerical.ode_rk4_linear", {"a": 1.0, "b": 0.0, "c": 0.0, "y0": 1.0, "t0": 0.0, "t1": 1.0, "steps": 50})
        self.assertAlmostEqual(ode["y_final"], 2.71828, places=4)
        prob = self._ok("math.probability.binomial_normal", {"distribution": "binomial", "n": 4, "p": 0.5, "k": 2})
        self.assertAlmostEqual(prob["density_or_pmf"], 0.375, places=4)
        hull = self._ok("math.geometry.convex_hull_2d", {"points": [[0, 0], [4, 0], [4, 4], [0, 4], [2, 2]]})
        self.assertEqual(hull["hull_area"], 16.0)
        rts = self._ok("math.numerical.polynomial_roots", {"coefficients": [1, -5, 6]})
        self.assertEqual(rts["real_roots"], [2.0, 3.0])
        mst = self._ok("math.graph.mst_kruskal", {"edges": [{"u": "A", "v": "B", "w": 1}, {"u": "B", "v": "C", "w": 2}, {"u": "A", "v": "C", "w": 5}]})
        self.assertEqual(mst["total_weight"], 3.0)

    def test_phase2_reasoning(self) -> None:
        top = self._ok("reasoning.decision.topsis_rank", {"alternatives": [{"id": "opt1", "values": [10, 100]}, {"id": "opt2", "values": [8, 200]}], "weights": [0.5, 0.5], "benefit_criteria": [True, False]})
        self.assertEqual(top["best_id"], "opt1")
        mm = self._ok("reasoning.search.minimax_alphabeta", {"tree": {"children": {"L": {"children": {"l1": 3, "l2": 5}}, "R": {"children": {"r1": 2, "r2": 9}}}}})
        self.assertEqual(mm["optimal_value"], 3.0)
        self.assertEqual(mm["best_move"], "L")
        edf = self._ok("reasoning.constraints.job_schedule_edf", {"jobs": [{"id": "j1", "duration": 2, "deadline": 3}, {"id": "j2", "duration": 1, "deadline": 5}]})
        self.assertTrue(edf["all_on_time"])
        fc = self._ok("reasoning.symbolic.horn_forward_chain", {"facts": ["A", "B"], "rules": [{"if_all": ["A", "B"], "then": "C"}, {"if_all": ["C"], "then": "Goal"}], "query": "Goal"})
        self.assertTrue(fc["query_proved"])
        scc = self._ok("reasoning.graph.tarjan_scc", {"adjacency": {"A": ["B"], "B": ["A", "C"], "C": []}})
        self.assertTrue(scc["has_cycles"])

    def test_phase2_documents_web_productivity(self) -> None:
        patch = self._ok("documents.text.line_patch_apply", {"content": "hello world", "edits": [{"target": "world", "replacement": "omni"}]})
        self.assertEqual(patch["patched_content"], "hello omni")
        la = self._ok("documents.markdown.link_audit", {"markdown": "See [[Home]] and [Site](https://example.org)"})
        self.assertEqual(la["wikilinks"], ["Home"])
        md_tbl = self._ok("documents.data.csv_to_markdown_table", {"csv_text": "a,b\n1,2"})
        self.assertIn("| a | b |", md_tbl["markdown_table"])
        red = self._ok("documents.text.redact_terms", {"text": "SecretProject launch", "terms": ["SecretProject"]})
        self.assertEqual(red["replacements"], 1)
        tree = self._ok("documents.files.tree_snapshot", {"directory": str(self.root), "max_depth": 2})
        self.assertIn("/", tree["tree"])

        spec = self._ok("web.frontend.css_specificity", {"selectors": ["#nav .item", "div p"]})
        self.assertEqual(spec["highest_selector"], "#nav .item")
        rob = self._ok("web.seo.robots_txt_audit", {"robots_txt": "User-agent: *\nDisallow: /admin", "test_path": "/admin/panel"})
        self.assertFalse(rob["allowed"])
        rl = self._ok("web.api.rate_limit_simulate", {"capacity": 2, "refill_per_sec": 1, "timestamps_sec": [0.0, 0.1, 0.2]})
        self.assertEqual(rl["throttled_count"], 1)
        ck = self._ok("web.backend.cookie_security_audit", {"set_cookie_header": "sid=abc; Secure; HttpOnly; SameSite=Lax"})
        self.assertTrue(ck["hardened"])

        ci = self._ok("productivity.finance.compound_interest", {"principal": 1000, "annual_rate_pct": 12, "years": 1})
        self.assertGreater(ci["final_balance"], 1120)
        pom = self._ok("productivity.study.pomodoro_plan", {"cycles": 4})
        self.assertEqual(pom["focus_total_minutes"], 100)
        wf = self._ok("productivity.text.word_frequency_clean", {"text": "python sqlite python runtime"})
        self.assertEqual(wf["top_words"][0]["word"], "python")
        obs = self._ok("productivity.notes.obsidian_frontmatter_lint", {"markdown": "---\ntags: [core, omni]\n---\nBody"})
        self.assertTrue(obs["valid"])
