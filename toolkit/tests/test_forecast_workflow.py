import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
try:
    import blind_benchmark_builder as bbb  # noqa: E402
except ImportError:
    bbb = None  # type: ignore[assignment]
import forecast_mcp as fmcp  # noqa: E402
import forecast_workflow as fw  # noqa: E402

HAS_PRIVATE_BLIND_CORPUS = bbb is not None and fw.DEFAULT_BLIND_BENCHMARK_PATH.is_file()


class ForecastWorkflowZeroLeakageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sandbox = fw.BlindEvaluationSandbox()
        cls.dataset = cls.sandbox.load_benchmark() if HAS_PRIVATE_BLIND_CORPUS else None

    @unittest.skipUnless(HAS_PRIVATE_BLIND_CORPUS, "Requires private blind_backtest_benchmark.json & builder")
    def test_blind_benchmark_integrity_and_paired_bidirectional_hygiene(self):
        self.assertTrue(fw.DEFAULT_BLIND_BENCHMARK_PATH.is_file())
        self.assertTrue(fw.DEFAULT_WORKFLOW_BENCHMARK_PATH.is_file())

        pit_items = self.dataset["point_in_time_events"]
        lh_items = self.dataset["decontextualized_long_horizon"]
        self.assertGreaterEqual(len(pit_items), 55)
        self.assertGreaterEqual(len(lh_items), 100)

        post_holdout = [q for q in pit_items if q["cutoff_split"] == "post_2025_03_strict_holdout"]
        self.assertGreaterEqual(len(post_holdout), 35)

        for q in pit_items:
            audit = fw.ArchivistScrubber.audit_point_in_time_item(q)
            self.assertTrue(audit["passed"], f"{q['question_id']} failed scrubber: {audit['violations']}")
            self.assertNotIn("t0_signals", q["t0_evidence_pack"])
            blind = fw.ArchivistScrubber.make_blind_view(q)
            for secret in fw.OUTCOME_SECRET_KEYS:
                self.assertNotIn(secret, blind)

        for item in lh_items:
            self.assertNotIn("t0_signals", item["t0_structural_pack"])
            probe = bbb.probe_anonymized_leakage(
                f"{item['anonymized_statement']} {item['anonymized_condition']}"
            )
            self.assertTrue(probe["passed"], f"{item['question_id']} leaked: {probe['violations']}")
            blind = fw.ArchivistScrubber.make_blind_view(item)
            for secret in fw.OUTCOME_SECRET_KEYS:
                self.assertNotIn(secret, blind)

    @unittest.skipUnless(HAS_PRIVATE_BLIND_CORPUS, "Requires private blind_backtest_benchmark.json & builder")
    def test_archivist_scrubber_blocks_all_leakage_channels(self):
        clean = copy.deepcopy(self.dataset["point_in_time_events"][0])
        self.assertTrue(fw.ArchivistScrubber.audit_point_in_time_item(clean)["passed"])

        # 1. Post-cutoff published_date leak
        bad_date = copy.deepcopy(clean)
        bad_date["t0_evidence_pack"]["items"][0]["published_date"] = "2026-01-01"
        res1 = fw.ArchivistScrubber.audit_point_in_time_item(bad_date)
        self.assertFalse(res1["passed"])
        self.assertTrue(any("published_after_as_of" in v for v in res1["violations"]))

        # 2. Hindsight / Wikipedia dynamic URL leak
        bad_wiki = copy.deepcopy(clean)
        bad_wiki["t0_evidence_pack"]["items"][0]["summary"] = "事后证明见 https://en.wikipedia.org/wiki/2023_banking"
        res2 = fw.ArchivistScrubber.audit_point_in_time_item(bad_wiki)
        self.assertFalse(res2["passed"])

        # 3. Unexplained future year factual leak
        bad_yr = copy.deepcopy(clean)
        bad_yr["t0_evidence_pack"]["items"][0]["summary"] = "2025年发布的官方终值报告证实经济平稳。"
        res3 = fw.ArchivistScrubber.audit_point_in_time_item(bad_yr)
        self.assertFalse(res3["passed"])
        self.assertTrue(any("unexplained_future_year" in v for v in res3["violations"]))

        # 4. One-sided evidence (missing counter-evidence) rejected
        one_sided = copy.deepcopy(clean)
        one_sided["t0_evidence_pack"]["items"] = [
            e for e in one_sided["t0_evidence_pack"]["items"] if e["relation"] == "support"
        ]
        res4 = fw.ArchivistScrubber.audit_point_in_time_item(one_sided)
        self.assertFalse(res4["passed"])
        self.assertIn("paired_bidirectional_evidence_required", res4["violations"])

        # 5. Hand-authored signal floats forbidden
        hand_sig = copy.deepcopy(clean)
        hand_sig["t0_evidence_pack"]["t0_signals"] = {"hype": 0.5}
        res5 = fw.ArchivistScrubber.audit_point_in_time_item(hand_sig)
        self.assertFalse(res5["passed"])
        self.assertIn("hand_authored_signal_floats_forbidden", res5["violations"])

        # 6. Forecaster suite raises fatal error if outcome key is not stripped
        with self.assertRaises(RuntimeError):
            self.sandbox.suite.predict_arm_a_naive(clean)

    @unittest.skipUnless(HAS_PRIVATE_BLIND_CORPUS, "Requires private blind_backtest_benchmark.json & builder")
    def test_structural_anonymizer_and_leakage_probe(self):
        raw = "丹尼尔·贝尔在《后工业社会的来临》中预测，到2015年美国与中国在麻省理工学院关注的技术领域将超过欧洲。"
        masked = bbb.anonymize_historical_claim(raw, pub_year=1999)
        self.assertNotIn("2015", masked)
        self.assertNotIn("美国", masked)
        self.assertNotIn("中国", masked)
        self.assertNotIn("欧洲", masked)
        self.assertNotIn("麻省理工", masked)
        self.assertNotIn("丹尼尔·贝尔", masked)
        self.assertNotIn("《后工业社会的来临》", masked)
        self.assertIn("[T0+16年]", masked)

        probe_clean = bbb.probe_anonymized_leakage(masked, book_title="后工业社会的来临", author="丹尼尔·贝尔")
        self.assertTrue(probe_clean["passed"])
        probe_leaky = bbb.probe_anonymized_leakage(raw, book_title="后工业社会的来临", author="丹尼尔·贝尔")
        self.assertFalse(probe_leaky["passed"])
        self.assertGreater(probe_leaky["leakage_score"], 0.5)

    def test_horizon_domain_router_across_four_tiers_and_seven_plugins(self):
        router = self.sandbox.router

        t1_macro = router.route(
            statement="美联储是否会在2026年9月FOMC议息会议上调联邦基金利率25bp？",
            target_years=0.15,
        )
        self.assertEqual(t1_macro["triage_coordinates"]["horizon_tier_id"], "T1_micro_event")
        self.assertEqual(t1_macro["triage_coordinates"]["domain_plugin_id"], "macro_central_bank_markets")
        self.assertTrue(any("人口" in m for m in t1_macro["horizon_protocol"]["muted_noise_variables"]))

        t2_semi = router.route(
            statement="到2027年底台积电CoWoS先进封装与2nm晶圆营收占比突破12%，人形机器人取代30%车厂存量工人",
            target_years=2.0,
        )
        self.assertEqual(t2_semi["triage_coordinates"]["horizon_tier_id"], "T2_capex_delivery")
        self.assertEqual(t2_semi["triage_coordinates"]["domain_plugin_id"], "semiconductor_heavy_tech_mfg")
        self.assertIsNotNone(t2_semi["quadrant_red_team"]["bass_four_layer_audit"])

        t2_bio = router.route(
            statement="一款刚进入I期临床的基因编辑新药在18个月内获FDA正式BLA批准上市",
            target_years=1.5,
        )
        self.assertEqual(t2_bio["triage_coordinates"]["domain_plugin_id"], "biotech_clinical_regulated")

        t3_energy = router.route(
            statement="未来十年全球公用事业级光伏与无钴LFP储能新增装机占比持续提升",
            target_years=10.0,
        )
        self.assertEqual(t3_energy["triage_coordinates"]["horizon_tier_id"], "T3_structural_regime")
        self.assertEqual(t3_energy["triage_coordinates"]["domain_plugin_id"], "energy_minerals_power_grid")

        t4_geo = router.route(
            statement="未来二十五年关键海峡航运安全与同盟军费负担决定大国权力均势",
            target_years=25.0,
        )
        self.assertEqual(t4_geo["triage_coordinates"]["horizon_tier_id"], "T4_slow_chassis")
        self.assertEqual(t4_geo["triage_coordinates"]["domain_plugin_id"], "geopolitics_security_trade")

    def test_four_arm_ablation_and_walk_forward_calibration_dominance(self):
        saved = json.loads(fw.DEFAULT_WORKFLOW_BENCHMARK_PATH.read_text(encoding="utf-8"))
        saved_sha = saved.pop("benchmark_sha256")
        calc_sha = hashlib.sha256(json.dumps(saved, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
        self.assertEqual(saved_sha, calc_sha)

        rep = self.sandbox.run_full_ablation() if HAS_PRIVATE_BLIND_CORPUS else saved
        t1_post = rep["track1_strict_post_2025_03_holdout"]["arms"]
        b_mkt = t1_post["Market_Consensus_At_Cutoff"]["brier"]
        b_a = t1_post["Arm_A_Naive_Narrative"]["brier"]
        b_b = t1_post["Arm_B_Uniform_Checklist"]["brier"]
        b_c = t1_post["Arm_C_Horizon_Domain_Router"]["brier"]
        b_d = t1_post["Arm_D_Routed_WalkForward_Calibrated"]["brier"]

        # Strict ordering on post-cutoff blind holdout: Arm D < Arm C < Arm B < Arm A and Arm D < Market
        self.assertLess(b_d, b_c)
        self.assertLess(b_c, b_b)
        self.assertLess(b_b, b_a)
        self.assertLess(b_d, b_mkt)

        boot = rep["track1_strict_post_2025_03_holdout"]["paired_cluster_bootstrap_tests"]
        self.assertLess(boot["Arm_C_vs_Arm_B_routing_gain"]["p_value_one_sided"], 0.01)
        self.assertLess(boot["Arm_D_vs_Arm_B_full_workflow_gain"]["p_value_one_sided"], 0.01)
        self.assertLess(boot["Arm_D_vs_Market_Consensus"]["p_value_one_sided"], 0.01)

        # Track 2 long-horizon anonymized corpus: Routed Arm C strictly beats Uniform Arm B & Naive Arm A
        t2 = rep["track2_decontextualized_long_horizon"]["arms"]
        self.assertLess(t2["Arm_C_Horizon_Domain_Router"]["brier"], t2["Arm_B_Uniform_Checklist"]["brier"])
        self.assertLess(t2["Arm_B_Uniform_Checklist"]["brier"], t2["Arm_A_Naive_Narrative"]["brier"])
        self.assertLess(t2["Arm_C_Horizon_Domain_Router"]["ece"], t2["Arm_A_Naive_Narrative"]["ece"])

        # Monotonicity and confirmation bias guard in live probability calibration
        low = self.sandbox.calibrate_live_probability(statement="美联储下月降息", raw_probability=0.25, target_years=0.2)
        high = self.sandbox.calibrate_live_probability(statement="美联储下月降息", raw_probability=0.75, target_years=0.2)
        self.assertLess(low["calibrated_probability"], high["calibrated_probability"])

        no_counter = self.sandbox.calibrate_live_probability(
            statement="美联储下月降息", raw_probability=0.70, support_evidence_count=3, counter_evidence_count=0
        )
        self.assertIsNotNone(no_counter["confirmation_bias_warning"])

    def test_mcp_and_cli_workflow_endpoints(self):
        srv = fmcp.ForecastMCPServer()
        tools = srv.handle_request({"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}})
        tool_names = {t["name"] for t in tools["result"]["tools"]}
        self.assertIn("route_forecast_workflow", tool_names)
        self.assertIn("calibrate_forecast_probability", tool_names)
        self.assertIn("get_blind_workflow_ablation", tool_names)

        cal_resp = srv.handle_request({
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {
                "name": "calibrate_forecast_probability",
                "arguments": {
                    "statement": "到2028年底全球LFP动力电池装机占比超过50%",
                    "raw_probability": 0.72,
                    "target_years": 2.0,
                    "support_evidence_count": 2,
                    "counter_evidence_count": 1,
                },
            },
        })
        self.assertFalse(cal_resp["result"]["isError"])
        cal_data = json.loads(cal_resp["result"]["content"][0]["text"])
        self.assertTrue(0.05 < cal_data["calibrated_probability"] < 0.95)

        abl_resp = srv.handle_request({
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "get_blind_workflow_ablation", "arguments": {}},
        })
        self.assertFalse(abl_resp["result"]["isError"])
        abl_data = json.loads(abl_resp["result"]["content"][0]["text"])
        self.assertIn("phase3_level2_post_training_gate", abl_data)

        # CLI self-test
        mcp_script = Path(__file__).resolve().parents[1] / "forecast_mcp.py"
        proc = subprocess.run([sys.executable, str(mcp_script), "--self-test"], capture_output=True, timeout=15, check=True)
        self.assertIn('"self_test": "passed"', proc.stdout.decode("utf-8"))


if __name__ == "__main__":
    unittest.main()
