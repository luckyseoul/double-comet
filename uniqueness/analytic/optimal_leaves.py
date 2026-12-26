"""Exact leaf count for one specified order n >= 200. Python 3.9+, no packages.

The theorem in double-comet-uniqueness.pdf ensures strict comparisons in
the localization interval. For an ambiguous step we use dyadic inertia.
"""
from fractions import Fraction
from math import isqrt
from argparse import ArgumentParser


def B(q):
    return Fraction((q-1)*(q*q-1), q**3)


def leading_ratio_squared(n, q):
    A = n-2*q-4
    return ((q+1)*B(q+1)/B(q))**2 * Fraction(q, q+1)**A


def above(n, q, a, b):
    """Inertia of the compressed path at positive nonintegral a/b."""
    if a <= 0 or a % b == 0:
        raise ArithmeticError("probe must be positive and nonintegral")
    # Leading determinants of b*(a/b I - adjacency), D_0=1, D_1=a.
    # A zero determinant would make a/b an algebraic integer.
    prev, cur, changes = 1, a, 0
    ell = n-2*q-2
    for edge in range(ell+1):
        w2 = q+1 if edge in (0, ell) else 1
        prev, cur = cur, a*cur - b*b*w2*prev
        if not cur:
            raise ArithmeticError("zero pivot")
        changes += (prev < 0) != (cur < 0)
        if changes >= 2:
            return 2  # only ranks 1 and 2 are queried
    return changes


def gap_bounds(n, q, bits):
    """Return strict lower and upper bounds for the gap on a dyadic grid."""
    b = 1 << bits
    A = n-2*q-4
    center = isqrt(((q+1)**2 * b*b)//q)
    # Both roots are within 2r/sqrt(q) = 2*q**(-A/2) of F(q).
    radius = 2*isqrt((b*b)//q**A) + 4
    left, right = center-radius, center+radius
    if above(n, q, left, b) != 2 or above(n, q, right, b) != 0:
        raise ArithmeticError("invalid initial enclosure")

    def floor_root(rank):
        lo, hi = left, right
        while hi-lo > 1:
            mid = (hi+lo)//2
            if above(n, q, mid, b) >= rank:
                lo = mid
            else:
                hi = mid
        return lo

    delta = floor_root(1)-floor_root(2)
    return Fraction(delta-1, b), Fraction(delta+1, b)


def exact_step(n, q):
    """Sign of g_n(q+1) - g_n(q) by direct certified enclosures."""
    bits = max((x**(n-2*x-4)).bit_length() for x in (q,q+1))//2 + 16
    while True:
        lo, hi = gap_bounds(n, q, bits)
        low, high = gap_bounds(n, q+1, bits)
        if low >= hi:
            return 1
        if high <= lo:
            return -1
        bits *= 2


def optimal_leaves(n):
    if not isinstance(n, int) or n < 200:
        raise ValueError("the proof applies to integers n >= 200")
    left, right = 17, n//4-2
    tol = Fraction(8, n**6)
    while left < right:
        q = (left+right)//2
        ratio = leading_ratio_squared(n, q)
        if abs(ratio-1) <= tol:
            return q+1 if exact_step(n, q) > 0 else q+2
        if ratio > 1:
            right = q
        else:
            left = q+1
    return left+1


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("n", type=int, help="one order, at least 200")
    print(optimal_leaves(parser.parse_args().n))
