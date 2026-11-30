import unittest
from datetime import date
from custom_components.irpat_efficiency.manual_energy import record, totals, revision
from custom_components.irpat_efficiency.report_store import ReportStore
from test_report_store import FakeStore

TODAY = date(2026, 11, 30)
BASE = {"date":"2026-11-30","fuel":"electricity","kind":"consumption",
        "quantity":300,"unit":"kWh","cost":348,"currency":"RON"}


class ManualTests(unittest.TestCase):
    def test_cost_only_and_quantity_only(self):
        cost = record(dict(BASE, quantity=None, unit=None), TODAY)
        self.assertIsNone(cost["quantity"])
        self.assertEqual(cost["cost"],348)
        qty = record(dict(BASE,cost=None,currency=None),TODAY)
        self.assertEqual(qty["quantity"],300)

    def test_units_currencies_and_periods(self):
        for fields in (dict(BASE,unit="m3"),dict(BASE,currency="USD"),
                       dict(BASE,date="2026-12-01"),dict(BASE,quantity=-1),
                       dict(BASE,quantity=float("nan")),dict(BASE,quantity=True),
                       dict(BASE,period_start="2026-11-01"),
                       dict(BASE,period_start="2026-11-20",period_end="2026-11-01")):
            with self.assertRaises(ValueError):
                record(fields,TODAY)
        self.assertEqual(record(dict(BASE,fuel="lpg",kind="purchase",unit="L"),TODAY)["unit"],"L")

    def test_no_mix(self):
        rows = [record(BASE,TODAY),record(dict(BASE,currency="EUR"),TODAY),
                record(dict(BASE,fuel="lpg",kind="purchase",unit="L"),TODAY),
                record(dict(BASE,fuel="lpg",kind="consumption",unit="L"),TODAY)]
        values = totals(rows)
        self.assertEqual(next(r["value"] for r in values if r["fuel"]=="electricity" and r["unit"]=="kWh"),600)
        self.assertEqual(len(values),7)


class ManualStoreTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.disk=FakeStore()
        self.disk.data={"observations":[],"reports":[]}
        self.store=ReportStore(self.disk)
        await self.store.async_load()

    async def mutate(self, action="add", fields=BASE, identifier=None, rev=None):
        return await self.store.async_manual_energy(action=action, fields=fields,
            identifier=identifier,today=TODAY,expected_revision=rev or self.store.manual_energy()["revision"])

    async def test_persistence_edit_delete_legacy(self):
        self.assertEqual(self.store.manual_energy()["records"],[])
        new=await self.mutate()
        identifier=new["records"][0]["id"]
        self.store=ReportStore(self.disk)
        await self.store.async_load()
        edited=await self.mutate("edit",dict(BASE,cost=350),identifier)
        self.assertEqual(edited["records"][0]["cost"],350)
        self.assertEqual(edited["records"][0]["id"],identifier)
        self.assertEqual((await self.mutate("delete",None,identifier))["records"],[])
        self.assertEqual(self.disk.data["reports"],[])

    async def test_duplicate_and_stale(self):
        rev=self.store.manual_energy()["revision"]
        await self.mutate()
        with self.assertRaisesRegex(ValueError,"duplicate_record"):
            await self.mutate()
        with self.assertRaisesRegex(ValueError,"ledger_changed"):
            await self.mutate(rev=rev)

    async def test_failed_save(self):
        self.disk.fail=True
        with self.assertRaises(OSError):
            await self.mutate()
        self.assertEqual(self.store.manual_energy()["records"],[])


class SourceTests(unittest.TestCase):
    def test_hybrid_sources_are_distinct(self):
        from custom_components.irpat_efficiency.manual_energy import mutate
        rows=[]
        for sid in ("hp","boiler"):
            fields=dict(BASE,source_id=sid,source_name=sid)
            rows=mutate(rows,action="add",expected_revision=revision(rows),today=TODAY,fields=fields)
        self.assertEqual(len(rows),2)
        with self.assertRaisesRegex(ValueError,"duplicate_record"):
            mutate(rows,action="add",expected_revision=revision(rows),today=TODAY,
                   fields=dict(BASE,source_id="hp",source_name="Renamed"))
        self.assertEqual(totals(rows)[0]["value"],696)
