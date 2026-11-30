"""Synthetic tests for temperature readings and availability."""
import unittest

from custom_components.irpat_efficiency.temperature import temperature_c, summarize_room


class TemperatureTests(unittest.TestCase):
    def test_units(self):
        self.assertAlmostEqual(temperature_c("71.6", "°F"), 22)
        self.assertAlmostEqual(temperature_c(295.15, "K"), 22)
        self.assertEqual(temperature_c("22", "°C"), 22)

    def test_invalid(self):
        for value, unit in [(None, "°C"), ("unavailable", "°C"), ("NaN", "°C"),
                            (float("inf"), "°C"), (True, "°C"), (22, None), (999, "°C")]:
            self.assertIsNone(temperature_c(value, unit))

    def test_room_mean_and_missing(self):
        readings = [{"entity_id": "sensor.a", "temperature_c": 22},
                    {"entity_id": "sensor.b", "temperature_c": None},
                    {"entity_id": "sensor.c", "temperature_c": 23}]
        result = summarize_room(readings, 22)
        self.assertEqual(result["temperature_c"], 22.5)
        self.assertEqual(result["status"], "warm")
        self.assertEqual(result["valid_count"], 2)
        self.assertEqual(result["configured_count"], 3)

    def test_missing_target_and_missing_value(self):
        self.assertIsNone(summarize_room([], 22)["temperature_c"])
        self.assertEqual(summarize_room([], 22)["status"], "unknown")
        self.assertEqual(summarize_room([{"entity_id":"sensor.a","temperature_c":22}])["status"], "unknown")

    def test_tolerance_and_duplicate(self):
        result = summarize_room([{"entity_id":"sensor.a","temperature_c":22.3},
                                 {"entity_id":"sensor.a","temperature_c":22.3}], 22)
        self.assertEqual(result["status"], "within")
        self.assertEqual(result["valid_count"], 1)

    def test_cold(self):
        self.assertEqual(summarize_room([{"entity_id":"sensor.a","temperature_c":21}],22)["status"], "cold")


    def test_local_calibration(self):
        from custom_components.irpat_efficiency.temperature import calibrated_temperature, comfort_tolerance
        self.assertAlmostEqual(calibrated_temperature(20.1,.4),20.5)
        self.assertIsNone(calibrated_temperature(None,.4))
        self.assertIsNone(calibrated_temperature(20,6))
        self.assertIsNone(calibrated_temperature(20,True))
        self.assertEqual(comfort_tolerance({}),.3)
        self.assertEqual(comfort_tolerance({"comfort_tolerance_c":.5}),.5)
        self.assertEqual(summarize_room([{"entity_id":"sensor.a","temperature_c":21.5}],22,.5)["status"],"within")

    def test_replacement_does_not_inherit_calibration(self):
        from custom_components.irpat_efficiency.topology import add_item, empty_topology
        from custom_components.irpat_efficiency.topology_edit import edit_item
        t,f=add_item(empty_topology(),"floors","Floor")
        t,r=add_item(t,"rooms","Room",floor_id=f)
        t,b=add_item(t,"bindings","Sensor",room_id=r,entity_id="sensor.old")
        t["bindings"][0]["offset_c"]=.5
        edited=edit_item(t,"bindings",b,"Replacement",entity_id="sensor.new")
        self.assertNotIn("offset_c",edited["bindings"][0])
        self.assertEqual(edited["bindings"][0]["id"],b)
        self.assertEqual(t["bindings"][0]["offset_c"],.5)
