"""Optional. Give the path to the original verify.py as the sole argument."""
from fractions import Fraction
from pathlib import Path
from runpy import run_path
import sys

gap = run_path(str(Path(__file__).with_name("check.py")))["gap"]
v = run_path(sys.argv[1])
B = v["B"]
keys = joins = 0
for n in range(21, 44):
    u, k = v["comparator"](n)
    _, hi = gap(n, k)
    if hi >= Fraction(u, B):
        raise ArithmeticError("expected tighter trial bound")
    tighter = v["ceil"](B*hi.numerator, hi.denominator)
    cases = v["collect"](n, tighter)
    keys += len(cases)
    joins += v["finish"](tighter, cases)
print(keys, joins)
