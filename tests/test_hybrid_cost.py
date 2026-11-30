import unittest
from custom_components.irpat_efficiency.hybrid_cost import scenario,candidate_pairs

class HybridCostTests(unittest.TestCase):
    def setUp(self):
        self.t={"sources":[{"id":"hp","source_type":"heat_pump","zone_ids":["z"]},
                          {"id":"gas","source_type":"gas","zone_ids":["z"]}]}
        self.fields={"electric_tariff":1.2,"currency":"RON","cop":3,
            "fuel_tariff":3,"fuel_unit":"L","fuel_kwh_per_unit":7.5,"basis":"HHV",
            "efficiency_percent":90,"auxiliary_kwh_per_heat_kwh":.01}

    def run_case(self,**kwargs):
        return scenario(self.t,"hp","gas",dict(self.fields,**kwargs))

    def test_comparison(self):
        r=self.run_case()
        self.assertAlmostEqual(r["hp_per_kwh_heat"],.4)
        self.assertAlmostEqual(r["fuel_per_kwh_heat"],3/6.75+.012)
        self.assertAlmostEqual(r["break_even_cop"],1.2/(3/6.75+.012))
        self.assertEqual(r["lower_cost"],"heat_pump")
        self.assertTrue(r["advisory_only"])

    def test_boundaries(self):
        for fields in ({"cop":0},{"fuel_kwh_per_unit":None},{"efficiency_percent":101},
                       {"currency":"USD"},{"auxiliary_kwh_per_heat_kwh":None},
                       {"fuel_unit":"kWh","fuel_kwh_per_unit":2}):
            with self.assertRaises(ValueError):
                self.run_case(**fields)
        self.assertEqual(self.run_case(basis="LHV",efficiency_percent=105)["basis"],"declared_scenario")
        self.assertIsNone(self.run_case(electric_tariff=0)["break_even_cop"])

    def test_disjoint_zones(self):
        self.t["sources"][1]["zone_ids"]=["other"]
        self.assertEqual(candidate_pairs(self.t),[])
        with self.assertRaises(ValueError):
            self.run_case()


    def test_matched_subset_only(self):
        from custom_components.irpat_efficiency.hybrid_cost import observed_hp_cost
        source={"tariff":1.2,"currency":"RON"}
        row={"status":"partial","electric_kwh":80,"modes":{"heating":{"thermal_kwh":30,"electric_kwh":10,"coverage":.1}}}
        result=observed_hp_cost(source,row)
        self.assertEqual(result["cop"],3)
        self.assertAlmostEqual(result["cost_per_kwh_heat"],.4)
        self.assertEqual(result["coverage"],.1)
        self.assertIsNone(observed_hp_cost(source,dict(row,status="shared_meter")))
        self.assertIsNone(observed_hp_cost(source,{}))
