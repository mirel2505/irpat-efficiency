import unittest
from custom_components.irpat_efficiency.flow_observations import changed_observations,intervention_events

class FlowObservationTests(unittest.TestCase):
    def test_changed_distribution_not_confirmed_adjustment(self):
        a={"manifold_id":"m","phase":"observation","timestamp":"1970-01-01T00:00:00+00:00","flows_lmin":{"a":1,"b":1}}
        b=dict(a,timestamp="1970-01-01T01:00:00+00:00",flows_lmin={"a":2,"b":2})
        c=dict(a,timestamp="1970-01-01T02:00:00+00:00",flows_lmin={"a":1,"b":3})
        self.assertEqual(list(changed_observations([a,b])),[])
        self.assertEqual(intervention_events([a,b,c])[0]["phase"],"unconfirmed_flow_change")
        self.assertEqual(c["phase"],"observation")
