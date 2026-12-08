import unittest
from custom_components.irpat_efficiency.intelligence import make_report,summary,append_report

class IntelligenceTests(unittest.TestCase):
    def test_partial_hour_and_relative_flow_provenance(self):
        t={"rooms":[{"id":"r","name":"Room","heating_target_c":22}],
           "sources":[],"manifolds":[{"id":"m","name":"M"}],
           "circuits":[{"id":"c","manifold_id":"m"}]}
        rows={"0":{"rooms":{"r":21.7},"telemetry":{},"modes":{},"metrics":{}},
              "300":{"rooms":{"r":22.4},"telemetry":{},"modes":{},"metrics":{}}}
        journal=[{"id":"a","timestamp":"1970-01-01T00:01:00+00:00","phase":"observation","manifold_id":"m","flows_lmin":{"c":1}}]
        r=make_report(t,"epoch",0,rows,journal,{})
        self.assertEqual(r["rooms"]["r"]["heating"]["within"],1)
        self.assertEqual(r["sample_count"],2)
        self.assertEqual(r["hydraulics"]["m"]["last_manual"]["flows_lmin"],{"c":1})
        s=summary([r],3600)["24h"]
        self.assertEqual(s["hours"],1)
        self.assertEqual(s["rooms"][0]["within_fraction"],.5)
        self.assertAlmostEqual(s["rooms"][0]["coverage"],2/12)
        self.assertEqual(append_report([r],r),[r])
    def test_repeated_recommendation_is_aggregated_and_epochs_separate(self):
        t={"rooms":[{"id":"r","name":"Room","heating_target_c":22}]}
        advice={"z":{"name":"Z","status":"review_conditions","rooms":{"r":{"direction":"increase"}}}}
        a=make_report(t,"a",0,{},[],advice)
        b=make_report(t,"a",3600,{},[],advice)
        c=make_report(t,"b",7200,{},[],advice)
        s=summary([a,b,c],10800)["all"]
        self.assertEqual(len(s["recommendations"]),2)
        self.assertEqual(s["recommendations"][0]["hours"],2)
        self.assertEqual(s["hours"],3)


    def test_diagnostics_saved_without_creating_recommendations(self):
        t={"rooms":[{"id":"r","name":"Room","heating_target_c":22}]}
        advice={"z":{"name":"Z","status":"weather_not_comparable","rooms":{},
            "weather_diagnostics":{"daily_difference_c":4.1},
            "relative_observations":{"r":{"median_relative_error_c":-1.0}},
            "sensor_quality":{"r":{"flags":["isolated_spike"]}}}}
        r=make_report(t,"a",0,{},[],advice)
        self.assertEqual(r["diagnostics"]["z"]["weather_diagnostics"],advice["z"]["weather_diagnostics"])
        self.assertEqual(r["diagnostics"]["z"]["sensor_quality"],advice["z"]["sensor_quality"])
        self.assertEqual(summary([r],3600)["24h"]["recommendations"],[])


    def test_adaptive_and_standard_recommendations_are_separate(self):
        t={"rooms":[{"id":"r","name":"Room","heating_target_c":22}]}
        advice={"z":{"name":"Z","status":"review_conditions","rooms":{"r":{"direction":"increase"}}}}
        a=make_report(t,"a",0,{},[],advice)
        advice["z"]["advice_basis"]="adaptive_relative"
        b=make_report(t,"a",3600,{},[],advice)
        records=summary([a,b],7200)["24h"]["recommendations"]
        self.assertEqual({x["basis"] for x in records},{"standard","adaptive_relative"})

    def test_full_retention_summary_eight_rooms(self):
        import time
        t={"rooms":[{"id":str(i),"name":"Room "+str(i),"heating_target_c":22} for i in range(8)]}
        rows=[make_report(t,"e",i*3600,{},[],{}) for i in range(2160)]
        before=time.perf_counter()
        q=summary(rows,2160*3600)
        print("Synthetic 90-day summary (8 rooms, empty observations): %.3fs"%(time.perf_counter()-before))
        self.assertEqual(q["all"]["hours"],2160)
        self.assertEqual(q["30d"]["hours"],720)
        self.assertEqual(len(q["all"]["rooms"]),16)
