import json
import unittest
from types import SimpleNamespace
from custom_components.irpat_efficiency.diagnostic_summary import summarize, counts

class DiagnosticTests(unittest.TestCase):
    def test_only_allowlisted_aggregates(self):
        topology={"rooms":[{"id":"private-room","name":"Secret home","area_m2":123.45}],
                  "bindings":[{"entity_id":"sensor.private_sensor"}],
                  "outdoor_entity_id":"sensor.secret_outdoor","circuits":[{"room_id":None}],
                  "notes":"PRIVATE NOTE"}
        history=SimpleNamespace(data={"private-room":{"123456789":21.234}},
                                daily_archive={"private-room":{"123456789":{}}},
                                save_failed=False,configuration_hash="secret_hash",
                                fingerprint=lambda t:"secret_hash")
        runtime={"active_entries":{"secret_entry"},"histories":{"secret_entry":history}}
        result=summarize(topology,{"private-room":{"readings":[{"status":"reported",
            "entity_id":"sensor.private_sensor","temperature_c":21.234}]}},
            [{"status":"secret status","value":999.9}],runtime,"secret_entry")
        self.assertTrue(result["active"])
        self.assertEqual(result["room_sensor_status"]["reported"],1)
        self.assertEqual(result["telemetry_status"]["other"],1)
        self.assertEqual(result["history"]["raw_samples"],1)
        self.assertEqual(result["unassigned_circuits"],1)
        self.assertIsNone(result["storage"]["electricity_save_failed"])
        encoded=json.dumps(result).lower()
        for value in ("private","secret","123456789","21.234","999.9","123.45"):
            self.assertNotIn(value,encoded)
    def test_inactive_missing_is_unknown(self):
        result=summarize({}, {}, [], {}, "private")
        self.assertFalse(result["active"])
        self.assertIsNone(result["history"]["raw_samples"])
        self.assertTrue(all(not v for v in result["components_loaded"].values()))
