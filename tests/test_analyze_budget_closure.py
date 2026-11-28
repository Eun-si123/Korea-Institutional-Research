import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from analyze_budget_closure import load, summarize


class ClosureAnalysisTests(unittest.TestCase):
    def test_actual_source_transcription(self):
        result = summarize(load())
        self.assertEqual(result["cohort_size"], 3)
        self.assertEqual(result["zero_allocation_in_government_proposal"], 2)
        self.assertEqual(result["positive_allocation_in_government_proposal"], 1)
        self.assertEqual(result["budget_2026_mkrw"], 14458)
        self.assertEqual(result["proposal_2027_mkrw"], 3500)
        self.assertEqual(result["proposed_difference_mkrw"], -10958)
        self.assertEqual(result["final_budget_and_actual_savings"], "unverified")

    def test_missing_row_rejected(self):
        with self.assertRaises(ValueError):
            summarize(load()[:2])

    def test_duplicate_row_rejected(self):
        rows = load()
        rows[2] = rows[0].copy()
        with self.assertRaises(ValueError):
            summarize(rows)

    def test_status_conflict_rejected(self):
        rows = load()
        rows[2]["proposal_status"] = "no_allocation"
        with self.assertRaises(ValueError):
            summarize(rows)

    def test_negative_budget_rejected(self):
        rows = load()
        rows[0]["budget_2026_mkrw"] = "-1"
        with self.assertRaises(ValueError):
            summarize(rows)
