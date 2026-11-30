import unittest
from custom_components.irpat_efficiency.daily_temperature import archive_days, chart
from custom_components.irpat_efficiency.history_persistence import save_sample

class DailyTests(unittest.IsolatedAsyncioTestCase):
    def test_completed_days_and_epoch(self):
        data={"r":{"0":20,"300":22,"86400":23},"__source_isolation__:hp":{"0":1}}
        a=archive_days({},data,"a",0,86400)
        self.assertEqual(a["r"]["0"]["mean_c"],21)
        self.assertEqual(a["r"]["0"]["count"],2)
        self.assertNotIn("__source_isolation__:hp",a)
        self.assertEqual(archive_days({},data,"a",1,86400),{})
        self.assertEqual(archive_days(a,{"r":{"0":90}},"b",0,86400),a)
        result=chart({"rooms":[{"id":"r"}]},a,"r",720,86400,"b")
        self.assertEqual(len(result["points"]),30)
        self.assertEqual(result["points"][-1],[0,21,None])
        self.assertEqual(result["historical_configuration_days"],1)
        self.assertEqual(result["room_coverage"],2/(30*288))
        self.assertIsNone(result["target_c"])
    def test_retention(self):
        self.assertEqual(archive_days({"r":{"0":{"mean_c":20}}},{},None,None,366*86400),{})
    async def test_atomic_save(self):
        class Disk:
            async def async_save(self,data):
                raise OSError("disk")
        archive={}
        old={"r":{"0":20}}
        with self.assertRaises(OSError):
            await save_sample(Disk(),old,"a",0,"a",86400,{"r":21},archive=archive)
        self.assertEqual(archive,{})
        self.assertEqual(old,{"r":{"0":20}})
