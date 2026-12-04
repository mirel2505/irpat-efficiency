"""Adaptive comparison and conservative advice guard regression."""
import unittest
from datetime import datetime, timezone

from custom_components.irpat_efficiency.adjustment_effect import latest_effect, apply_effect_guard
from custom_components.irpat_efficiency.journal import make_snapshot
from test_balance_advice import setup

DAY = 86400


class AdjustmentEffectTests(unittest.TestCase):
    def setUp(self):
        self.t, self.z, (self.a, self.b) = setup()
        self.mid = self.t["manifolds"][0]["id"]
        self.ca, self.cb = [c["id"] for c in self.t["circuits"]]
        self.at = 2*DAY
        self.now = 6*DAY
        stamp = datetime.fromtimestamp(self.at, timezone.utc)
        self.before = make_snapshot(self.t, self.mid, {self.ca: 1.2, self.cb: .8},
                                    phase="before", now=stamp)
        self.after = make_snapshot(self.t, self.mid, {self.ca: .8, self.cb: 1.2},
                                   phase="after", previous=self.before,
                                   adjusted_circuit_ids=[self.ca], now=stamp)
        self.data = {self.a: {}, self.b: {}, "__outdoor__": {}}
        for s in range(DAY, self.now, 300):
            self.data[self.a][str(s)] = 23 if s < self.at else 22.4
            self.data[self.b][str(s)] = 22
            self.data["__outdoor__"][str(s)] = 5

    def effect(self, journal=None, now=None, since=0):
        return latest_effect(self.t, self.data, self.now if now is None else now,
                             [self.before, self.after] if journal is None else journal,
                             since, self.z, {self.a: {}, self.b: {}})

    def test_observed_improvement_and_indirect_flow(self):
        r = self.effect()
        self.assertEqual(r["status"], "observed_effect")
        self.assertEqual(r["outcome"], "improved")
        self.assertAlmostEqual(r["flow"]["difference_lmin"], -.4)
        self.assertAlmostEqual(r["normalized_changes"][self.cb]["difference_lmin"], .4)
        self.assertAlmostEqual(r["relative_response_c"], -.6)

    def test_relative_improvement_even_when_absolute_error_increases(self):
        for k in self.data[self.a]:
            self.data[self.a][k]=21 if int(k)<self.at else 20.4
            self.data[self.b][k]=20
        r=self.effect()
        self.assertEqual(r["outcome"],"improved")
        self.assertGreater(abs(r["after_error_c"]),abs(r["before_error_c"]))
        self.assertLess(abs(r["after_relative_error_c"]),abs(r["before_relative_error_c"]))

    def test_wait_for_effect(self):
        self.assertEqual(self.effect(now=4*DAY)["status"], "awaiting_effect")

    def test_new_configuration(self):
        self.assertEqual(self.effect(since=DAY+1)["status"], "configuration_or_history_changed")

    def test_missing_samples(self):
        self.data[self.b] = {}
        self.assertEqual(self.effect()["status"], "insufficient_effect_history")

    def test_weather_change(self):
        for k in self.data["__outdoor__"]:
            if int(k) > self.at:
                self.data["__outdoor__"][k] = 9
        self.assertEqual(self.effect()["status"], "effect_weather_not_comparable")

    def test_similar_average_different_weather_shape(self):
        for k in self.data["__outdoor__"]:
            if int(k) >= 4*DAY+300:
                self.data["__outdoor__"][k] = 9 if (int(k)-4*DAY-300) % DAY < DAY/2 else 1
        self.assertEqual(self.effect()["status"], "effect_weather_not_comparable")

    def test_other_intervention(self):
        old = dict(self.before, id="old", timestamp=datetime.fromtimestamp(
            self.at-3600, timezone.utc).isoformat())
        self.assertEqual(self.effect([old, self.before, self.after])["status"],
                         "overlapping_adjustments")

    def test_partial_flows(self):
        self.after["flows_lmin"].pop(self.cb)
        self.assertEqual(self.effect()["status"], "incomplete_flows")

    def test_ambiguous_circuits(self):
        self.after["adjusted_circuit_ids"] = [self.ca, self.cb]
        self.assertEqual(self.effect()["status"], "multiple_or_unknown_circuits")

    def test_worsening_blocks_repeat(self):
        for k in self.data[self.a]:
            if int(k) > self.at:
                self.data[self.a][k] = 23.6
        effect = self.effect()
        self.assertEqual(effect["outcome"], "worsened")
        row = {"rooms": {self.a: {"direction": "decrease"}}}
        apply_effect_guard(row, effect)
        self.assertEqual(row["rooms"][self.a]["direction"], "observe")

    def test_improved_allows_same_direction_not_reversal(self):
        effect = self.effect()
        row = {"rooms": {self.a: {"direction": "decrease"}}}
        apply_effect_guard(row, effect)
        self.assertEqual(row["rooms"][self.a]["direction"], "observe")
        effect["saved_review"] = {"decision": "keep"}
        for direction, expected in (("decrease", "decrease"), ("increase", "observe")):
            row = {"rooms": {self.a: {"direction": direction}}}
            apply_effect_guard(row, effect)
            self.assertEqual(row["rooms"][self.a]["direction"], expected)

    def test_hybrid_source_history(self):
        from custom_components.irpat_efficiency.hybrid_evidence import mode_key
        self.t["sources"] = [{"id": "hp", "zone_ids": [self.z]},
                             {"id": "gas", "zone_ids": [self.z]}]
        for sid, v in (("hp", 1), ("gas", 0)):
            self.data[mode_key(sid)] = {str(k): v for k in range(DAY, self.now, 300)}
        result = self.effect()
        self.assertEqual(result["status"], "observed_effect")
        self.assertEqual(result["source_id"], "hp")
        self.data[mode_key("gas")][str(3*DAY)] = 1
        self.assertEqual(self.effect()["status"], "hybrid_source_not_comparable")

    def test_pending_effect_blocks_other_rooms(self):
        effect = self.effect(now=4*DAY)
        row = {"rooms": {self.a: {"direction":"decrease"}, self.b: {"direction":"increase"}}}
        apply_effect_guard(row,effect)
        self.assertEqual({r["direction"] for r in row["rooms"].values()}, {"observe"})

    def test_ambiguous_pending_blocks_entire_zone(self):
        self.after["adjusted_circuit_ids"] = [self.ca,self.cb]
        effect = self.effect(now=4*DAY)
        row = {"rooms": {self.a: {"direction":"decrease"}, self.b: {"direction":"increase"}}}
        apply_effect_guard(row,effect)
        self.assertEqual({r["direction"] for r in row["rooms"].values()}, {"observe"})
