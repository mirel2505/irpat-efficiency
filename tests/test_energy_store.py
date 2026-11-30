import unittest
from copy import deepcopy
from datetime import timezone, date
from custom_components.irpat_efficiency.energy_history import daily_period_dates
from custom_components.irpat_efficiency.energy_store import EnergyStore


class FakeStore:
    data = None
    fail = False

    async def async_load(self):
        return deepcopy(self.data)

    async def async_save(self, data):
        if self.fail:
            raise OSError('disk error')
        self.data = deepcopy(data)


class EnergyStoreTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.disk = FakeStore()
        self.store = EnergyStore(self.disk)
        await self.store.async_load()

    def sample(self, t, v, entity='sensor.meter', status='reported', age=0):
        return {'s': {'entity_id': entity, 'value': v, 'timestamp': t-age, 'status': status}}

    async def add(self, t, v, **kw):
        await self.store.async_sample(self.sample(t, v, **kw), t, timezone.utc)

    def total(self, t, entity='sensor.meter'):
        return self.store.overview(self.sample(t, 0, entity), t, timezone.utc)['s']['daily']['electric_kwh']

    async def test_persistence_and_restart(self):
        await self.add(0, 10)
        await self.add(300, 11)
        self.assertEqual(self.total(300), 1)
        self.store = EnergyStore(self.disk)
        await self.store.async_load()
        await self.add(600, 12)
        self.assertEqual(self.total(600), 1)
        await self.add(900, 13)
        self.assertEqual(self.total(900), 2)

    async def test_gap(self):
        await self.add(0, 10)
        await self.add(600, 12)
        self.assertIsNone(self.total(600))

    async def test_stale(self):
        await self.add(0, 10)
        await self.add(300, 11, age=90)
        await self.add(600, 12)
        self.assertIsNone(self.total(600))

    async def test_reset(self):
        await self.add(0, 10)
        await self.add(300, 1)
        await self.add(600, 2)
        self.assertEqual(self.total(600), 1)

    async def test_replacement(self):
        await self.add(0, 10)
        await self.add(300, 11)
        await self.add(600, 50, entity='sensor.other')
        await self.add(900, 52, entity='sensor.other')
        self.assertEqual(self.total(900, 'sensor.other'), 2)
        self.assertEqual(len(self.store.data['s']), 2)

    async def test_failed_save(self):
        await self.add(0, 10)
        self.disk.fail = True
        with self.assertRaises(OSError):
            await self.add(300, 11)
        self.assertIsNone(self.total(300))
        self.disk.fail = False
        await self.add(600, 12)
        self.assertIsNone(self.total(600))

    async def test_zero(self):
        await self.add(0, 10)
        await self.add(300, 10)
        self.assertEqual(self.total(300), 0)


    async def test_daily_chart_missing_zero_and_partial(self):
        await self.add(86400, 10)
        await self.add(86700, 10)
        await self.add(172800, 12)
        await self.add(173100, 14)
        dates = daily_period_dates(date(1970, 1, 3), 3)
        rows = self.store.overview(self.sample(173100, 14), 173100, timezone.utc, dates=dates)["s"]
        self.assertEqual(list(rows), ["1970-01-01", "1970-01-02", "1970-01-03"])
        self.assertIsNone(rows["1970-01-01"]["electric_kwh"])
        self.assertEqual(rows["1970-01-02"]["electric_kwh"], 0)
        self.assertEqual(rows["1970-01-02"]["coverage"], 300/86400)
        self.assertEqual(rows["1970-01-03"]["electric_kwh"], 2)
        self.assertEqual(rows["1970-01-03"]["expected_seconds"], 300)

    async def test_daily_chart_does_not_mix_meter_segments(self):
        await self.add(86400, 10)
        await self.add(86700, 11)
        await self.add(172800, 100, entity="sensor.other")
        await self.add(173100, 102, entity="sensor.other")
        rows = self.store.overview(self.sample(173100, 102, entity="sensor.other"), 173100,
                                   timezone.utc, dates=daily_period_dates(date(1970, 1, 3), 2))["s"]
        self.assertIsNone(rows["1970-01-02"]["electric_kwh"])
        self.assertEqual(rows["1970-01-03"]["electric_kwh"], 2)

    async def test_daily_chart_shared_meter(self):
        await self.add(0, 10)
        await self.add(300, 11)
        samples = self.sample(300, 11)
        samples["other"] = dict(samples["s"])
        rows = self.store.overview(samples, 300, timezone.utc,
                                   dates=daily_period_dates(date(1970, 1, 1), 1))
        self.assertEqual(rows["s"]["1970-01-01"]["status"], "shared_meter")
        self.assertIsNone(rows["s"]["1970-01-01"]["electric_kwh"])

    async def test_daily_dates_bounded(self):
        dates = daily_period_dates(date(2026, 1, 2))
        self.assertEqual(len(dates), 14)
        self.assertEqual(list(dates)[-1], "2026-01-02")
        self.assertEqual(list(dates)[0], "2025-12-20")
        with self.assertRaises(ValueError):
            daily_period_dates(date(2026, 1, 2), 32)
