import unittest
from custom_components.irpat_efficiency.adjustment_memory import (
    make_review, effect_token, enrich_effect, learning_summary)
from custom_components.irpat_efficiency.journal_store import HydraulicJournal
from test_journal_store import FakeStore


def effect(sid="a", step=-.2):
    return {"status": "observed_effect", "snapshot_id": sid, "room_id": "r",
            "circuit_id": "c", "after_end": 100, "flow_direction": "decrease",
            "outcome": "improved", "flow": {"difference_lmin": step},
            "outdoor_after_c": 5, "before_error_c": .8, "after_error_c": .3}


def review(e, decision="keep", epoch=0):
    return make_review(e, token=effect_token(e), decision=decision, confirmed=True,
                       epoch=epoch, now=200)


class MemoryTests(unittest.TestCase):
    def test_confirmation_and_token_required(self):
        e = effect()
        for token, confirmed in (("wrong", True), (effect_token(e), False)):
            with self.assertRaises(ValueError):
                make_review(e, token=token, decision="keep", confirmed=confirmed, epoch=0, now=200)

    def test_retained_when_samples_expire_same_epoch(self):
        e = dict(effect(),evaluation_basis="relative_to_other_rooms")
        missing = {"status": "insufficient_effect_history", "snapshot_id": "a"}
        self.assertEqual(enrich_effect(missing, [review(e)], 0)["saved_review"]["decision"], "keep")
        self.assertEqual(enrich_effect(missing, [review(e)], 1), missing)
        self.assertEqual(enrich_effect(dict(missing, snapshot_id="b"), [review(e)], 0),
                         dict(missing, snapshot_id="b"))

    def test_summary_and_rejected_outcomes(self):
        rows = [review(effect()), review(effect("b", step=-.4))]
        result = learning_summary(rows, 0, "c", "decrease", 5)
        self.assertTrue(result["consistent"])
        self.assertAlmostEqual(result["median_observed_step_lmin"], .3)
        self.assertTrue(result["not_a_recommendation"])
        rows.append(review(effect("d"), decision="consider_revert"))
        self.assertFalse(learning_summary(rows, 0, "c", "decrease", 5)["consistent"])
        self.assertIsNone(learning_summary(rows, 1, "c", "decrease", 5))
        self.assertIsNone(learning_summary(rows, 0, "c", "decrease", 9))


class DurableMemoryTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.store = FakeStore()
        self.journal = HydraulicJournal(self.store)
        await self.journal.async_load()

    async def save(self, e=None):
        e = e or effect()
        return await self.journal.async_review(lambda entries: e, snapshot_id=e["snapshot_id"],
            token=effect_token(e), decision="keep", confirmed=True, epoch=0, now=200)

    async def test_reload_and_later_journal_save(self):
        self.store.data = {"entries": []}
        await self.journal.async_load()
        saved = await self.save()
        saved["effect"]["outcome"] = "changed"
        restored = HydraulicJournal(self.store)
        await restored.async_load()
        self.assertEqual(restored.reviews[0]["effect"]["outcome"], "improved")
        await restored.async_append({"manifolds": [{"id": "m"}],
            "circuits": [{"id": "c", "manifold_id": "m"}]}, "m", {"c": 1})
        self.assertEqual(len(self.store.data["reviews"]), 1)

    async def test_duplicate_rejected(self):
        await self.save()
        with self.assertRaisesRegex(ValueError, "already_reviewed"):
            await self.save()

    async def test_disk_failure_not_published(self):
        self.store.fail = True
        with self.assertRaises(OSError):
            await self.save()
        self.assertEqual(self.journal.reviews, [])

    async def test_stale_reference_rejected(self):
        with self.assertRaisesRegex(ValueError, "adjustment_changed"):
            await self.journal.async_review(lambda entries: effect("new"), snapshot_id="a",
                token=effect_token(effect()), decision="keep", confirmed=True, epoch=0, now=200)

    async def test_old_review_preserved_new_basis_review_allowed(self):
        await self.save()
        await self.save(dict(effect(),evaluation_basis="relative_to_other_rooms"))
        self.assertEqual(len(self.journal.reviews),2)
        with self.assertRaisesRegex(ValueError,"already_reviewed"):
            await self.save(dict(effect(),evaluation_basis="relative_to_other_rooms"))
