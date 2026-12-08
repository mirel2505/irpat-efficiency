import unittest
from custom_components.irpat_efficiency.forecast_model import analyze,observations,solve

def row(i,temp):
    t=i*3600
    return {"start":t,"epoch":"e","rooms":{"r":{"name":"Room","heating":{"count":12,"mean":temp,"target_c":22}}},
            "thermal_observation":{"version":1,"rooms":{"r":{"report_times":{"sensor.r":{"reports":[t]}}}}},
            "weather_forecast":{"entity_id":"weather.test","issued_at":t+1,
                                "points":{str(t+h*3600):float(((i+h)*7)%11-5) for h in range(1,25)}}}

class ForecastTests(unittest.TestCase):
    def test_linear_solver(self):
        self.assertEqual(solve([[2,0],[0,4]],[6,8]),[3,2])
    def test_future_forecast_issue_rejected(self):
        r=[row(i,22) for i in range(30)]
        r[-1]["weather_forecast"]["issued_at"]=31*3600
        self.assertEqual(analyze(r,30*3600),[])
    def test_all_horizons_present_but_not_fake_prediction(self):
        r=analyze([row(i,22) for i in range(60)],60*3600)
        self.assertEqual(sorted(v["horizon_h"] for v in r),[1,3,6,12,24])
        self.assertTrue(all(v["status"]=="collecting" and "conditional_temperature_c" not in v for v in r))
    def test_missing_forecast_no_interpolation(self):
        r=[row(i,22) for i in range(60)]
        del r[-1]["weather_forecast"]["points"][str(61*3600)]
        self.assertEqual([v["horizon_h"] for v in analyze(r,60*3600)],[1])
    def test_repeated_room_report_not_new(self):
        r=row(1,22);r["thermal_observation"]["rooms"]["r"]["report_times"]["sensor.r"]["reports"]=[0]
        self.assertEqual(observations(r),{})
    def test_open_window_excluded(self):
        r=row(1,22);r["advanced_context"]={"r":{"window_open":{"open_observed":True}}}
        self.assertEqual(observations(r),{})
    def test_constant_room_never_claims_skill(self):
        r=analyze([row(i,22) for i in range(400)],400*3600)
        self.assertTrue(all("conditional_temperature_c" not in v for v in r))

    def test_learned_forecast_beats_baselines_on_synthetic_period(self):
        temps=[22.]
        for i in range(599):
            outside=float(((i+1)*7)%11-5)
            temps.append(temps[-1]+.12*(22+outside-temps[-1]))
        r=analyze([row(i,t) for i,t in enumerate(temps)],600*3600)
        m=next(v for v in r if v["horizon_h"]==1)
        self.assertEqual(m["status"],"holdout_passed")
        self.assertLess(m["test"]["mae_c"],m["test"]["persistence_mae_c"])
        self.assertLess(m["test"]["mae_c"],m["test"]["trend_mae_c"])
