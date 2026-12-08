import unittest
from custom_components.irpat_efficiency.advanced_context import configure,convert,hourly_context,forecast_points

class ContextTests(unittest.TestCase):
    def setUp(self): self.t={"rooms":[{"id":"a"},{"id":"b"}]}
    def test_validate_bindings_and_links(self):
        t=configure(self.t,"room",{"slab_temperature":"sensor.slab","neighbors":{"b":15}},"a")
        self.assertNotIn("advanced_context",self.t["rooms"][0])
        with self.assertRaises(ValueError): configure(t,"room",{"neighbors":{"a":16}},"b")
        with self.assertRaises(ValueError): configure(t,"room",{"window_open":"switch.window"},"a")
        self.assertEqual(configure(t,"site",{"forecast_entity":"weather.home"})["advanced_context"]["forecast_entity"],"weather.home")
    def test_unit_conversion(self):
        self.assertEqual(convert("wind_speed",36,"km/h"),10)
        self.assertEqual(convert("slab_temperature",68,"°F"),20)
        self.assertIsNone(convert("solar_gain",200,"W/m²"))
        self.assertTrue(convert("window_open","on",None))
    def test_hourly_observed_not_duration(self):
        rows={"0":{"captured_at":1,"advanced_context":{"a":{"window_open":{"timestamp":0,"value":True}}}}}
        q=hourly_context(rows,0)["a"]["window_open"]
        self.assertTrue(q["open_observed"])
        self.assertEqual(q["slots"],1)
    def test_forecast_does_not_fill_missing(self):
        pts=forecast_points([{"datetime":"1970-01-01T01:00:00+00:00","temperature":32},{"datetime":"1970-01-01T03:00:00+00:00","temperature":50}],"°F",100)
        self.assertEqual(pts,{"3600":0,"10800":10})
