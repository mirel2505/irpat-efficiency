import unittest
from custom_components.irpat_efficiency.source_optimization import summarize,served_rooms

class SourceOptimizationTests(unittest.TestCase):
    def test_persistent_deficit_and_frequency_evidence(self):
        rows=[{"start":i*3600,"epoch":"e","source_optimization":{"s":{"name":"HP","regimes":{"heating":12},"target_gap_c":3,"frequency_gap_hz":8}}} for i in range(3)]
        r=summarize(rows)[0]
        self.assertIn("persistent_supply_deficit",r["findings"])
        self.assertIn("requested_frequency_not_reached",r["findings"])
        self.assertEqual(r["mean_gap_c"],3)
    def test_gap_or_defrost_blocks(self):
        rows=[{"start":i*3600,"epoch":"e","source_optimization":{"s":{"name":"HP","regimes":{"heating":12},"target_gap_c":3}}} for i in (0,1,3)]
        self.assertEqual(summarize(rows)[0]["findings"],[])
        rows[-1]["start"]=7200;rows[-1]["source_optimization"]["s"]["regimes"]={"heating":11,"defrost":1}
        self.assertEqual(summarize(rows)[0]["findings"],[])
    def test_curve_is_only_balanced_reference(self):
        rows=[{"start":(d*24+i)*3600,"epoch":"e","source_optimization":{"s":{"name":"HP","outdoor_c":d*3,"curve_fit_errors":{str(n):float(n-3) for n in range(1,9)}}}} for d in range(3) for i in range(8)]
        r=summarize(rows)[0]["curve_reference"]
        self.assertEqual(r["closest_reference"]["curve"],3)
        self.assertEqual(r["hours"],24)
    def test_thermal_and_economic_crossing_brackets(self):
        grid={"currency":"RON","rows":[{"outdoor_c":t,"margin_kw":v,"hp_cost":c,"fuel_costs":[{"source_id":"b","name":"Boiler","per_kwh":.5}]} for t,v,c in [(-10,-2,.7),(-5,1,.4),(5,3,.3)]]}
        r=summarize([{"start":0,"epoch":"e","source_optimization":{"s":{"name":"HP","hybrid_scenario":grid}}}])[0]["hybrid_scenario"]
        self.assertEqual(r["thermal_crossing_bands_c"],[[-10,-5]])
        self.assertEqual(r["economic_crossings"][0]["crossing_bands_c"],[[-10,-5]])
    def test_incomplete_room_mapping(self):
        t={"manifolds":[{"id":"m","zone_id":"z"}],"circuits":[{"manifold_id":"m","room_id":"r"}],"rooms":[{"id":"r"}]}
        self.assertEqual(served_rooms(t,{"zone_ids":["z"]}),[])
