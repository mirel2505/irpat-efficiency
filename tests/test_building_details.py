import unittest
from custom_components.irpat_efficiency.building_details import configure_building

class BuildingDetailsTests(unittest.TestCase):
    def test_partial_zero_and_clear(self):
        old={"rooms":[{"id":"r"}]}
        new=configure_building(old,{"wall_insulation_cm":0,"roof_insulation_cm":15,"wall_material":" brick "})
        self.assertEqual(new["building_details"],{"wall_insulation_cm":0,"roof_insulation_cm":15,"wall_material":"brick"})
        self.assertEqual(new["rooms"],old["rooms"])
        self.assertNotIn("building_details",old)
        self.assertNotIn("wall_insulation_cm",configure_building(new,{"wall_insulation_cm":None})["building_details"])
    def test_invalid(self):
        for fields in ({"wall_insulation_cm":-1},{"ceiling_height_m":True},{"heated_area_m2":float("nan")},{"other":1},{"notes":"x"*1001}):
            with self.assertRaises(ValueError):
                configure_building({},fields)
    def test_clear_last_field(self):
        self.assertNotIn("building_details",configure_building({"building_details":{"wall_insulation_cm":5}},{"wall_insulation_cm":None}))
