import unittest
from custom_components.irpat_efficiency.thermal_response import observed_hour,response_summary

class ResponseTests(unittest.TestCase):
    def setUp(self):
        self.t={"rooms":[{"id":"r","name":"Room"}],"bindings":[{"room_id":"r","entity_id":"sensor.room"}],
            "sources":[{"id":"s","name":"HP","source_type":"heat_pump","zone_ids":["z"],
                        "mode_binding":{"mapping":{"heat":"heating","defrost":"defrost"}}}],
            "manifolds":[{"id":"m","zone_id":"z"}],"circuits":[{"room_id":"r","manifold_id":"m"}]}
    def rows(self,start=0,temp=21,mode="heating"):
        rows={}
        for stamp in range(start,start+3600,300):
            rows[str(stamp)]={"captured_at":stamp,"rooms":{"r":temp,"__outdoor__":0},
                "room_report_times":{"r":{"sensor.room":start}},
                "modes":{"s":{"status":"reported","mode":mode}},
                "telemetry":{"sources:s:"+k:{"status":"reported","timestamp":stamp,"unit":u,"value":v}
                    for k,u,v in (("supply_temperature","°C",35),("return_temperature","°C",30),("flow","m³/h",1.5 if mode=="heating" else 0))}}
        return rows
    def report(self,h,temp,mode="heating",epoch="a"):
        start=h*3600
        return {"start":start,"epoch":epoch,"thermal_observation":observed_hour(self.t,self.rows(start,temp,mode),start)}
    def test_synchronized_hydraulics(self):
        h=observed_hour(self.t,self.rows(),0)
        self.assertEqual(h["sources"]["s"]["matched_heating_slots"],12)
        self.assertEqual(h["rooms"]["r"]["status"],"observed_heating")
        self.assertEqual(h["rooms"]["r"]["hydraulics"]["delta_t_c"],5)
    def test_defrost_and_stale_sample_excluded(self):
        rows=self.rows()
        rows["600"]["modes"]["s"]["mode"]="defrost"
        h=observed_hour(self.t,rows,0)
        self.assertEqual(h["sources"]["s"]["regimes"]["defrost"],1)
        self.assertEqual(h["rooms"]["r"]["status"],"insufficient_evidence")
        rows=self.rows()
        rows["600"]["telemetry"]["sources:s:flow"]["timestamp"]=-1000
        self.assertEqual(observed_hour(self.t,rows,0)["rooms"]["r"]["status"],"insufficient_evidence")
    def test_unverified_defrost_mapping(self):
        self.t["sources"][0]["mode_binding"]={"mapping":{"heat":"heating"}}
        h=observed_hour(self.t,self.rows(),0)
        self.assertEqual(h["sources"]["s"]["regimes"]["heating_defrost_unverified"],12)
        self.assertEqual(h["rooms"]["r"]["status"],"insufficient_evidence")
    def test_no_new_room_report_no_learning(self):
        rows=self.rows(3600)
        for row in rows.values(): row["room_report_times"]["r"]["sensor.room"]=0
        self.assertEqual(observed_hour(self.t,rows,3600)["rooms"]["r"]["status"],"insufficient_evidence")
    def test_nonoverlap_and_cadence(self):
        s=response_summary([self.report(h,21+.1*h) for h in range(8)])
        self.assertEqual(s["room_responses"][0]["windows"],2)
        self.assertAlmostEqual(s["room_responses"][0]["median_rate_c_h"],.1)
        self.assertEqual(s["sensor_cadence"][0]["distinct_reports"],8)
        self.assertEqual(s["sensor_cadence"][0]["median_observed_gap_min"],60)
    def test_epochs_and_gaps_not_joined(self):
        self.assertEqual(response_summary([self.report(h,21,epoch="a" if h<2 else "b") for h in range(4)])["room_responses"],[])
        self.assertEqual(response_summary([self.report(h,21) for h in (0,1,3,4)])["room_responses"],[])
    def test_no_mixing_off_and_heating(self):
        self.assertEqual(response_summary([self.report(h,21,mode="off" if h<2 else "heating") for h in range(4)])["room_responses"],[])
    def test_logged_adjustment_breaks_window(self):
        rows=[self.report(h,21) for h in range(4)]
        rows[1]["hydraulics"]={"m":{"events":[{"phase":"adjustment"}]}}
        self.assertEqual(response_summary(rows)["room_responses"],[])
    def test_legacy_report_does_not_create_evidence(self):
        self.assertEqual(response_summary([{"start":0,"epoch":"a"}])["room_responses"],[])


    def test_capture_time_not_rounded_slot(self):
        rows=self.rows()
        for stamp,row in rows.items():
            row["captured_at"]=int(stamp)+15
            for reading in row["telemetry"].values():
                reading["timestamp"]=int(stamp)+10
        self.assertEqual(observed_hour(self.t,rows,0)["rooms"]["r"]["status"],"observed_heating")
        rows["600"]["captured_at"]=900
        self.assertEqual(observed_hour(self.t,rows,0)["rooms"]["r"]["status"],"insufficient_evidence")

    def test_repeated_exact_report_timestamp_not_counted_twice(self):
        first=self.report(0,21)
        rows=self.rows(3600)
        for row in rows.values(): row["room_report_times"]["r"]["sensor.room"]=0
        second={"start":3600,"epoch":"a","thermal_observation":observed_hour(self.t,rows,3600)}
        result=response_summary([first,second])
        self.assertEqual(result["sensor_cadence"][0]["distinct_reports"],1)
        self.assertEqual(result["room_responses"],[])
