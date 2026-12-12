"""Verify uniqueness among distinct balanced double comets of each order 2..200.
Run python3 -I check.py > winners.csv. Only the standard library is required.
All comparisons use rigorous rational bounds. Printed decimals are descriptive.
"""
import csv
from fractions import Fraction
from math import isqrt
import sys


def count(n, k, x, den):
    """Inertia of x/den I - A via enclosing leaf-to-root pivots.

    Eliminate k leaves at each end, then sweep the path. With pivot units
    1/S the recurrence is p <- x*S/den - S**2 / p, plus the final leaf
    correction. This is increasing on each side of zero. If zero enters
    an interval, repeat at higher precision. A true zero is impossible:
    x/den is nonintegral and each principal submatrix is integral.
    """
    if x <= 0 or x % den == 0:
        raise ValueError("expected positive noninteger test point")
    S = den << 24
    while True:
        z = x * (S//den)
        c = S*S
        lower = z + ((-k*c)//z)
        upper = z - ((k*c)//z)
        l, h = lower, upper
        neg = 0
        for i in range(n-2*k):
            if l <= 0 <= h:
                break
            neg += int(h < 0)
            if i == n-2*k-1:
                return neg
            a, b = (lower, upper) if i == n-2*k-2 else (z, z)
            l, h = a + ((-c)//l), b - (c//h)
        S <<= 64


def gap(n, k):
    # For n>=4, a path on four vertices gives two positive eigenvalues
    # by interlacing. All eigenvalues lie in [-n,n].
    power = max(1, k-1)**(n-2*k-2)
    q = 1 << (40 + power.bit_length()//2)
    left, right = 0, n*q
    if k >= 3:
        mid = isqrt(k*k*q*q//(k-1))
        rad = isqrt(q*q//power)+4
        l, h = (mid-rad)|1, (mid+rad)|1
        if l > 0 and count(n,k,l,q) >= 2 and count(n,k,h,q) == 0:
            left, right = l, h
    def root(rank):
        a, b = left, right
        while b-a > 2:
            m = ((a+b)//2)|1
            if count(n,k,m,q) >= rank:
                a = m
            else:
                b = m
        return a,b
    a,b = root(1)
    c,d = root(2)
    if a <= d:
        raise ArithmeticError((n,k))
    return Fraction(a-d,q), Fraction(b-c,q)


def main():
    out = csv.writer(sys.stdout,lineterminator="\n")
    out.writerow(["n","k","runner_k","winner_upper","other_lower","ratio_lower","ratio_upper"])
    # k=1 duplicates the path k=0; n<=5 has only one shape.
    best = None
    total = 0
    for n in range(2,201):
        ks = [0]+list(range(2,(n-2)//2+1))
        total += len(ks)
        if len(ks) == 1:
            out.writerow([n,0,"","","","",""])
            continue
        rows = sorted((gap(n,k), k) for k in ks)
        ((a,b),k), ((c,d),j) = rows[:2]
        if b >= c or any(d >= pair[0] for pair,_ in rows[2:]):
            raise ArithmeticError(("overlap",n))
        if best is None or d/a < best[0]:
            if best is not None and d/a >= best[1]:
                raise ArithmeticError("ambiguous ratio")
            best = d/a, c/b, n
        elif c/b <= best[0]:
            raise ArithmeticError("ambiguous ratio")
        out.writerow([n,k,j,b,c,c/b,d/a])
        if n in [44,179,199,200]:
            print(n,k,j,float(a),float(c/b),float(d/a),file=sys.stderr,flush=True)
    print("PASS 2..200. Distinct shapes:",total,"Closest ratio at order:",best[2],file=sys.stderr)


if __name__ == "__main__":
    main()
