import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from custom_components.irpat_efficiency.accounting_meter import configure_raw_meter, raw_sample

class AccountingMeterTests(unittest.TestCase):
    def setUp(self):
        self.t={"sources":[{"id":"hp","source_type":"heat_pump"},{"id":"gas","source_type":"gas"}],"telemetry":[]}
    def test_raw_no_conversion(self):
        t=configure_raw_meter(self.t,"gas","lpg","sensor.lpg","L")
        cfg=t["sources"][1]["raw_fuel_meter"]
        state=SimpleNamespace(state="350",attributes={"unit_of_measurement":"L","state_class":"total_increasing"},last_updated=datetime.fromtimestamp(100,timezone.utc))
        self.assertEqual(raw_sample(state,cfg,100)["value"],350)
        self.assertIsNone(raw_sample(state,cfg,86501)["value"])
        state.attributes["state_class"]="measurement"
        self.assertIsNone(raw_sample(state,cfg,100)["value"])
    def test_bad_units_and_overlap(self):
        with self.assertRaises(ValueError):
            configure_raw_meter(self.t,"gas","natural_gas","sensor.gas","kg")
        self.t["telemetry"]=[{"group":"sources","role":"electrical_energy","entity_id":"sensor.same"}]
        with self.assertRaisesRegex(ValueError,"shared_meter"):
            configure_raw_meter(self.t,"gas","lpg","sensor.same","L")
    def test_legacy_config_preserved(self):
        self.t["sources"][1]["fuel"]={"meter_entity":"sensor.existing"}
        with self.assertRaisesRegex(ValueError,"existing_fuel_meter"):
            configure_raw_meter(self.t,"gas","lpg","sensor.new","L")
