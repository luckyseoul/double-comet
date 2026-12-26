# Uniqueness of the minimum-gap double comet

## Analytic proof from 200 onward

The [companion note](analytic/double-comet-uniqueness.pdf) proves uniqueness of the optimal leaf count within the balanced family for every n ≥ 200. Applying the structural theorem of [Cai, Chen and Zhang](https://arxiv.org/abs/2610.02913) gives uniqueness among all trees in that range. The argument is independent of the finite calculation below. See the [proof guide, checks and exact selector](analytic/README.md).

## Finite certificate through 200

A Gemini-assisted review suggested checking uniqueness at each size. This implementation compares the gaps independently within the balanced double-comet family. Extending the conclusion to all trees uses the structural result in the [research draft](../double-comet.pdf).

Run from the repository root with Python 3.9 or later. Only the standard library is needed.

    python3 -I uniqueness/check.py > rerun-winners.csv
    cmp uniqueness/winners.csv rerun-winners.csv

[Download the results](winners.csv). For each order n from 2 to 200, include the path as k=0. Omit k=1 because it is the same path. Each k from 2 to floor((n−2)/2) gives a distinct shape with maximum degree k+1. There are 9,803 shapes in total, including the four orders with only one shape. Each of the 199 orders has exactly one winning isomorphism type.

## Why the arithmetic certifies the comparison

The adjacency matrix is A. At a positive nonintegral dyadic number t, eliminate the leaves first in tI−A. They all have positive pivots. The remaining path has diagonal t−k/t at both ends and t inside, with −1 on the neighboring off-diagonals. Elimination now subtracts the reciprocal of the previous pivot at each step. The number of negative pivots equals the number of eigenvalues of A above t by inertia. A zero pivot would force t to be a root of a monic integer polynomial from a principal submatrix. A nonintegral rational cannot be such a root.

The recurrence uses intervals on a scaled integer grid. On either side of zero the negative reciprocal is increasing, so outward rounding encloses every pivot. If a pivot interval contains zero, the program increases precision and restarts. In the narrow initial bracket both endpoint counts are tested. The fallback interval uses positivity of the second eigenvalue by interlacing an induced four-vertex path, and the maximum-degree upper bound. Only n at least 6 requires numerical comparisons.

Strict disjoint bounds separate the winner and runner-up from their competitors. The CSV gives the winning k, runner-up k, an upper bound on the winning gap, a lower bound on all other gaps and bounds for the runner-up gap divided by the winning gap. Comparisons use rational numbers throughout. Decimal diagnostics on standard error are illustrative only. At n=179 the ratio lies between 1.00006654456 and 1.00006654458. It is the closest race across all tested orders with multiple shapes.

## Optional comparator sensitivity test

Run from the repository root.

    python3 -I uniqueness/compare.py verify.py

This reuses the [main verifier](../verify.py) for orders 21–43, changing only its trial upper bound to the certified upper endpoint rounded upward on the original grid. It gives 1,410 keys and 50,931 joins. The [original run](../results.txt) gives 1,460 and 54,491. Both exclude the same competing shapes. The counts measure work performed by the verifier. Multiple joins can describe the same tree.

The finite certificate ends at 200. Both the calculation and the companion note are AI-assisted and await external review.
