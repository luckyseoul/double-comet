"""Exact checks for the fixed constants in the double-comet uniqueness proof.

Python 3.9+. No tree, eigenvalue or order enumeration.
"""
from fractions import Fraction as F

def B(q):
    return (1 - F(1,q)) * (1 - F(1,q*q))

def check(test):
    if not test:
        raise ArithmeticError("failed proof inequality")

def main():
    # Coarse localizations at the left endpoint n=200.
    check(24**74 > 32 * 16**82)
    check(24**73 > 32 * 50**50)
    check(24**74 > 201**2)
    check(100**2 * 200**14 < 17**99)
    check(F(35**2,34) > (6+F(1,500))**2)
    # Check the two sides of each fixed leading-ratio threshold.
    exponents = (101,109,116,124,132,141,149,157,166,
                 174,183,191,200,209,218,227,236)
    check(len(exponents) == 17)
    margins = []
    for q, j in enumerate(exponents, 17):
        T = F(q,q+1)
        S = ((q+1) * B(q+1)/B(q))**2 * T**j
        margins.extend([S-1, 1-S*T])
    check(min(margins) > F(1,10000))
    print("PASS: fixed inequalities and 34 rational threshold bounds")

if __name__ == "__main__":
    main()
