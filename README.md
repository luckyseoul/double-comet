# The double-comet conjecture for trees

[Structural draft](double-comet.pdf) · [Uniqueness proof](uniqueness/analytic/double-comet-uniqueness.pdf) · [See the winning shapes](uniqueness/winners.csv) · [Run the benchmark](benchmark.py) · [LaTeX source](double-comet.tex)

Take 21 dots and 20 links. Connect all the dots without making a loop. Mathematicians call the result a **tree**. Which arrangement makes its two largest eigenvalues as close as possible?

**Put five leaves at each end of an 11-dot path.** The gap between those two numbers shrinks to about **1/44 of the gap for a straight path**.

![Three trees with 21 vertices. The star has gap 4.472136, the path 0.060657 and the balanced double comet 0.001373.](visuals/shapes.svg)

The two orange dots are the **hubs**. Each has the same number of extra dots, called **leaves**, attached to it. That symmetry gives the shape its name, a **balanced double comet**.

## What do those numbers mean?

Give each dot a score, which can be positive or negative. In one round, every dot replaces its score with the sum of its neighbors’ scores, all at once.

Some patterns come back exactly the same except that every score has been multiplied by the same number. That multiplier is an **eigenvalue**. The difference between the two largest multipliers is the **adjacency spectral gap**.

![In the two leading patterns, the scores on the 11-dot path are strong at the ends and weak near the middle. The multipliers are 2.50068351 and 2.49931018.](visuals/modes.svg)

Read each plot from the left hub to the right hub. In the first pattern the hubs agree. In the second they have opposite signs. Scores get so small near the middle that changing the sign on one side barely affects the multiplier. That helps explain the near tie.

## What the paper adds

Jovović, Koledin and Stanić [1] asked whether a balanced double comet always achieves the smallest gap. They checked trees with up to 20 vertices. Cai, Chen and Zhang [2] proved that **every** minimizing tree has this shape from 200 vertices onward.

**The [draft](double-comet.pdf) addresses the missing 21–199 vertices.** Its argument combines inequalities with exact computation to rule out every other shape in that range. Independent review is pending.

## How many leaves should you use?

With a fixed number of dots, adding a leaf to each end costs two dots from the path. The best trade-off changes in steps. For the smallest trees, the path itself wins. We count that as zero added leaves.

![Staircase of winning leaf counts per hub, rising from zero at 2 through 8 vertices to 5 at 21, 14 at 100, 23 at 179 and 25 at 200.](visuals/leaves.svg)

A [separate check](uniqueness/README.md) compared **9,803 distinct balanced double comets** across all 199 sizes from 2 through 200. Each size had exactly one winning shape, ignoring how the dots are named.

The closest race by percentage came at **179 vertices**. A 133-dot path with 23 leaves per end beat a 135-dot path with 22 leaves per end. The runner-up’s gap was just **0.00665%** larger.

**From 200 vertices onward**, a [companion proof](uniqueness/analytic/double-comet-uniqueness.pdf) shows that exactly one leaf count wins. The path equations narrow a possible tie to neighboring counts. An exact tie would mean that whenever we apply the same algebraic conjugation to both leading pairs, the same number of entries in each pair land outside the interval [−2, 2]. Shortening the path by two makes that impossible. The argument uses no additional census. External review is pending.

The [exact selector](uniqueness/analytic/README.md) returns the winning number of leaves per hub for any given tree size of 200 or more. For example, running `python3 -I uniqueness/analytic/optimal_leaves.py 200` gives **25**.

## Why it matters for computers

![From 6 to 200 vertices the smallest gap falls from about 0.55 to about 7 times ten to the minus 103. The vertical scale is logarithmic.](visuals/gaps.svg)

At just [60 vertices](data/double-comet.svg), the gap is about **6.5 × 10⁻¹⁹**. In our test, two widely used numerical libraries, NumPy and SciPy, both reported **zero** in standard double precision. The answer can vary with the machine and software.

That makes this family useful for testing numerical software. A computer can even rank one hub far above its identical twin. In the 60-vertex example, using both leading patterns together restored the symmetry, even though the calculation still could not resolve the gap.

## Explore the results

<details>
<summary><strong>Run the 60-vertex example and compare solvers</strong></summary>

The two arguments to --case are the total number of vertices n and the number of leaves per hub k. The default backend uses only the Python standard library. Omitting the case runs all six examples. Output is CSV.

~~~sh
python3 -I benchmark.py --case 60 10
python3 -I benchmark.py --case 60 10 --backend numpy
python3 -I test_benchmark.py -v
~~~

Install NumPy or SciPy for CPU experiments. For the optional GPU path use an existing CuPy installation compatible with your GPU runtime. The exact calculation and diagnostics run on the CPU. CuPy runs the dense symmetric eigensolve on the GPU. No GPU run is included here.

~~~sh
python3 -I benchmark.py --backend numpy --dtype float32
python3 -I benchmark.py --backend scipy --dtype float64
python3 -I benchmark.py --backend cupy --dtype float64
~~~

### What to look for

On one x86-64 machine with Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0, both binary64 solvers returned a tie at 60 vertices. The benchmark measures accuracy. Results vary with the solver and platform. A nearly repeated eigenvalue permits large changes in individual eigenvectors even with tiny residuals.

| n | k | Certified gap, rounded | NumPy binary64 |
|---:|---:|---:|---:|
| 20 | 4 | 2.43915e−3 | 2.43915e−3 |
| 40 | 7 | 3.72194e−10 | 3.72194e−10 |
| 50 | 9 | 2.44804e−14 | 2.44249e−14 |
| 60 | 10 | 6.49897e−19 | 0 |
| 100 | 14 | 9.43285e−40 | 4.44089e−16 |
| 198 | 25 | 1.68012e−101 | 2.66454e−15 |

These are selected stress cases. At 198 vertices the benchmark uses 25 leaves per end, while the winning shape uses 24. See [NumPy 32](data/numpy32.csv), [NumPy 64](data/numpy64.csv), [SciPy 32](data/scipy32.csv) and [SciPy 64](data/scipy64.csv).

**Gap certificates.** The script eliminates the leaves and counts sign changes of leading path determinants with arbitrary-precision integers. It bisects for both eigenvalues until the gap interval has relative width below 10⁻¹⁶. The exact CSV records strict lower and upper numerators over a common denominator. Decimal estimates use the midpoint. The tests independently check the interval endpoints using full-tree elimination in verify.py and cross-check 2,400 additional test points.

**Centrality.** Hub imbalance is |v₁ − v₂| / (|v₁| + |v₂|) at the two hubs. A symmetric Perron vector scores zero. Compare the raw result with the normalized projection of the sum of the two hub basis vectors onto the computed leading two-dimensional subspace. On this family the second mode is antisymmetric, so the projection selects the symmetric mode. In the 60-node NumPy binary64 sample, imbalance fell from 1 to 6.14e−16. The gap was still unresolved. Both residuals use the Euclidean norm of Av − λv with the computed leading eigenvalue. Diagnostics use binary64.

**Relaxation.** For positive Perron vector x and D = diag(x), the continuous-time Markov generator D⁻¹AD − λ₁I has relaxation time 1/(λ₁ − λ₂). This gives about 1.54e18 time units at 60 vertices. The theorem would identify the slowest tree shape under precisely these rates. A unit-rate process has a different objective, λ₁/(λ₁ − λ₂). The example does not predict packet latency or ordinary network throughput.

</details>

<details>
<summary><strong>Reproduce the proof calculations, check uniqueness and rebuild the charts</strong></summary>

Run from the repository root with Python 3.9 or later. No Python packages, external data, network access or floating-point eigenvalue routines are required.

    sha256sum -c SHA256SUMS
    python3 -I verify.py > rerun-main.txt
    cmp results.txt rerun-main.txt
    python3 -I small.py > rerun-small.txt
    cmp small.txt rerun-small.txt
    python3 -I stress.py > rerun-stress.txt
    cmp stress.txt rerun-stress.txt

* verify.py implements Sections 1–4 for the missing orders. Column k is the trial comparator and does not certify the best leaf count. A key records the smaller off-path count, excess, center type and both path distances. Joins need not be nonisomorphic. A zero count of keys means the inequalities ruled out all remaining competitors.
* small.py loads the inertia routine from verify.py and exhausts centroid-rooted trees on 2 through 20 vertices. Counts concern centroid rootings, which can repeat an unrooted type. This check reproduces the previously known small cases.
* stress.py is optional. It runs a variant of the same verifier on 21 through 43 with four times wider intervals and the preliminary balanced-product rejection tests disabled. It retains the individual path checks and the branch bound. This tests sensitivity to pruning and does not constitute independent verification.
* The argument for n at least 200 in Sections 5–6 is analytic.

The exact checks throw an exception if an inequality fails or a zero pivot occurs. Require both a successful exit and the final PASS line. To build the note, run pdflatex twice on double-comet.tex with a standard TeX Live installation.

To check the fixed inequalities and run the selector tests for the [companion proof](uniqueness/analytic/README.md), use the following commands.

    python3 -I uniqueness/analytic/check_thresholds.py
    python3 -I uniqueness/analytic/test_selector.py -v

To reproduce the separate [uniqueness check](uniqueness/README.md) and regenerate the four diagrams from the results, run the commands below. The comparison uses rational bounds. Only the drawings and decimal labels use rounded values.

    python3 -I uniqueness/check.py > rerun-winners.csv
    cmp uniqueness/winners.csv rerun-winners.csv
    python3 -I visuals/draw.py
    sha256sum -c SHA256SUMS

</details>

## Sources

1. I. Jovović, T. Koledin and Z. Stanić, Trees with small spectral gap, Ars Mathematica Contemporanea 14 (2018), 197–207. https://doi.org/10.26493/1855-3974.992.68d
2. D. Cai, Z. Chen and X.-D. Zhang, A finite threshold for the double-comet conjecture, 2026. https://arxiv.org/abs/2610.02913v1

The drafts and computations were prepared with AI assistance. External review is pending.
