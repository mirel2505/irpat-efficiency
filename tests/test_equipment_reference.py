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
