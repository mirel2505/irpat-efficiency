import unittest
from custom_components.irpat_efficiency.sensor_quality import quality_flags

class QualityTests(unittest.TestCase):
    def data(self,a,b,out):
        return {key:{str(s):fn(s) for s in range(0,86400,300)}
                for key,fn in (("a",a),("b",b),("__outdoor__",out))}
    def test_constant_room_not_defect_without_peer_evidence(self):
        self.assertEqual(quality_flags(self.data(lambda s:22,lambda s:21,lambda s:s/10000),["a","b"],0,86400),{})
    def test_flatline_with_changing_peers(self):
        d=self.data(lambda s:22,lambda s:21+s/60000,lambda s:s/10000)
        self.assertIn("flat_with_changing_peers",quality_flags(d,["a","b"],0,86400)["a"]["flags"])
    def test_large_excursion(self):
        d=self.data(lambda s:22+7*int(3600<=s<7200),lambda s:21,lambda s:5)
        self.assertIn("large_room_excursion",quality_flags(d,["a","b"],0,86400)["a"]["flags"])
    def test_spike_without_consecutive_evidence_not_detected(self):
        d=self.data(lambda s:0 if s==600 else 22,lambda s:21,lambda s:5)
        del d["a"]["900"]
        self.assertNotIn("a",quality_flags(d,["a","b"],0,86400))
