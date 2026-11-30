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


    def test_reverse_binding_rejected(self):
        from custom_components.irpat_efficiency.telemetry import set_binding
        t=configure_raw_meter(self.t,"gas","natural_gas","sensor.gas","kWh")
        for role in ("electrical_energy","thermal_energy"):
            with self.assertRaisesRegex(ValueError,"shared_meter"):
                set_binding(t,"sources","hp",role,"sensor.gas")
        self.assertEqual(t["telemetry"],[])

    def test_advanced_meter_cannot_hide_raw_meter(self):
        from custom_components.irpat_efficiency.fuel_economics import configure_fuel
        t=configure_raw_meter(self.t,"gas","natural_gas","sensor.gas","m3")
        args=dict(kind="natural_gas",basis="HHV",billing_unit="kWh",tariff=.3,fuel_currency="RON")
        with self.assertRaisesRegex(ValueError,"existing_fuel_meter"):
            configure_fuel(t,"gas",**args,meter_entity="sensor.another",meter_unit="kWh")
        self.assertEqual(configure_fuel(t,"gas",**args)["sources"][1]["raw_fuel_meter"]["entity_id"],"sensor.gas")

    def test_signed_confirmation_revoked(self):
        from custom_components.irpat_efficiency.source_settings import set_source_settings
        self.t["sources"][0]["defrost_signed_power_entity"]="sensor.heat"
        t=set_source_settings(self.t,"hp",power_boundary_confirmed=False)
        self.assertNotIn("defrost_signed_power_entity",t["sources"][0])
