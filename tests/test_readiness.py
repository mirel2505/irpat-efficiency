import unittest
from custom_components.irpat_efficiency.readiness import audit,supports_hourly

class ReadinessTests(unittest.TestCase):
    def test_weather_feature_mask(self):
        self.assertFalse(supports_hourly(1))
        self.assertTrue(supports_hourly(3))
        self.assertFalse(supports_hourly(True))
        from enum import IntFlag
        class Feature(IntFlag):
            DAILY=1
            HOURLY=2
        self.assertTrue(supports_hourly(Feature.HOURLY | Feature.DAILY))
    def test_missing_hybrid_and_weather(self):
        t={"rooms":[],"bindings":[],"sources":[{"id":"a","name":"HP","source_type":"heat_pump"},{"id":"b","name":"Boiler","source_type":"gas"}],"advanced_context":{"forecast_entity":"weather.daily"}}
        q=audit(t,{},[],[{"entity_id":"weather.daily","supported_features":1,"available":True}])
        checks={v["code"]:v for v in q["checks"]}
        self.assertEqual(checks["hybrid_isolation"]["status"],"review")
        self.assertEqual(checks["hourly_forecast"]["status"],"review")
        self.assertFalse(q["field_validation"])


from custom_components.irpat_efficiency.summary_cache import SummaryCache
import asyncio

class CacheTests(unittest.IsolatedAsyncioTestCase):
    async def test_same_hour_and_reports_coalesced(self):
        cache=SummaryCache();calls=[]
        async def run(fn,rows,now):
            calls.append(now)
            await asyncio.sleep(0)
            return fn(rows,now)
        def fn(rows,now):return len(rows)
        rows=[{"start":0}]
        self.assertEqual(await asyncio.gather(cache.get(rows,3600,run,fn),cache.get(list(rows),3610,run,fn)),[1,1])
        self.assertEqual(len(calls),1)
        self.assertEqual(await cache.get(rows+[{"start":3600}],3615,run,fn),2)
        self.assertEqual(len(calls),2)
        await cache.get(rows+[{"start":3600}],7200,run,fn)
        self.assertEqual(len(calls),3)
    async def test_failure_does_not_cache(self):
        cache=SummaryCache();calls=[]
        async def run(fn,rows,now):
            calls.append(now)
            if len(calls)==1:raise RuntimeError("test")
            return fn(rows,now)
        rows=[{}]
        with self.assertRaises(RuntimeError):await cache.get(rows,3600,run,lambda r,n:1)
        self.assertEqual(await cache.get(rows,3600,run,lambda r,n:1),1)
        self.assertEqual(len(calls),2)
