import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_branch_collisions import collisions, index


class BranchCollisionTests(unittest.TestCase):
    def test_concurrent_new_id(self):
        self.assertEqual(collisions({}, {"S084": ("a",)}, {"S084": ("b",)}), ["S084"])

    def test_one_sided_edit(self):
        self.assertEqual(collisions({"S034": ("a",)}, {"S034": ("b",)}, {"S034": ("a",)}), [])

    def test_same_edit(self):
        self.assertEqual(collisions({"S034": ("a",)}, {"S034": ("b",)}, {"S034": ("b",)}), [])

    def test_distinct_namespaces(self):
        self.assertEqual(collisions({}, {"S-PR1-001": ("a",)}, {"S-PR2-001": ("b",)}), [])

    def test_delete_vs_edit(self):
        self.assertEqual(collisions({"S034": ("a",)}, {}, {"S034": ("b",)}), ["S034"])

    def test_duplicate_row(self):
        with self.assertRaises(ValueError):
            index("id,title\nS001,a\nS001,b\n")
