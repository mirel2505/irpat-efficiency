import unittest
from datetime import datetime,timezone
from custom_components.irpat_efficiency.adaptive_evidence import cadence,hourly_reports,flow_distribution,summarize

class AdaptiveTests(unittest.TestCase):
    def test_hourly_sensor_adapts_without_counting_duplicates(self):
        r=cadence([3600*i for i in range(8)]*12)
        self.assertEqual(r["distinct_reports"],8)
        self.assertEqual(r["median_gap_s"],3600)
        self.assertEqual(r["review_age_s"],5400)
        self.assertEqual(cadence([0,3600])["review_age_s"],900)
    def test_report_dedup_and_no_future(self):
        rows={str(t):{"captured_at":t+1,"slow_telemetry":{"x":{"status":"reported","timestamp":0,"value":35,"unit":"°C","entity_id":"sensor.t"}}} for t in range(0,3600,300)}
        rows["300"]["slow_telemetry"]["x"]["timestamp"]=600
        q=hourly_reports(rows,0)["x"]
        self.assertEqual(q["points"],{"0":35})
    def fixture(self):
        start=40*86400
        t={"sources":[{"id":"s","zone_ids":["z"]}],"zones":[{"id":"z","circuit_control":"manual"}],
           "manifolds":[{"id":"m","zone_id":"z"}],"circuits":[{"id":"c","room_id":"r","manifold_id":"m"},{"id":"d","room_id":"q","manifold_id":"m"}]}
        o={"sources":{"s":{"matched_heating_slots":12,"hydraulics":{"flow_m3h":{"mean":.6}}}},
           "rooms":{rid:{"status":"observed_heating","source_id":"s"} for rid in ("r","q")}}
        journal=[{"manifold_id":"m","timestamp":datetime.fromtimestamp(start-i*86400,timezone.utc).isoformat(),"phase":"observation","source_total_m3h":.6,"flows_lmin":{"c":4,"d":6}} for i in (5,3)]
        return start,t,o,journal
    def test_distribution_from_old_comparable_observations(self):
        start,t,o,j=self.fixture()
        r=flow_distribution(t,j,o,start)["s"]
        self.assertAlmostEqual(r["rooms"]["r"]["estimated_lmin"],4)
        self.assertEqual(r["profiles"],2)
        self.assertEqual(r["age_h"],72)
    def test_adjustment_invalidates(self):
        start,t,o,j=self.fixture()
        j.append({**j[-1],"phase":"adjustment","timestamp":datetime.fromtimestamp(start-3600,timezone.utc).isoformat()})
        self.assertEqual(flow_distribution(t,j,o,start),{})
    def test_unknown_isolation_blocks(self):
        start,t,o,j=self.fixture()
        o["rooms"]["r"]["status"]="insufficient_evidence"
        self.assertEqual(flow_distribution(t,j,o,start),{})
    def test_old_legacy_report_no_evidence(self):
        self.assertEqual(summarize([{"start":0,"epoch":"e"}])["cadence"],[])
