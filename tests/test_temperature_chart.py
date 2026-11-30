import unittest
from custom_components.irpat_efficiency.temperature_chart import room_chart

class TemperatureChartTests(unittest.TestCase):
    def setUp(self):
        self.t={"rooms":[{"id":"r","heating_target_c":22,"cooling_target_c":25}],"outdoor_entity_id":"sensor.out"}
        self.data={"r":{"0":20,"300":21,"900":22,"1200":23},"__outdoor__":{"300":2,"900":-1},"other":{"300":99}}

    def chart(self, **kw):
        args=dict(room_id="r",hours=24,mode="heating",now=1200,since=1,matches=True)
        args.update(kw)
        return room_chart(self.t,self.data,**args)

    def test_epoch_and_gaps(self):
        result=self.chart()
        self.assertEqual(len(result["points"]),288)
        self.assertEqual(result["points"][-4:],[[0,None,None],[300,21,2],[600,None,None],[900,22,-1]])
        self.assertEqual(result["room_coverage"],2/288)
        self.assertEqual(result["target_c"],22)

    def test_changed_configuration(self):
        result=self.chart(matches=False)
        self.assertEqual(result["room_coverage"],0)
        self.assertFalse(result["current_configuration"])

    def test_bounded_and_valid(self):
        self.assertEqual(len(self.chart(hours=168)["points"]),2016)
        for args in ({"hours":169},{"mode":"off"},{"room_id":"other"}):
            with self.assertRaises(ValueError):
                self.chart(**args)

    def test_no_outdoor_reference(self):
        self.t.pop("outdoor_entity_id")
        self.assertEqual(self.chart()["outdoor_coverage"],0)
