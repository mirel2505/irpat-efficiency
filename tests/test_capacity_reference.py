import json
import unittest
from custom_components.irpat_efficiency.capacity_reference import configure_capacity,capacity_at,validate

class CapacityTests(unittest.TestCase):
    def setUp(self):
        self.t={"sources":[{"id":"s","equipment_profile":"hyundai_r32_mono_6_be30"}]}
        self.table={"schema":1,"model":"HYHC-V6W/D2N8-B","source":"synthetic fixture",
            "outdoor_c":[-7,7],"supply_c":[35,45,55],"modes":{
                "normal":[[[6,2,3],[5.4,2.25,2.4],None],[[6.35,1.28,4.95],[6.3,1.7,3.7],[6,2.03,2.95]]],
                "minimum":[[[1.48,.48,3.06],[2,1,2],None],[[2.73,.53,5.32],[3.85,.99,3.88],[4.38,1.41,3.1]]],
                "maximum":[[[6.21,2.17,2.86],[5.57,2.38,2.35],None],[[7.41,1.56,4.76],[7.13,2,3.58],[6.9,2.37,2.91]]]}}
    def selected(self):
        return configure_capacity(self.t,"s",json.dumps(self.table))["sources"][0]
    def test_exact_nominal_point(self):
        r=capacity_at(self.selected(),7,35)
        self.assertEqual(r["basis"],"table_point")
        self.assertEqual(r["modes"]["normal"]["cop"],4.95)
        self.assertNotIn("capacity_reference",self.t["sources"][0])
    def test_interpolation_no_extrapolation(self):
        r=capacity_at(self.selected(),0,35)
        self.assertEqual(r["basis"],"interpolated_reference")
        self.assertAlmostEqual(r["modes"]["normal"]["thermal_kw"],6.175)
        self.assertIsNone(capacity_at(self.selected(),-25,35))
        self.assertIsNone(capacity_at(self.selected(),0,55))
    def test_missing_corner_not_filled(self):
        r=capacity_at(self.selected(),0,45)
        self.assertIsNotNone(r)
        self.assertIsNone(capacity_at(self.selected(),0,50))
    def test_wrong_nominal_anchor_rejected(self):
        self.table["modes"]["normal"][1][0]=[8.4,1.63,5.15]
        with self.assertRaises(ValueError): self.selected()
    def test_invalid_point(self):
        self.table["modes"]["normal"][0][0]=[True,1,2]
        with self.assertRaises(ValueError): validate(self.table)
    def test_remove(self):
        self.t["sources"][0]=self.selected()
        self.assertIsNone(capacity_at(configure_capacity(self.t,"s",None)["sources"][0],7,35))
