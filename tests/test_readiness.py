import unittest
from custom_components.irpat_efficiency.readiness import audit,supports_hourly

class ReadinessTests(unittest.TestCase):
    def test_weather_feature_mask(self):
        self.assertFalse(supports_hourly(1))
        self.assertTrue(supports_hourly(3))
        self.assertFalse(supports_hourly(True))
    def test_missing_hybrid_and_weather(self):
        t={"rooms":[],"bindings":[],"sources":[{"id":"a","name":"HP","source_type":"heat_pump"},{"id":"b","name":"Boiler","source_type":"gas"}],"advanced_context":{"forecast_entity":"weather.daily"}}
        q=audit(t,{},[],[{"entity_id":"weather.daily","supported_features":1,"available":True}])
        checks={v["code"]:v for v in q["checks"]}
        self.assertEqual(checks["hybrid_isolation"]["status"],"review")
        self.assertEqual(checks["hourly_forecast"]["status"],"review")
        self.assertFalse(q["field_validation"])
