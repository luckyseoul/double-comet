"""Cross-check the reduced-path calculation against full-tree elimination."""
import csv
from decimal import Decimal
from pathlib import Path
import runpy
import unittest

ROOT = Path(__file__).resolve().parent
bench = runpy.run_path(str(ROOT / "benchmark.py"))
count = runpy.run_path(str(ROOT / "verify.py"))["count"]


def full_tree(n, k):
    t = ((),)*k
    for _ in range(n-2*k-2):
        t = (t,)
    return ((),)*k + (t,)


class Check(unittest.TestCase):
    def test_sturm(self):
        for k in range(1, 7):
            for ell in range(2, 12):
                t = full_tree(ell+2*k, k)
                for x in range(1, 80, 2):
                    self.assertEqual(bench["above"](x, 16, k, ell), count(t, x, 16))

    def test_endpoints(self):
        for n, k in bench["CASES"] + [(4, 1), (8, 3), (21, 5), (33, 1)]:
            a, b, c, d, q = bench["intervals"](n, k)
            t = full_tree(n, k)
            self.assertTrue(0 < c < d < a < b)
            self.assertEqual([count(t, x, q) for x in (c, d, a, b)], [2, 1, 1, 0])

    def test_transcript(self):
        with (ROOT / "data" / "certificates.csv").open() as src:
            rows = list(csv.DictReader(src))
        self.assertEqual(len(rows), len(bench["CASES"]))
        for row, pair in zip(rows, bench["CASES"]):
            self.assertEqual((int(row["n"]), int(row["k"])), pair)
            self.assertEqual(tuple(int(row[k]) for k in
                             ("lower_num", "upper_num", "denominator")),
                             bench["certificate"](*pair))
        g = bench["reference"](60, 10)
        self.assertTrue(Decimal("6.49897350318e-19") < g < Decimal("6.49897350319e-19"))

    def test_unit_gap(self):
        for k in (1, 2, 20):
            lo, hi, den = bench["certificate"](2*k+2, k)
            self.assertTrue(lo < den < hi)

    def test_input(self):
        for pair in [(20, 10), (0, 0), (5, -1)]:
            with self.assertRaises(ValueError):
                bench["certificate"](*pair)

    def test_projection(self):
        try:
            import numpy  # noqa: F401
        except ImportError:
            self.skipTest("NumPy not installed")
        for n, k in bench["CASES"]:
            gap, _, _, residual, projected, pres = bench["diagnostics"](n, k)
            self.assertGreaterEqual(gap, 0)
            self.assertLess(max(residual, projected, pres), 1e-11)


if __name__ == "__main__":
    unittest.main()
