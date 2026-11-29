import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from analyze_recommendation_cohort import load, summarize


class CohortTests(unittest.TestCase):
    def test_complete(self):
        result = summarize(*load())
        self.assertEqual(result["public_posts"], 3)
        self.assertEqual(result["evidence_counts"]["outcome_evidence"], {"unknown": 3})
        self.assertEqual(result["implementation_rate"], "not_estimated")

    def test_missing(self):
        rows, refs = load()
        with self.assertRaises(ValueError):
            summarize(rows[:2], refs)

    def test_duplicate(self):
        rows, refs = load()
        with self.assertRaises(ValueError):
            summarize([rows[0], rows[0], rows[2]], refs)

    def test_outside_month(self):
        rows, refs = load()
        rows[0]["posted_at"] = "2024-10-01"
        with self.assertRaises(ValueError):
            summarize(rows, refs)

    def test_unreviewed_source(self):
        rows, refs = load()
        rows[0]["followup_sources"] = "S999"
        with self.assertRaises(ValueError):
            summarize(rows, refs)

    def test_unknown_is_not_failure(self):
        rows, refs = load()
        rows[0]["outcome_evidence"] = "failed"
        with self.assertRaises(ValueError):
            summarize(rows, refs)
