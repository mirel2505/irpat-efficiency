import unittest
from datetime import timezone
from custom_components.irpat_efficiency.energy_store import EnergyStore
from test_energy_store import FakeStore

class ReportedCounterTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.disk=FakeStore()
        self.store=EnergyStore(self.disk)
        await self.store.async_load()

    def sample(self,t,v,status="reported",entity="sensor.gas"):
        return {"gas":{"entity_id":entity,"value":v,"timestamp":t,"status":status,
                       "report_deltas":True,"signature_extra":["raw_fuel","natural_gas","m3","report_delta_v1"]}}

    async def add(self,t,v,now=None,**kw):
        await self.store.async_sample(self.sample(t,v,**kw),t if now is None else now,timezone.utc)

    def summary(self,now,period="daily"):
        return self.store.overview(self.sample(now,0),now,timezone.utc)["gas"][period]

    async def test_sparse_no_double_count(self):
        await self.add(0,10)
        await self.add(0,10,now=300)
        await self.add(0,10,now=600)
        await self.add(1800,12,now=1805)
        await self.add(1800,12,now=2100)
        row=self.summary(2100)
        self.assertEqual(row["reported_deltas"]["quantity"],2)
        self.assertEqual(row["reported_deltas"]["report_count"],1)
        self.assertIsNone(row["electric_kwh"])
        self.assertIsNone(row["modes"]["heating"]["cop"])

    async def test_cross_midnight_report_date(self):
        await self.add(86100,10)
        await self.add(86700,13)
        self.assertEqual(self.summary(86700)["reported_deltas"]["cross_date_count"],1)
        self.assertEqual(self.summary(86700)["reported_deltas"]["quantity"],3)

    async def test_unavailable_breaks_baseline(self):
        await self.add(0,10)
        await self.add(300,None,status="unavailable")
        await self.add(600,15)
        self.assertIsNone(self.summary(600)["reported_deltas"]["quantity"])
        await self.add(1200,16)
        self.assertEqual(self.summary(1200)["reported_deltas"]["quantity"],1)

    async def test_restart_and_reset(self):
        await self.add(0,10)
        await self.add(600,11)
        self.store=EnergyStore(self.disk)
        await self.store.async_load()
        await self.add(1200,20)
        await self.add(1800,1)
        await self.add(2400,2)
        self.assertEqual(self.summary(2400)["reported_deltas"]["quantity"],2)

    async def test_old_initial_report_not_baseline(self):
        await self.add(0,10,now=600)
        await self.add(900,20)
        self.assertIsNone(self.summary(900)["reported_deltas"]["quantity"])

    async def test_gap_over_day_rejected(self):
        await self.add(0,10)
        await self.add(86700,20)
        self.assertIsNone(self.summary(86700)["reported_deltas"]["quantity"])

    async def test_failed_save(self):
        await self.add(0,10)
        self.disk.fail=True
        with self.assertRaises(OSError):
            await self.add(600,12)
        self.assertIsNone(self.summary(600)["reported_deltas"]["quantity"])
