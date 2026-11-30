import unittest
from custom_components.irpat_efficiency.hybrid_evidence import (
    isolation_samples, current_source, window_source, mode_key)


class HybridEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.t = {"sources": [{"id": s, "mode_binding": {"entity_id": "sensor.mode_"+s}}
                              for s in ("hp", "gas")]}
        self.m = {"hp": {"status": "reported", "mode": "heating"},
                  "gas": {"status": "reported", "mode": "off"}}
        self.f = [{"group": "sources", "owner_id": s, "role": "flow",
                   "entity_id": "sensor.flow_"+s, "unit": "m³/h", "status": "reported",
                   "timestamp": 1000, "value": v} for s,v in (("hp", .6), ("gas", 0))]

    def evidence(self):
        return isolation_samples(self.t, self.m, self.f, 1000)

    def test_exclusive(self):
        self.assertEqual(current_source(self.t, self.evidence()), "hp")

    def test_inactive_flow(self):
        self.f[1]["value"] = .01
        self.assertEqual(self.evidence(), {})

    def test_both_heating(self):
        self.m["gas"]["mode"] = "heating"
        self.f[1]["value"] = .3
        self.assertEqual(self.evidence(), {})

    def test_stale_or_shared(self):
        self.f[0]["timestamp"] = 699
        self.assertEqual(self.evidence(), {})
        self.f[0]["timestamp"] = 1000
        self.f[1]["entity_id"] = self.f[0]["entity_id"]
        self.assertEqual(self.evidence(), {})

    def test_missing_mode(self):
        self.m.pop("gas")
        self.assertEqual(self.evidence(), {})

    def test_window_rejects_gap_and_switch(self):
        series = {mode_key("hp"): {"0": 1, "300": 1}, mode_key("gas"): {"0": 0, "300": 0}}
        self.assertEqual(window_source(self.t, series, 0, 600), "hp")
        series[mode_key("hp")]["300"] = 0
        series[mode_key("gas")]["300"] = 1
        self.assertIsNone(window_source(self.t, series, 0, 600))
        series[mode_key("gas")].pop("300")
        self.assertIsNone(window_source(self.t, series, 0, 600))
