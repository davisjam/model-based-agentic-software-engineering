import importlib.util
import unittest
from pathlib import Path

path = Path(__file__).resolve().parents[1] / "tools" / "mine_factory_work.py"
spec = importlib.util.spec_from_file_location("mine_factory_work", path)
miner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(miner)

class CappedSquashRecovery(unittest.TestCase):
    def setUp(self):
        self.ids = [f"{i:040x}" for i in range(10)]
        self.receipt = {"listed_ids": self.ids, "subject": "merge-train squash: task", "source_ids": self.ids + ["a" * 40, "b" * 40, "c" * 40]}

    def test_reviewed_tail_replayed_without_branch_history(self):
        recovered, resolved = miner.recover_capped_manifest(self.ids, self.receipt["subject"], [self.receipt])
        self.assertTrue(resolved)
        self.assertEqual(len(recovered), 13)

    def test_ten_sources_remain_ten(self):
        self.receipt["source_ids"] = self.ids
        self.assertEqual(miner.recover_capped_manifest(self.ids, self.receipt["subject"], [self.receipt]), (self.ids, True))

    def test_subject_match_cannot_import_unrelated_rewritten_history(self):
        self.receipt["listed_ids"] = self.ids[::-1]
        self.receipt["source_ids"] = self.ids + ["d" * 40] * 7000
        self.assertEqual(miner.recover_capped_manifest(self.ids, self.receipt["subject"], [self.receipt]), (self.ids, False))

    def test_ambiguous_receipts_fail_closed(self):
        self.assertEqual(miner.recover_capped_manifest(self.ids, self.receipt["subject"], [self.receipt, self.receipt]), (self.ids, False))

    def test_duplicate_sources_are_invalid(self):
        self.receipt["source_ids"] = self.ids * 2
        with self.assertRaises(ValueError):
            miner.recover_capped_manifest(self.ids, self.receipt["subject"], [self.receipt])

if __name__ == "__main__":
    unittest.main()
