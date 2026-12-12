# The double-comet conjecture for trees

[Read the paper](double-comet.pdf) · [LaTeX](double-comet.tex) · [Exact certificates](data/certificates.csv) · [Benchmark](benchmark.py)

![The balanced double comet C(10,40) and a binary64 example](data/double-comet.svg)

A balanced double comet C(k, ℓ) has a path on ℓ vertices and k leaves at each end. The draft argues that **every tree minimizing the difference between the two largest adjacency eigenvalues at fixed order has this shape**. The contribution is the range 21–199. Jovović, Koledin and Stanić checked 2–20. Cai, Chen and Zhang proved the case of at least 200 vertices. We include checks or arguments for both outer ranges. Independent review is pending.

## Try the 60-vertex example

The two arguments to --case are total order n and leaves per hub k. The default backend uses only the Python standard library. Omitting the case runs all six examples. Output is CSV.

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

The examples are selected stress cases. The code makes no claim that each k is optimal. See [NumPy 32](data/numpy32.csv), [NumPy 64](data/numpy64.csv), [SciPy 32](data/scipy32.csv) and [SciPy 64](data/scipy64.csv).

**Gap certificates.** The script eliminates the leaves and counts sign changes of leading path determinants with arbitrary-precision integers. It bisects for both eigenvalues until the gap interval has relative width below 10⁻¹⁶. The exact CSV records strict lower and upper numerators over a common denominator. Decimal estimates use the midpoint. The tests independently check the interval endpoints using full-tree elimination in verify.py and cross-check 2,400 additional test points.

**Centrality.** Hub imbalance is |v₁ − v₂| / (|v₁| + |v₂|) at the two hubs. A symmetric Perron vector scores zero. Compare the raw result with the normalized projection of the sum of the two hub basis vectors onto the computed leading two-dimensional subspace. On this family the second mode is antisymmetric, so the projection selects the symmetric mode. In the 60-node NumPy binary64 sample, imbalance fell from 1 to 6.14e−16. The gap was still unresolved. Both residuals use the Euclidean norm of Av − λv with the computed leading eigenvalue. Diagnostics use binary64.

**Relaxation.** For positive Perron vector x and D = diag(x), the continuous-time Markov generator D⁻¹AD − λ₁I has relaxation time 1/(λ₁ − λ₂). This gives about 1.54e18 time units at 60 vertices. The theorem would identify the slowest tree shape under precisely these rates. A unit-rate process has a different objective, λ₁/(λ₁ − λ₂). The example does not predict packet latency or ordinary network throughput.

## Reproduce the proof
Run from the extracted directory with Python 3.9 or later. No Python packages, external data, network access or floating-point eigenvalue routines are required.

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

## Sources

1. I. Jovović, T. Koledin and Z. Stanić, Trees with small spectral gap, Ars Mathematica Contemporanea 14 (2018), 197–207. https://doi.org/10.26493/1855-3974.992.68d
2. D. Cai, Z. Chen and X.-D. Zhang, A finite threshold for the double-comet conjecture, 2026. https://arxiv.org/abs/2610.02913v1

The draft and computations were prepared with AI assistance. Independent review is pending.
