import unittest
from custom_components.irpat_efficiency.equipment_reference import configure_equipment,reference,heating_flow_review,declared_curve_reference,PROFILE_ID

class EquipmentTests(unittest.TestCase):
    def setUp(self):
        self.t={"sources":[{"id":"s","source_type":"heat_pump"},{"id":"b","source_type":"gas"}]}
    def selected(self,settings=None):
        return configure_equipment(self.t,"s",PROFILE_ID,settings or {})["sources"][0]
    def test_explicit_opt_in(self):
        self.assertIsNone(reference(self.t["sources"][0]))
        self.assertIsNone(reference({"name":"Hyundai HYHC-V6W/D2N8-BE30","source_type":"heat_pump"}))
        s=self.selected()
        self.assertEqual(reference(s)["model"],"HYHC-V6W/D2N8-BE30")
        self.assertNotIn("equipment_profile",self.t["sources"][0])
    def test_nominal_delta_not_constant(self):
        self.assertEqual([x["supply_c"]-x["return_c"] for x in reference(self.selected())["nominal_heating"]],[5,5,8])
    def test_flow_reference_not_control(self):
        q=heating_flow_review(self.selected(),[0,.3,.4,1.25,1.52,None])
        self.assertEqual((q["below"],q["within"],q["above"],q["matched_slots"]),(1,2,1,4))
        self.assertTrue(q["advisory_only"])
        self.assertIsNone(heating_flow_review(self.t["sources"][0],[1.52]))
    def test_curve_illustration(self):
        s=self.selected({"T4H1":-20,"T4H2":20,"T1SETH1":40,"T1SETH2":24})
        self.assertEqual(declared_curve_reference(s,0),32)
        self.assertEqual(declared_curve_reference(s,-30),40)
        self.assertEqual(declared_curve_reference(s,30),24)
        self.assertIsNone(declared_curve_reference(self.selected(),0))
    def test_ahs_reference_not_live(self):
        self.assertTrue(reference(self.selected({"T4HMIN":-5,"T4_AHS_ON":0}))["ahs_thresholds_differ"])
        self.assertFalse(reference(self.selected())["ahs_thresholds_differ"])
    def test_invalid_declarations(self):
        for profile,settings in (("other",{}),(PROFILE_ID,{"T4HMIN":True}),(PROFILE_ID,{"T4H1":20,"T4H2":-20}),(PROFILE_ID,{"T1SETH1":20,"T1SETH2":40}),(PROFILE_ID,{"unknown":1})):
            with self.assertRaises(ValueError): configure_equipment(self.t,"s",profile,settings)
        with self.assertRaises(ValueError): configure_equipment(self.t,"b",PROFILE_ID,{})
    def test_remove_reference(self):
        t={"sources":[self.selected({"T4HMIN":-5})]}
        s=configure_equipment(t,"s",None)["sources"][0]
        self.assertIsNone(reference(s))
        self.assertNotIn("controller_reference",s)


    def test_factory_curves_all_integer_rows(self):
        from custom_components.irpat_efficiency.weather_reference import factory_curve,LOW,HIGH
        self.assertEqual(len(LOW),41)
        self.assertEqual(len(HIGH),41)
        self.assertEqual(factory_curve("low",1,-5),36)
        self.assertEqual(factory_curve("low",8,20),24)
        self.assertEqual(factory_curve("high",1,-20),55)
        self.assertEqual(factory_curve("high",8,0),37)
        self.assertEqual(factory_curve("high",8,20),35)
        self.assertEqual(factory_curve("low",1,-3.5),35.5)
        self.assertIsNone(factory_curve("low",1,-25))
        self.assertIsNone(factory_curve("low",True,0))

    def test_controller_context_is_declared_not_live(self):
        from custom_components.irpat_efficiency.equipment_reference import controller_context
        s=self.selected({"declared_curve":1,"curve_regime":1,"emitter_type":2,"T4HMIN":-5,"T4_AHS_ON":-5})
        v=controller_context(s,-7)
        self.assertEqual(v["illustrative_curve_c"],53)
        self.assertIn("floor_heating_high_curve_declared",v["findings"])
        self.assertIn("below_declared_heating_threshold",v["findings"])
        self.assertIn("within_declared_ahs_outdoor_condition",v["findings"])
        self.assertTrue(v["advisory_only"])


    def test_ariston_reference_is_explicit_and_fuel_specific(self):
        from custom_components.irpat_efficiency.equipment_reference import BOILER_PROFILE_ID,controller_context
        s=configure_equipment(self.t,"b",BOILER_PROFILE_ID,{})["sources"][1]
        q=reference(s)
        self.assertEqual(q["fuel_reference"],"G20")
        self.assertEqual(q["output_50_30_kw"],[2.6,23.6])
        self.assertIsNone(heating_flow_review(s,[1]))
        self.assertIsNone(controller_context(s,0))
        self.assertIsNone(reference(configure_equipment({"sources":[s]},"b",None)["sources"][0]))
        with self.assertRaises(ValueError): configure_equipment(self.t,"s",BOILER_PROFILE_ID,{})

    def test_circulator_reference_requires_explicit_confirmation(self):
        self.assertNotIn("circulator_reference",reference(self.selected()))
        p=reference(self.selected({"circulator_pwm1_verified":1}))["circulator_reference"]
        self.assertEqual(p["polarity"],"lower_duty_higher_curve")
        with self.assertRaises(ValueError): self.selected({"circulator_pwm1_verified":2})
