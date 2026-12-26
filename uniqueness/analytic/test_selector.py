"""Exercise the large-order selector using the existing 199 and 200 examples."""
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
spec = spec_from_file_location("optimal_leaves", HERE / "optimal_leaves.py")
selector = module_from_spec(spec)
spec.loader.exec_module(selector)


class SelectorTests(unittest.TestCase):
    def test_domain(self):
        for n in (199, 200.5):
            with self.assertRaises(ValueError):
                selector.optimal_leaves(n)

    def test_rational_search(self):
        with patch.object(selector, "exact_step", side_effect=AssertionError):
            self.assertEqual(selector.optimal_leaves(200), 25)

    def test_ambiguous_steps(self):
        # Force the ambiguity flag on either side of the known winner.
        # Keep the actual inertia calculation and the rest of the search.
        ratio = selector.leading_ratio_squared
        for forced_q in (23, 24):
            def forced_ratio(n, q):
                return Fraction(1) if q == forced_q else ratio(n, q)

            with self.subTest(q=forced_q), patch.object(
                selector, "leading_ratio_squared", forced_ratio
            ), patch.object(selector, "exact_step", wraps=selector.exact_step) as step:
                self.assertEqual(selector.optimal_leaves(200), 25)
                step.assert_called_once_with(200, forced_q)

    def test_odd_path(self):
        # Exercise inertia below 200 only on a previously certified pair.
        self.assertEqual(selector.exact_step(199, 23), 1)

    def test_ratio(self):
        # Exact ratio bounds from the n=200 row of uniqueness/winners.csv.
        lo, hi = selector.gap_bounds(200, 24, 430)
        runner_lo, runner_hi = selector.gap_bounds(200, 23, 430)
        self.assertGreater(lo, 0)
        self.assertLess(Fraction(7149800435, 7065429949), runner_lo / hi)
        self.assertLess(runner_lo / hi, runner_hi / lo)
        self.assertLess(runner_hi / lo, Fraction(436137826537, 430991226887))


if __name__ == "__main__":
    unittest.main()
