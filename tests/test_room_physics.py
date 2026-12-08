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

    def model_series(self,n=300):
        t=self.configured()
        start,o,h=self.fixture()
        v=hourly_context(t,o,h,start)["r"]
        inv=v["inventory"]
        temp=21.
        out=[]
        for i in range(n):
            outside=float((i*7)%11)-5
            loss=inv["outdoor_h_w_k"]*(temp-outside)+inv["ground_h_w_k"]*(temp-inv["ground_temperature_c"])
            # Periodic balanced net heat, exact synthetic one-node dynamics.
            heat=loss+((i%5)-2)*180
            x={**v,"temperature_c":temp,"outdoor_c":outside,"declared_loss_w":loss,"allocated_heat_w":heat,"snapshot_at":start+(i//48)*48*3600-3600}
            out.append({"start":start+i*3600,"epoch":"e","room_physics":{"r":x}})
            temp+=_predict(x,.2,1)
        return out,start+n*3600
    def test_independent_physical_model(self):
        rows,now=self.model_series()
        m=summarize(rows,now)[0]["models"][0]
        self.assertEqual(m["status"],"holdout_passed")
        self.assertAlmostEqual(m["test_mae_c"],0,places=7)
        self.assertEqual(m["effective_storage_fraction_candidate"],.2)
        self.assertEqual(m["loss_multiplier_candidate"],1)
        self.assertGreater(m["calibrated_reference"]["effective_storage_wh_k"],0)
        self.assertGreater(m["calibrated_reference"]["apparent_model_time_h"],0)
    def test_suspect_latest_never_forecast(self):
        rows,now=self.model_series()
        rows[-1]["diagnostics"]={"z":{"sensor_quality":{"r":{}}}}
        r=summarize(rows,now)[0]
        self.assertEqual(r["last_observation"]["status"],"excluded_quality_or_change")
        self.assertNotIn("allocated_heat_w",r["last_observation"])
        self.assertNotIn("conditional_next_hour_c",r["models"][0])
    def test_natural_decay_not_a_physical_constant(self):
        t=self.configured();start,o,h=self.fixture()
        o["rooms"]["r"].update(status="observed_off",source_id=None)
        rows=[]
        for i in range(14):
            o["rooms"]["r"]["temperature_c"]=22-i*.1
            rows.append({"start":start+i*3600,"epoch":"e","room_physics":hourly_context(t,o,h,start+i*3600)})
        result=summarize(rows,start+14*3600)[0]["natural_decay"]
        self.assertEqual(result["basis"],"observed_after_six_hours_off_not_physical_tau")
        self.assertEqual(result["count"],8)

    def test_layer_resistance_no_ground_u_inference(self):
        p={**self.p,"ceiling_insulation_cm":10,"ceiling_insulation_lambda":.04,"ceiling_other_r_m2k_w":.2,
           "floor_insulation_cm":5,"floor_insulation_lambda":.035,"finish_cm":1,"finish_lambda":.2}
        p.pop("ceiling_u");p.pop("ground_u");p.pop("finish_r_m2k_w")
        t=configure_room(self.t,"r",p);q=inventory(t,t["rooms"][0])
        self.assertAlmostEqual(q["ceiling_u"],1/2.7)
        self.assertAlmostEqual(q["floor_insulation_r_m2k_w"],.05/.035)
        self.assertAlmostEqual(q["finish_r_m2k_w"],.05)
        self.assertGreater(q["screed_diffusion_scale_h"],0)
        self.assertIsNone(q["ground_h_w_k"])
        self.assertFalse(q["complete_envelope"])
