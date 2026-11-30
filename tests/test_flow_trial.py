import unittest
from datetime import datetime, timezone
from custom_components.irpat_efficiency.flow_trial import trial_candidate


class FlowTrialTests(unittest.TestCase):
    def setUp(self):
        self.t = {"sources": [{"id": "s", "zone_ids": ["z"], "source_type": "heat_pump"}],
                  "zones": [{"id": "z"}], "manifolds": [{"id": "m", "zone_id": "z"}],
                  "circuits": [{"id": c, "manifold_id": "m"} for c in ("a", "b")]}
        self.a = {"z": {"status": "review_conditions", "outdoor_means_c": [5, 5],
                        "rooms": {"r": {"direction": "decrease", "mean_error_c": 1.3,
                                        "circuits": [{"id": "a"}]}},
                        "adjustment_effect": {"status": "observed_effect", "outcome": "improved",
                                              "saved_review": {"decision": "keep"}}}}
        self.now = 10000
        self.j = [{"id": "latest", "phase": "observation", "manifold_id": "m",
                   "timestamp": datetime.fromtimestamp(self.now-60, timezone.utc).isoformat(),
                   "flows_lmin": {"a": 2., "b": 8.}, "manifold_total_lmin": 10.}]
        self.s = [{"group": "sources", "owner_id": "s", "role": "flow", "unit": "m³/h",
                   "value": .6, "status": "reported", "timestamp": self.now-30}]
        effect = {"flow_direction": "decrease", "outdoor_after_c": 5, "outcome": "improved",
                  "flow": {"before_lmin": 2.1, "difference_lmin": -.2},
                  "normalized_changes": {"a": {"before_lmin": 2.1}, "b": {"before_lmin": 7.9}},
                  "relative_response_c": -.3}
        self.r = [{"epoch": 0, "circuit_id": "a", "manual_review": True, "decision": "keep",
                   "effect": dict(effect, snapshot_id=i)} for i in ("old1", "old2")]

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
