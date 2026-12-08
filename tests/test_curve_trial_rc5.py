import unittest
from custom_components.irpat_efficiency.source_optimization import compare_trials
class TrialTests(unittest.TestCase):
    def fixture(self):
        rows=[]
        for n,e in [(1,1000),(2,900)]:
            for d in range(4):
                for b in (-4,0):
                    for i in range(3):
                        rows.append(((n*10+d)*86400+(b+4)*3600+i*3600,{"curve_trial":{"curve":n,"outdoor_band_start_c":b,"thermal_w":3000,"electric_w":e}}))
        return rows
    def test_comparable_curve_reference(self):
        q=compare_trials(self.fixture())
        self.assertEqual(q["best_observed"]["curve"],2)
        self.assertAlmostEqual(q["best_observed"]["sampled_electric_per_heat"],.3)
    def test_different_load_not_compared(self):
        rows=self.fixture()
        for t,r in rows:
            if r["curve_trial"]["curve"]==2:r["curve_trial"]["thermal_w"]=4000
        self.assertIsNone(compare_trials(rows))
