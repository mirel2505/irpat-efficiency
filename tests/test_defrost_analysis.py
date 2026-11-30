import unittest
from custom_components.irpat_efficiency.defrost_analysis import (
    negative_heat_kwh,start_recovery,advance_recovery,summarize)

class AnalysisTests(unittest.TestCase):
    def sample(self,t,supply,active=False,energy=11,confirmed=True):
        return {"timestamp":t,"supply_c":supply,"active":active,
                "electric_kwh":energy,"electric_confirmed":confirmed}

    def start(self):
        return start_recovery({"end":90,"pre_defrost_supply_c":34},self.sample(90,28,energy=10))

    def test_zero_crossing(self):
        self.assertAlmostEqual(negative_heat_kwh(-3600,3600,60),.015)
        self.assertAlmostEqual(negative_heat_kwh(-3600,-3600,60),.06)
        self.assertEqual(negative_heat_kwh(3600,3600,60),0)
        self.assertIsNone(negative_heat_kwh(None,3600,60))

    def test_recovery(self):
        state,status=self.start()
        self.assertEqual(status["recovery_status"],"pending")
        state,status=advance_recovery(state,self.sample(120,31,energy=10.1))
        self.assertIsNone(status)
        state,status=advance_recovery(state,self.sample(150,33.8,energy=10.2))
        self.assertIsNone(state)
        self.assertEqual(status["recovery_s"],60)
        self.assertAlmostEqual(status["recovery_electric_kwh"],.2)

    def test_interruptions(self):
        for sample,status in ((self.sample(120,30,True),"next_defrost"),
                              (self.sample(200,34),"interrupted"),
                              (self.sample(120,None),"interrupted")):
            state,_=self.start()
            self.assertEqual(advance_recovery(state,sample)[1]["recovery_status"],status)
        state,_=self.start()
        for stamp in range(120,3691,30):
            state,status=advance_recovery(state,self.sample(stamp,30))
            self.assertIsNone(status)
        self.assertEqual(advance_recovery(state,self.sample(3720,34))[1]["recovery_status"],"timeout")

    def test_counter_reset(self):
        state,_=self.start()
        state,status=advance_recovery(state,self.sample(120,30,energy=1))
        state,status=advance_recovery(state,self.sample(150,34,energy=11))
        self.assertEqual(status["recovery_status"],"recovered")
        self.assertIsNone(status["recovery_electric_kwh"])

    def test_partial_total(self):
        row=summarize([{"duration_s":60,"thermal_extracted_kwh":0,"recovery_status":"recovered","recovery_s":0},
                       {"duration_s":120,"thermal_extracted_kwh":None}])
        self.assertEqual(row["duration_s"],180)
        self.assertEqual(row["thermal_extracted_kwh"],0)
        self.assertEqual(row["thermal_extracted_kwh_count"],1)
        self.assertIsNone(row["electric_kwh"])
        self.assertEqual(row["recovered_count"],1)
