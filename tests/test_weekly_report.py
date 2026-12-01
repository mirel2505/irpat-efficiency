import unittest
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
from custom_components.irpat_efficiency.weekly_report import period,comfort,manual_records

class WeeklyReportTests(unittest.TestCase):
    def test_completed_local_days_and_dst(self):
        tz=ZoneInfo("Europe/Bucharest")
        now=datetime(2026,10,26,12,tzinfo=tz).timestamp()
        first,stop,start,end=period(now,tz)
        self.assertEqual(str(first),"2026-10-19")
        self.assertEqual(str(stop),"2026-10-26")
        self.assertEqual(end-start,169*3600)
    def test_coverage_epoch_and_comfort(self):
        now=8*86400+60
        t={"rooms":[{"id":"r","heating_target_c":22,"comfort_tolerance_c":.5}]}
        s={"r":{"86400":20,"86700":22,"87000":21.5,"87300":23,"691200":22}}
        r=comfort(t,s,"x",86700,"x",now,timezone.utc,"heating")["rooms"]["r"]
        self.assertEqual(r["count"],3)
        self.assertEqual(r["coverage"],3/2016)
        self.assertEqual(r["within_observed"],2/3)
        self.assertEqual(comfort(t,s,"old",86700,"x",now,timezone.utc,"heating")["rooms"]["r"]["count"],0)
    def test_manual_date_not_period(self):
        first,stop,*_=period(8*86400,timezone.utc)
        rows=[{"id":"a","date":"1970-01-02","kind":"purchase","fuel":"lpg","quantity":100,"unit":"L"},
              {"id":"b","date":"1970-01-09","kind":"consumption","fuel":"gas","period_start":"1970-01-02"}]
        self.assertEqual([x["id"] for x in manual_records(rows,first,stop)],["a"])
