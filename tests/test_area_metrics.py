import unittest
from custom_components.irpat_efficiency.area_metrics import source_area, overview

class AreaMetricsTests(unittest.TestCase):
    def setUp(self):
        self.t={"rooms":[{"id":"r","area_m2":20},{"id":"s","area_m2":30}],
                "manifolds":[{"id":"m","zone_id":"z"}],
                "circuits":[{"room_id":"r","manifold_id":"m"},{"room_id":"r","manifold_id":"m"},{"room_id":"s","manifold_id":"m"}],
                "sources":[{"id":"hp","zone_ids":["z"]},{"id":"gas","zone_ids":["z"]}]}
    def test_unique_rooms_and_hybrid(self):
        self.assertEqual(source_area(self.t,self.t["sources"][0]),50)
        r=overview(self.t,{"hp":{"daily":{"electric_kwh":10,"coverage":.5}}},{"sources":{"hp":{"thermal_measured_w":2000}}})
        self.assertEqual(r["hp"]["thermal_measured_w_m2"],40)
        self.assertEqual(r["hp"]["periods"]["daily"]["electric_kwh_m2"],.2)
        self.assertEqual(r["gas"]["area_m2"],50)
    def test_missing_area_or_mapping(self):
        self.t["rooms"][0]["area_m2"]=None
        self.assertIsNone(source_area(self.t,self.t["sources"][0]))
        self.t["rooms"][0]["area_m2"]=20
        self.t["circuits"].append({"room_id":None,"manifold_id":"m"})
        self.assertIsNone(source_area(self.t,self.t["sources"][0]))
    def test_shared_meter_not_normalized(self):
        r=overview(self.t,{"hp":{"daily":{"electric_kwh":10,"status":"shared_meter"}}},{})
        self.assertIsNone(r["hp"]["periods"]["daily"]["electric_kwh_m2"])
