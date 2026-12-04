import unittest
from custom_components.irpat_efficiency.advice_persistence import blocks, directional_evidence, common_persistent, comparable_weather
from custom_components.irpat_efficiency.balance_advice import recommendations
from custom_components.irpat_efficiency.topology import add_item,empty_topology

class PersistenceTests(unittest.TestCase):
    def setUp(self):
        t,f=add_item(empty_topology(),"floors","Ground")
        t,z=add_item(t,"zones","Heating",operating_mode="weather",circuit_control="manual")
        t,m=add_item(t,"manifolds","Main",floor_id=f,zone_id=z)
        ids=[]
        for i in range(2):
            t,r=add_item(t,"rooms",str(i),floor_id=f,heating_target_c=22)
            t,_=add_item(t,"bindings",str(i),room_id=r,entity_id="sensor.r"+str(i))
            t,_=add_item(t,"circuits",str(i),room_id=r,manifold_id=m,position=i+1)
            ids.append(r)
        t["outdoor_entity_id"]="sensor.outside"
        self.t,self.z,self.a,self.b=t,z,*ids
        self.slots=list(range(0,172800,300))
    def data(self,a,b,out=lambda s:5):
        return {key:{str(s):fn(s) for s in self.slots} for key,fn in ((self.a,a),(self.b,b),("__outdoor__",out))}
    def advice(self,data):
        return recommendations(self.t,data,172800,[],0)[self.z]
    def test_persistent_distribution(self):
        r=self.advice(self.data(lambda s:23,lambda s:21))
        self.assertEqual(r["rooms"][self.a]["direction"],"decrease")
        self.assertEqual(r["rooms"][self.a]["supporting_blocks_per_day"],[4,4])
    def test_daily_average_masks_reversal(self):
        d=self.data(lambda s:24 if s%86400<64800 else 21,lambda s:22)
        r=self.advice(d)
        self.assertEqual(r["rooms"][self.a]["direction"],"observe")
        self.assertTrue(r["rooms"][self.a]["persistence_guard"])
    def test_daily_coverage_masks_missing_block(self):
        d=self.data(lambda s:23,lambda s:21)
        for s in range(0,2400,300):
            del d[self.a][str(s)]
        self.assertEqual(self.advice(d)["status"],"insufficient_block_data")
    def test_weather_mean_masks_profile_change(self):
        d=self.data(lambda s:23,lambda s:21,lambda s: 2 if (s//21600)%2==(s//86400) else 8)
        self.assertEqual(self.advice(d)["status"],"weather_not_comparable")
    def test_uniform_cold_curve_and_transient_common(self):
        r=self.advice(self.data(lambda s:21,lambda s:21))
        self.assertEqual(r["common_supply_direction"],"raise")
        self.assertTrue(all(x["direction"]=="observe" for x in r["rooms"].values()))
        r=self.advice(self.data(lambda s:20 if s%86400<64800 else 23,lambda s:20 if s%86400<64800 else 23))
        self.assertEqual(r["curve_gate"],"common_not_persistent")
        self.assertNotIn("common_direction",r)
    def test_relative_even_when_all_below_or_above_target(self):
        for a,b in ((21,19),(25,23)):
            r=self.advice(self.data(lambda s:a,lambda s:b))
            self.assertEqual(r["rooms"][self.a]["direction"],"decrease")
            self.assertEqual(r["rooms"][self.b]["direction"],"increase")
            self.assertNotIn("common_direction",r)
    def test_supply_after_only_24_hours(self):
        d=self.data(lambda s:21,lambda s:21)
        d={k:{s:v for s,v in x.items() if int(s)>=86400} for k,x in d.items()}
        r=recommendations(self.t,d,172800,[],86400)[self.z]
        self.assertEqual(r["common_supply_direction"],"raise")
        self.assertEqual(r["balance_hours"],24)
        self.assertEqual(r["hours"],24)
    def test_three_blocks_and_neutral(self):
        d=self.data(lambda s:23 if s%86400<64800 else 22,lambda s:21 if s%86400<64800 else 22)
        r=self.advice(d)
        self.assertEqual(r["rooms"][self.a]["direction"],"decrease")
        self.assertEqual(r["rooms"][self.a]["supporting_blocks_per_day"],[3,3])

    def test_daily_weather_gate_explained_without_recommendation(self):
        r=self.advice(self.data(lambda s:23,lambda s:21,lambda s:-5 if s<86400 else 0))
        self.assertEqual(r["status"],"weather_not_comparable")
        w=r["weather_diagnostics"]
        self.assertEqual(w["daily_difference_c"],5)
        self.assertEqual(w["max_change_c"],2)
        self.assertEqual(w["reasons"],["daily_weather_change","block_weather_change"])
        self.assertEqual(len(w["block_pairs"]),4)
        self.assertEqual(r["relative_observations"][self.a]["status"],"persistently_above")
        self.assertEqual(r["relative_observations"][self.b]["median_relative_error_c"],-1)
        self.assertEqual(r["rooms"],{})
        self.assertNotIn("common_direction",r)

    def test_block_gate_explained_separately(self):
        r=self.advice(self.data(lambda s:23,lambda s:21,lambda s:2 if (s//21600)%2==(s//86400) else 8))
        w=r["weather_diagnostics"]
        self.assertEqual(w["daily_difference_c"],0)
        self.assertEqual(w["reasons"],["block_weather_change"])
        self.assertTrue(all(x["exceeds_limit"] for x in w["block_pairs"]))
        self.assertEqual(r["rooms"],{})

    def test_low_load_and_incomplete_blocks_explained(self):
        d=self.data(lambda s:23,lambda s:21,lambda s:19)
        for s in range(0,2400,300):
            del d[self.a][str(s)]
        r=self.advice(d)
        self.assertEqual(r["status"],"weather_not_comparable")
        self.assertEqual(r["weather_diagnostics"]["reasons"],["low_heating_load"])
        self.assertFalse(r["weather_diagnostics"]["blocks_complete"])
        self.assertEqual(r["relative_observations"],{})

    def test_relative_observation_rejects_reversals(self):
        r=self.advice(self.data(lambda s:24 if s%86400<64800 else 20,lambda s:22+(s%21600)/216000,lambda s:-5 if s<86400 else 0))
        self.assertEqual(r["relative_observations"][self.a]["status"],"not_persistent")
        self.assertEqual(r["rooms"],{})

    def test_exact_weather_threshold_remains_eligible(self):
        r=self.advice(self.data(lambda s:23,lambda s:21,lambda s:0 if s<86400 else 2))
        self.assertEqual(r["status"],"review_conditions")
        self.assertEqual(r["weather_diagnostics"]["reasons"],[])
        self.assertEqual(r["rooms"][self.a]["direction"],"decrease")


    def test_adaptive_known_weather_source(self):
        self.t,_=add_item(self.t,"sources","Heat pump",source_type="heat_pump",zone_ids=[self.z])
        d=self.data(lambda s:23+(s//86400)*.8,lambda s:21+(s//86400)*.8,lambda s:-5 if s<86400 else 0)
        r=self.advice(d)
        self.assertEqual(r["advice_basis"],"adaptive_relative")
        self.assertEqual(r["rooms"][self.a]["direction"],"decrease")
        self.assertEqual(r["rooms"][self.b]["direction"],"increase")
        self.assertNotIn("common_direction",r)
        self.assertNotIn("learning",r["rooms"][self.a])

    def test_adaptive_refuses_unstable_residual_and_large_weather_change(self):
        self.t,_=add_item(self.t,"sources","Heat pump",source_type="heat_pump",zone_ids=[self.z])
        d=self.data(lambda s:23 if s<86400 else 24,lambda s:21 if s<86400 else 20,lambda s:-5 if s<86400 else 0)
        self.assertEqual(self.advice(d)["status"],"weather_not_comparable")
        d=self.data(lambda s:23,lambda s:21,lambda s:-7 if s<86400 else 0)
        self.assertEqual(self.advice(d)["status"],"weather_not_comparable")

    def test_adaptive_refuses_unproven_hybrid(self):
        for kind in ("heat_pump","gas"):
            self.t,_=add_item(self.t,"sources",kind,source_type=kind,zone_ids=[self.z])
        r=self.advice(self.data(lambda s:23,lambda s:21,lambda s:-5 if s<86400 else 0))
        self.assertEqual(r["status"],"weather_not_comparable")
        self.assertEqual(r["adaptive_review"]["reason"],"source_or_mode_unconfirmed")

    def test_spike_blocks_advice_without_rewriting_history(self):
        d=self.data(lambda s:23,lambda s:21)
        d[self.a]["600"]=0
        r=self.advice(d)
        self.assertEqual(r["status"],"sensor_quality_review")
        self.assertEqual(r["sensor_quality"][self.a]["flags"],["isolated_spike"])
        self.assertEqual(r["rooms"],{})
        self.assertEqual(d[self.a]["600"],0)


    def test_adaptive_requires_unchanged_isolated_source(self):
        from custom_components.irpat_efficiency.hybrid_evidence import mode_key
        self.t,hp=add_item(self.t,"sources","Heat pump",source_type="heat_pump",zone_ids=[self.z])
        self.t,gas=add_item(self.t,"sources","Gas",source_type="gas",zone_ids=[self.z])
        d=self.data(lambda s:23+(s//86400)*.8,lambda s:21+(s//86400)*.8,lambda s:-5 if s<86400 else 0)
        d[mode_key(hp)]={str(s):1 for s in self.slots}
        d[mode_key(gas)]={str(s):0 for s in self.slots}
        self.assertEqual(self.advice(d)["advice_basis"],"adaptive_relative")
        d[mode_key(hp)]["86400"]=0
        d[mode_key(gas)]["86400"]=1
        self.assertEqual(self.advice(d)["status"],"weather_not_comparable")

    def test_adaptive_rejects_low_load_even_with_known_source(self):
        self.t,_=add_item(self.t,"sources","Heat pump",source_type="heat_pump",zone_ids=[self.z])
        r=self.advice(self.data(lambda s:23,lambda s:21,lambda s:15 if s<86400 else 20))
        self.assertEqual(r["status"],"weather_not_comparable")
        self.assertIn("low_heating_load",r["weather_diagnostics"]["reasons"])
