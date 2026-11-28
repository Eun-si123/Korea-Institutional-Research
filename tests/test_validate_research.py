"""Structural-validator regression tests using isolated fixture copies."""
import contextlib
import csv
import importlib.util
import io
import pathlib
import shutil
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("validate_research", ROOT / "scripts/validate_research.py")
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)

class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = pathlib.Path(self.temp.name) / "fixture"
        shutil.copytree(ROOT, self.root, ignore=shutil.ignore_patterns(".git", "__pycache__", ".venv"))
        self.old_root = validator.ROOT
        validator.ROOT = self.root
        self.addCleanup(setattr, validator, "ROOT", self.old_root)

    def edit(self, name, mutate):
        path = self.root / name
        with path.open(encoding="utf-8", newline="") as f:
            rows = list(csv.reader(f))
        mutate(rows)
        with path.open("w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerows(rows)

    def check_invalid(self, name, mutate, error):
        self.edit(name, mutate)
        with self.assertRaisesRegex(ValueError, error):
            validator.main()

    def test_current_repository_valid(self):
        with contextlib.redirect_stdout(io.StringIO()):
            validator.main()

    def test_duplicate_id(self):
        self.check_invalid("evidence/sources.csv", lambda r: r.append(r[1][:]), "bad column count or ID")

    def test_missing_source(self):
        self.check_invalid("evidence/observations.csv", lambda r: r[1].__setitem__(1, "S999"), "Invalid observation metadata")

    def test_unreviewed_source(self):
        self.check_invalid("evidence/sources.csv", lambda r: next(x for x in r if x[0] == "S007").__setitem__(4, "candidate"), "Unreviewed observation source")

    def test_invalid_date(self):
        self.check_invalid("evidence/observations.csv", lambda r: r[1].__setitem__(2, "2026-02-30"), "Invalid observation date")

    def test_nonfinite_number(self):
        def mutate(rows):
            row = next(r for r in rows[1:] if r[5])
            row[5] = "NaN"
        self.check_invalid("evidence/observations.csv", mutate, "Non-finite observation")

    def test_missing_population(self):
        def mutate(rows):
            row = next(r for r in rows[1:] if r[5])
            row[7] = ""
        self.check_invalid("evidence/observations.csv", mutate, "Missing unit or population")

    def test_broken_link(self):
        (self.root / "BROKEN.md").write_text("[missing](missing.md)", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Missing local link"):
            validator.main()

if __name__ == "__main__":
    unittest.main()
