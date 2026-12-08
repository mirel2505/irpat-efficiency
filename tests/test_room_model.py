import unittest
from custom_components.irpat_efficiency.room_model import analyze

def series(n,epoch="e"):
    # Synthetic response to heat proxy from two hours earlier, not real equipment data.
    temps=[22.]
    flows=[1.+((i*37)%17)/20 for i in range(n)]
    for i in range(n-1):
        heat=flows[max(0,i-2)]*5
        temps.append(temps[-1]+.10*(heat-7))
    return [{"start":i*3600,"epoch":epoch,"thermal_observation":{"version":1,"daylight":"day" if i%24<12 else "night",
            "rooms":{"r":{"name":"Room","status":"observed_heating","source_id":"s",
                "temperature_c":temps[i],"outdoor_c":float((i*11)%23)/5,
                "hydraulics":{"flow_m3h":flows[i],"delta_t_c":5,"supply_c":35}}}}} for i in range(n)]

class RoomModelTests(unittest.TestCase):
    def test_candidate_lag_from_independent_holdout(self):
        r=analyze(series(300),300*3600)["models"][0]
        self.assertEqual(r["candidate_lag_h"],2)
        self.assertEqual(r["status"],"holdout_passed")
        self.assertLess(r["test"]["mae_c"],r["test"]["persistence_mae_c"])
        self.assertIn("conditional_next_hour",r)
    def test_no_forecast_with_short_history(self):
        r=analyze(series(60),60*3600)["models"][0]
        self.assertEqual(r["status"],"collecting")
        self.assertNotIn("conditional_next_hour",r)
    def test_no_stale_forecast(self):
        r=analyze(series(300),305*3600)["models"][0]
        self.assertNotIn("conditional_next_hour",r)
    def test_gaps_and_epochs_never_joined(self):
        r=series(30)
        for i,row in enumerate(r): row["epoch"]=str(i//3)
        self.assertEqual(analyze(r,30*3600)["models"],[])
    def test_suspect_room_breaks_window(self):
        r=series(20)
        for row in r[::5]:row["diagnostics"]={"z":{"sensor_quality":{"r":{}}}}
        self.assertEqual(analyze(r,20*3600)["models"],[])
    def test_daylight_is_not_solar_causality(self):
        r=series(120)
        for i,row in enumerate(r):
            room=row["thermal_observation"]["rooms"]["r"]
            room["temperature_c"]=22+(i%24)*.3 if i%24<12 else 22
            room["outdoor_c"]=0
            room["hydraulics"]["flow_m3h"]=1.5
            for rid in ("b","c"):
                row["thermal_observation"]["rooms"][rid]={**room,"name":rid,"temperature_c":22}
        result=analyze(r,120*3600)
        self.assertTrue(any(x["room_id"]=="r" and x["status"]=="daylight_association_only" for x in result["daylight_associations"]))
