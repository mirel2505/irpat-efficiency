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
