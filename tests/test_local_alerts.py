import unittest
from custom_components.irpat_efficiency.local_alerts import AlertState

class LocalAlertsTests(unittest.TestCase):
    def test_two_samples_and_dedup(self):
        a=AlertState()
        bad={"r":{"readings":[{"status":"stale","temperature_c":None}]},"empty":{"readings":[]}}
        good={"r":{"readings":[{"status":"reported","temperature_c":20}]}}
        self.assertEqual(a.advance(bad,{})["sensor_issue_count"],0)
        self.assertEqual(a.advance(bad,{})["sensor_issue_count"],1)
        self.assertEqual(a.advance(bad,{})["sensor_issue_count"],0)
        a.advance(good,{})
        self.assertEqual(a.advance(bad,{})["sensor_issue_count"],0)
        self.assertEqual(a.advance(bad,{})["sensor_issue_count"],1)
    def test_review_transition(self):
        a=AlertState()
        ready={"z":{"status":"review_conditions"}}
        self.assertEqual(a.advance({},ready)["review_ready_count"],0)
        a.advance({},{"z":{"status":"settling"}})
        self.assertEqual(a.advance({},ready)["review_ready_count"],1)
        self.assertEqual(a.advance({},ready)["review_ready_count"],0)


    def test_new_block_and_weather_status_transitions(self):
        for status in ("insufficient_block_data","weather_not_comparable"):
            a=AlertState()
            a.advance({},{"z":{"status":status}})
            self.assertEqual(a.advance({},{"z":{"status":"review_conditions"}})["review_ready_count"],1)
            self.assertEqual(a.advance({},{"z":{"status":"review_conditions"}})["review_ready_count"],0)
