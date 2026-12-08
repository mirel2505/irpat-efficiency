import unittest
from custom_components.irpat_efficiency.room_physics import configure_room,inventory,allocation,hourly_context,summarize,_predict
from datetime import datetime,timezone

class RoomPhysicsTests(unittest.TestCase):
    def setUp(self):
        self.t={"rooms":[{"id":"r","name":"Room","area_m2":20}],
                "zones":[{"id":"z","circuit_control":"manual"}],
                "sources":[{"id":"s","zone_ids":["z"]}],
                "manifolds":[{"id":"m","zone_id":"z"}],
                "circuits":[{"id":"c","room_id":"r","manifold_id":"m","length_m":100}]}
        self.p={"height_m":3,"heated_floor_m2":20,"screed_cm":6.2,"screed_density":2000,"screed_cp":840,"screed_lambda":1.4,
                "wall_mass_area_m2":20,"wall_external_area_m2":10,"wall_cm":35,"wall_density":1800,"wall_cp":880,"wall_lambda":.77,
                "wall_insulation_cm":5,"wall_insulation_lambda":.04,"finish_r_m2k_w":.1,
                "ceiling_area_m2":20,"ceiling_u":.3,"window_area_m2":2,"window_u":1.3,
                "ground_area_m2":20,"ground_u":.4,"ground_temperature_c":10,"air_changes_h":.5,"other_outdoor_h_w_k":0,
                "envelope_confirmed":True,"allocation_confirmed":True}
    def configured(self):
        return configure_room(self.t,"r",self.p)
    def test_inventory(self):
        t=self.configured();q=inventory(t,t["rooms"][0])
        self.assertAlmostEqual(q["capacity_wh_k"]["screed"],20*.062*2000*840/3600)
        self.assertAlmostEqual(q["capacity_wh_k"]["wall"],20*.35*1800*880/3600)
        self.assertAlmostEqual(q["capacity_wh_k"]["air"],60*1000/3600)
        self.assertEqual(q["ground_h_w_k"],8)
        self.assertTrue(q["complete_envelope"])
        self.assertEqual(q["pipe_length_m"],100)
        self.assertNotIn("room_physics",self.t["rooms"][0])
    def test_unknown_not_zero_and_validation(self):
        t=configure_room(self.t,"r",{"screed_cm":6.2})
        q=inventory(t,t["rooms"][0])
        self.assertIsNone(q["declared_storage_wh_k"])
        self.assertIsNone(q["outdoor_h_w_k"])
        for fields in ({"height_m":True},{"heated_floor_m2":21},{"wall_mass_area_m2":2,"wall_external_area_m2":3},{"unknown":1}):
            with self.assertRaises(ValueError):configure_room(self.t,"r",fields)
    def fixture(self):
        start=360000
        o={"rooms":{"r":{"status":"observed_heating","source_id":"s","temperature_c":20,"outdoor_c":0}},
           "sources":{"s":{"matched_heating_slots":12,"aligned_calculated_heat_w":1000,
              "hydraulics":{k:{"mean":v} for k,v in (("flow_m3h",.6),("delta_t_c",5),("supply_c",35),("return_c",30))}}}}
        h={"m":{"last_manual":{"complete":True,"phase":"observation","timestamp":datetime.fromtimestamp(start-3600,timezone.utc).isoformat(),"flows_lmin":{"c":10}},"events":[]}}
        return start,o,h
    def test_allocation_requires_coverage_and_matching_flow(self):
        t=self.configured();start,o,h=self.fixture()
        r=hourly_context(t,o,h,start)["r"]
        self.assertEqual(r["allocated_heat_w"],1000)
        self.assertGreater(r["declared_loss_w"],0)
        h["m"]["last_manual"]["flows_lmin"]["c"]=2
        self.assertIsNone(allocation(t,o,h,start,"s"))
    def test_stale_manual_or_events_rejected(self):
        t=self.configured();start,o,h=self.fixture()
        h["m"]["last_manual"]["timestamp"]=datetime.fromtimestamp(start-49*3600,timezone.utc).isoformat()
        self.assertIsNone(allocation(t,o,h,start,"s"))
        start,o,h=self.fixture();h["m"]["events"]=[{"phase":"adjustment"}]
        self.assertIsNone(allocation(t,o,h,start,"s"))
    def test_model_requires_data(self):
        t=self.configured();start,o,h=self.fixture();v=hourly_context(t,o,h,start)
        r=summarize([{"start":start,"epoch":"e","room_physics":v}],start+3600)[0]
        self.assertEqual(r["models"],[])
    def test_predict_physical_sign(self):
        t=self.configured();start,o,h=self.fixture();v=hourly_context(t,o,h,start)["r"]
        self.assertGreater(_predict({**v,"allocated_heat_w":5000},.2,1),0)
        self.assertLess(_predict({**v,"allocated_heat_w":0},.2,1),0)
    def test_legacy_reports_ignored(self):
        self.assertEqual(summarize([{"start":0,"epoch":"e"}],3600),[])
