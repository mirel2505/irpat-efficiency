import unittest
from datetime import datetime, timezone
from custom_components.irpat_efficiency.flow_trial import trial_candidate
from custom_components.irpat_efficiency.hybrid_evidence import mode_key


class FlowTrialTests(unittest.TestCase):
    def setUp(self):
        self.t = {"sources": [{"id": "s", "zone_ids": ["z"], "source_type": "heat_pump"}],
                  "zones": [{"id": "z"}], "manifolds": [{"id": "m", "zone_id": "z"}],
                  "circuits": [{"id": c, "manifold_id": "m"} for c in ("a", "b")]}
        self.a = {"z": {"status": "review_conditions", "outdoor_means_c": [5, 5],
                        "rooms": {"r": {"direction": "decrease", "mean_error_c": -0.5, "relative_error_c": 1.3,
                                        "circuits": [{"id": "a"}]}},
                        "adjustment_effect": {"status": "observed_effect", "outcome": "improved",
                                              "saved_review": {"decision": "keep"}}}}
        self.now = 10000
        self.j = [{"id": "latest", "phase": "observation", "manifold_id": "m",
                   "timestamp": datetime.fromtimestamp(self.now-60, timezone.utc).isoformat(),
                   "flows_lmin": {"a": 2., "b": 8.}, "manifold_total_lmin": 10.}]
        self.s = [{"group": "sources", "owner_id": "s", "role": "flow", "unit": "m³/h",
                   "value": .6, "status": "reported", "timestamp": self.now-30}]
        effect = {"evaluation_basis":"relative_to_other_rooms","flow_direction": "decrease", "outdoor_after_c": 5, "outcome": "improved",
                  "flow": {"before_lmin": 2.1, "difference_lmin": -.2},
                  "normalized_changes": {"a": {"before_lmin": 2.1}, "b": {"before_lmin": 7.9}},
                  "relative_response_c": -.3}
        self.r = [{"epoch": 0, "circuit_id": "a", "manual_review": True, "decision": "keep",
                   "effect": dict(effect, snapshot_id=i, before_start=n*1000, after_end=(n+1)*1000)}
                  for n, i in enumerate(("old1", "old2"))]

    def call(self, **kw):
        args = dict(source_min=7., source_max=15., loop_min=.5, loop_max=3., confirmed=True)
        args.update(kw)
        return trial_candidate(self.t, self.a, self.r, 0, self.j, self.s, self.now, "z", "r", **args)

    def test_candidate_is_bounded_and_manual(self):
        r = self.call()
        self.assertEqual(r["status"], "manual_trial")
        self.assertAlmostEqual(r["change_lmin"], -.2)
        self.assertAlmostEqual(r["trial_lmin"], 1.8)
        self.assertFalse(r["automatic_control"])
        self.assertTrue(r["requires_remeasurement"])

    def test_low_margin(self):
        self.assertEqual(self.call(source_min=9.5)["status"], "outside_limits")

    def test_stale_source(self):
        self.s[0]["timestamp"] -= 1000
        self.assertEqual(self.call()["status"], "source_flow_required")

    def test_mismatch(self):
        self.s[0]["value"] = 1.
        self.assertEqual(self.call()["status"], "flow_boundary_mismatch")

    def test_requires_two(self):
        self.r.pop()
        self.assertEqual(self.call()["status"], "learning_required")

    def test_negative_review_blocks(self):
        self.r[1]["decision"] = "uncertain"
        self.assertEqual(self.call()["status"], "conflicting_history")

    def test_hybrid_blocks(self):
        self.t["sources"].append(dict(self.t["sources"][0], id="other"))
        self.assertEqual(self.call()["status"], "unsupported_boundary")

    def test_confirmation(self):
        self.assertEqual(self.call(confirmed=False)["status"], "review_required")

    def test_incomplete_flow(self):
        self.j[0]["flows_lmin"].pop("b")
        self.assertEqual(self.call()["status"], "fresh_readings_required")

    def test_no_pending_effect(self):
        self.a["z"]["adjustment_effect"]["status"] = "awaiting_effect"
        self.assertEqual(self.call()["status"], "advice_not_ready")

    def test_loop_bound(self):
        self.assertEqual(self.call(loop_min=1.98)["status"], "step_too_small")

    def hybrid(self):
        self.t["sources"][0]["mode_binding"] = {"entity_id": "sensor.mode_s"}
        self.t["sources"].append({"id": "gas", "zone_ids": ["z"], "source_type": "gas",
                                  "mode_binding": {"entity_id": "sensor.mode_gas"}})
        self.s[0]["entity_id"] = "sensor.flow_s"
        self.s.append(dict(self.s[0], owner_id="gas", entity_id="sensor.flow_gas", value=0))
        self.modes = {"s": {"status": "reported", "mode": "heating"},
                      "gas": {"status": "reported", "mode": "off"}}
        end = self.now//300*300
        self.series = {mode_key(s): {str(k): v for k in range(end-172800,end,300)}
                       for s,v in (("s",1),("gas",0))}
        self.a["z"]["adjustment_effect"]["source_id"] = "s"
        for r in self.r:
            r["effect"]["source_id"] = "s"

    def hybrid_call(self):
        return self.call(selected_source_id="s", modes=self.modes, series=self.series)

    def test_alternate_source_trial(self):
        self.hybrid()
        r = self.hybrid_call()
        self.assertEqual(r["status"], "manual_trial")
        self.assertEqual(r["source_id"], "s")
        self.assertTrue(r["alternate_source_evidence"])

    def test_hybrid_wrong_historical_source(self):
        self.hybrid()
        self.r[1]["effect"]["source_id"] = "gas"
        self.assertEqual(self.hybrid_call()["status"], "learning_required")

    def test_hybrid_live_other_flow(self):
        self.hybrid()
        self.s[1]["value"] = .02
        self.assertEqual(self.hybrid_call()["status"], "source_isolation_required")

    def test_hybrid_gap(self):
        self.hybrid()
        self.series[mode_key("gas")].pop(next(iter(self.series[mode_key("gas")])))
        self.assertEqual(self.hybrid_call()["status"], "source_history_required")

    def test_duplicate_review_not_independent(self):
        self.r[1]["effect"] = dict(self.r[0]["effect"])
        self.assertEqual(self.call()["status"], "nonindependent_history")

    def test_overlapping_reviews_not_independent(self):
        self.r[1]["effect"]["before_start"] = 900
        self.assertEqual(self.call()["status"], "nonindependent_history")

    def test_negative_headroom_uses_both_measurements(self):
        self.s[0]["value"] = .63
        self.assertEqual(self.call(source_min=9.2)["status"], "outside_limits")

    def test_wrong_signed_review(self):
        self.r[1]["effect"]["flow"] = dict(self.r[1]["effect"]["flow"], difference_lmin=.2)
        self.r[1]["effect"]["relative_response_c"] = .3
        self.assertEqual(self.call()["status"], "conflicting_history")


    def test_adaptive_direction_is_not_a_quantitative_trial(self):
        self.a["z"]["advice_basis"]="adaptive_relative"
        self.assertEqual(self.call()["status"],"advice_not_ready")
