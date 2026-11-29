import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from analyze_agricultural_safety import analyze, load


class AgriculturalSafetyTests(unittest.TestCase):
    def test_published_series(self):
        r = analyze(load())
        self.assertEqual(r["annual_values_checked"], 30)
        self.assertEqual(r["categories_checked"], 14)
        self.assertEqual(r["fatalities_2024"], 297)
        self.assertEqual(r["lowest_reported_rate_year"], 2021)

    def test_wrong_rate(self):
        rows = load()
        next(r for r in rows if r["source_id"] == "S-PR1-001" and r["unit"] == "‱")["value"] = "9"
        with self.assertRaisesRegex(ValueError, "rate mismatch"):
            analyze(rows)

    def test_missing_year(self):
        rows = [r for r in load() if not (r["source_id"] == "S-PR1-001" and r["date"] == "2015")]
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            analyze(rows)

    def test_category_total(self):
        rows = load()
        next(r for r in rows if r["source_id"] == "S-PR1-005")["value"] = "83"
        with self.assertRaisesRegex(ValueError, "total mismatch"):
            analyze(rows)

    def test_zero_denominator(self):
        rows = load()
        next(r for r in rows if r["source_id"] == "S-PR1-001" and "가입자" in r["claim"])["value"] = "0"
        with self.assertRaisesRegex(ValueError, "Invalid counts"):
            analyze(rows)
