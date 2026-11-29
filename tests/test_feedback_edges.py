import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from validate_feedback_edges import load, validate


class EdgeTests(unittest.TestCase):
    def test_current_register(self):
        rows, reviewed = load()
        self.assertEqual(sum(validate(rows, reviewed).values()), len(rows))
        self.assertGreater(validate(rows, reviewed)["untested"], 0)

    def test_duplicate(self):
        rows, reviewed = load()
        with self.assertRaises(ValueError):
            validate(rows + [rows[0]], reviewed)

    def test_unreviewed_source(self):
        rows, reviewed = load()
        rows[0]["source_ids"] = "S999"
        with self.assertRaises(ValueError):
            validate(rows, reviewed)

    def test_unsupported_claim(self):
        rows, reviewed = load()
        rows[0]["source_ids"] = ""
        with self.assertRaises(ValueError):
            validate(rows, reviewed)

    def test_untested_must_not_claim_evidence(self):
        rows, reviewed = load()
        rows[0]["evidence_status"] = "untested"
        with self.assertRaises(ValueError):
            validate(rows, reviewed)

    def test_missing_alternative(self):
        rows, reviewed = load()
        rows[0]["alternative_explanation"] = ""
        with self.assertRaises(ValueError):
            validate(rows, reviewed)
