from unittest import TestCase
import csv
from build_stress import ROOT, build, tail, water


class Stress(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = build()

    def test_history(self):
        self.assertEqual(len(self.d["hist"]), 30)
        self.assertEqual(
            self.d["hist"]["1998"], ["ph", "fiji", "canal", "mex", "ea", "jp"]
        )
        self.assertEqual(self.d["hist"]["2016"], ["in"])
        self.assertEqual(sum(map(len, self.d["hist"].values())), 13 * 3)
        self.assertNotIn("au", sum(self.d["hist"].values(), []))

    def test_extremes(self):
        self.assertEqual(len(self.d["stress"]), 14)
        self.assertEqual(self.d["stress"]["canal"]["cut"], "≤ 11.95 mm")
        self.assertEqual(self.d["stress"]["in"]["cut"], "≥ 25.65 °C")
        with self.assertRaises(AssertionError):
            tail([2] * 29, True)

    def test_water(self):
        self.assertEqual(self.d["budgets"]["th"][-1][2], -10.17)
        self.assertEqual(self.d["budgets"]["id"][-1][2], 110.6)
        self.assertEqual(len(self.d["budgets"]), 15)
        with self.assertRaises(AssertionError):
            water([dict(weeks=[[-999, 2, 3]] * 4)])

    def test_tables(self):
        for path, n in [
            ("Stress-checks.csv", 17),
            ("History.csv", 30),
            ("December-water.csv", 60),
        ]:
            with (ROOT / path).open(encoding="utf-8-sig") as f:
                rows = list(csv.reader(f))
                self.assertEqual(len(rows), n + 1)
                self.assertTrue(all(len(r) == len(rows[0]) for r in rows))
