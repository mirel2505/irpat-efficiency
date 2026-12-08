import unittest
from custom_components.irpat_efficiency.dynamic_room import network,step,simulate_hour,series_conductance,neighbors,summarize

class DynamicTests(unittest.TestCase):
    def setUp(self):
        self.inv={"complete_envelope":True,"capacity_wh_k":{"air":15,"screed":700,"wall":1800},
                  "conductance_w_k":{"wall":20},"ground_h_w_k":10,"outdoor_h_w_k":35}
        self.p={"slab_air_h_w_k":80,"wall_air_h_w_k":60,"slab_capacity_fraction":.6,"wall_capacity_fraction":.4,"solar_to_slab_fraction":.5}
        self.net=network(self.inv,self.p)
        self.inputs={"outdoor_c":22,"ground_c":22,"heat_w":0,"internal_w":0,"solar_w":0,"neighbors":[]}
    def test_equilibrium_conserved(self):
        q=simulate_hour(self.net,[22,22,22],self.inputs)
        for v in q:self.assertAlmostEqual(v,22)
    def test_heat_enters_slab_first(self):
        q=step(self.net,[22,22,22],{**self.inputs,"heat_w":1000})
        self.assertGreater(q[1],q[0])
        self.assertGreater(q[0],22)
    def test_neighbor_transfer_and_gain(self):
        q=step(self.net,[22,22,22],{**self.inputs,"neighbors":[[20,25]]})
        self.assertGreater(q[0],22)
        q=step(self.net,[22,22,22],{**self.inputs,"solar_w":500})
        self.assertGreater(q[0],22)
    def test_invalid_series_conductance(self):
        self.assertIsNone(series_conductance(20,10))
        self.assertIsNone(network(self.inv,{**self.p,"wall_air_h_w_k":20}))
    def test_links_symmetric(self):
        t={"rooms":[{"id":"a","advanced_context":{"neighbors":{"b":15}}},{"id":"b"}]}
        self.assertEqual(neighbors(t,"b"),{"a":15})
        self.assertEqual(neighbors(t,"a"),{"b":15})
    def test_no_model_from_missing_history(self):
        rows=[{"start":0,"epoch":"e","dynamic_rooms":{"r":{"name":"Room","status":"insufficient_evidence"}}}]
        q=summarize(rows,3600)[0]
        self.assertEqual(q["status"],"collecting")
        self.assertNotIn("next_hour",q)

    def test_declared_network_validated_on_synthetic_holdout(self):
        states=[22,22,22];rows=[]
        for i in range(300):
            inp={**self.inputs,"outdoor_c":float((i*7)%11),"ground_c":10,"heat_w":600+((i*3)%7)*150}
            v={"name":"Room","status":"dynamic_inputs","network":self.net,"inputs":inp,
               "temperature_c":states[0],"slab_temperature":states[1],"wall_temperature":states[2],
               "target_c":22,"outdoor_c":inp["outdoor_c"],"heat_w":inp["heat_w"],"heat_basis":"recent_manual_allocation","source_id":"s"}
            rows.append({"start":i*3600,"epoch":"e","dynamic_rooms":{"r":v}})
            states=simulate_hour(self.net,states,inp)
        q=summarize(rows,300*3600)[0]
        self.assertEqual(q["status"],"holdout_passed")
        self.assertAlmostEqual(q["test"]["mae_c"],0)
        self.assertLess(q["test"]["mae_c"],q["test"]["persistence_mae_c"])
        self.assertIn("next_hour",q)
