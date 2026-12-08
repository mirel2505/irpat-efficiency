import unittest
from custom_components.irpat_efficiency.defrost import observed_binary,observe

class Guards(unittest.TestCase):
    def test_slow_binary_reports_still_observe_cycle(self):
        old=None;state=None;events=[]
        for t,raw,changed in [(100,"off",0),(130,"on",125),(160,"on",125),(190,"on",125),(220,"on",125),(250,"off",245)]:
            v,continuity=observed_binary(raw,changed,t,old)
            if continuity is None:state=None
            state,event=observe(state,{"timestamp":t,"active":v["active"]})
            old=v
            if event:events.append(event)
        self.assertEqual(len(events),1)
        self.assertEqual(events[0]["duration_s"],120)
        self.assertIsNone(events[0]["electric_kwh"])
    def test_unseen_round_trip_resets(self):
        a,_=observed_binary("off",0,100)
        b,continuity=observed_binary("off",125,130,a)
        self.assertIsNone(continuity)
        self.assertIsNotNone(b)
    def test_future_or_unavailable(self):
        self.assertEqual(observed_binary("on",120,100),(None,None))
        self.assertEqual(observed_binary("unavailable",0,100),(None,None))

    def test_slow_supply_pair_is_descriptive(self):
        from custom_components.irpat_efficiency.adaptive_evidence import summarize
        rows=[]
        for i in range(8):
            t=i*3600
            rows.append({"start":t,"epoch":"e","adaptive_reports":{
                "sources:s:target_supply_temperature":{"unit":"°C","entity_id":"sensor.target","points":{str(t):37}},
                "sources:s:supply_temperature":{"unit":"°C","entity_id":"sensor.actual","points":{str(t+60):35}}}})
        r=summarize(rows)["comparisons"][0]
        self.assertEqual(r["gap_c"],2)
        self.assertEqual(r["separation_s"],60)
    def test_environment_needs_comparable_observations(self):
        from custom_components.irpat_efficiency.dynamic_room import environment_associations
        self.assertEqual(environment_associations([(0,{"temperature_c":20}),(3600,{"temperature_c":21})]),[])
