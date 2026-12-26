# Uniqueness of the minimum-gap double comet

[Proof (PDF)](double-comet-uniqueness.pdf) · [LaTeX](double-comet-uniqueness.tex) · [Selector](optimal_leaves.py) · [Threshold checks](check_thresholds.py) · [Tests](test_selector.py)

For every integer $n\ge 200$, the note proves that one leaf count $k$ minimizes the adjacency gap of $C(k,n-2k)$. The conclusion for all trees uses [Cai, Chen and Zhang, Theorem 1.2](https://arxiv.org/abs/2610.02913v1). The proof within the balanced family is independent of the [finite certificate](../winners.csv).

## Where to check the proof

1. Sections 1–2 derive the symmetric and antisymmetric endpoint equations, bound the log error and localize every minimum.
2. Section 3 proves strict discrete convexity on that interval. This leaves one possible flat step. A fixed table of 34 rational inequalities excludes a tie for $17\le q=k-1\le33$.
3. Section 4 treats $q\ge34$. Under a hypothetical tie, the number of eigenvalues outside $[-2,2]$ in each transformed pair agrees **for every automorphism** of the common splitting field. A norm argument excludes irreducible factors supported entirely inside the band after zero roots are removed.
4. Section 5 contradicts this identity using orbit sizes. For odd paths, the squared eigenvalues suffice. For even paths the symmetric polynomial may split. The proof handles both split polynomials by recovering stabilizers, and the mixed case by counting cosets inside a stabilizer. No independence of the two fields or conjugates is assumed.

**Review status.** Three independent AI reviewers challenged the analytic estimates, selector, conjugate separation, norm argument and orbit cases. They found no blocking issue. The note spells out how conjugation acts on squared eigenvalues and gives the coset bound explicitly. External mathematical review is pending. The scripts verify the rational inequalities and implementation. They do not certify the Galois argument.

## Run from this directory

Python 3.9 or later with the standard library suffices.

    python3 -I check_thresholds.py
    python3 -I test_selector.py -v
    python3 -I optimal_leaves.py 200

The last command prints **25**, the winning leaf count per hub. Supply one integer order at least 200. The tests exercise the rational search, force both fallback directions with real inertia calculations at 200, and compare the runner-up ratio with the existing certificate. At 199 the tests use only the low-level comparison on a previously certified odd-path pair.

## How the exact fallback works

The selector binary-searches the interval from (5). It uses the squared leading ratios from (6), with at most one ambiguous adjacent pair. That pair is resolved by bounding both gaps using inertia of the compressed weighted path.

For grid denominator $b$, the two roots lie within $2b q^{-A/2}$ grid units of $b F(q)$ by Section 2. The code rounds the center down and pads the radius. Since the initial denominator satisfies $b\ge 2^{15}q^{A/2}$ and the radius is $2\lfloor b q^{-A/2}\rfloor+4$, every probe is within $3q^{-A/2}$ of $F(q)$ in eigenvalue units. This is less than the distance to any integer. Indeed $F(q)^2=q+2+1/q$ gives a distance of at least $1/(q(2F(q)+1))$ for the nearest integer, and $q\ge17$, $A\ge100$. Both endpoint counts are checked.

For the compressed path $T$, let $D_j$ be the leading determinant of order $j$ of $a I-b T$. Then $D_0=1$, $D_1=a$, and

$$
D_{j+1}=aD_j-b^2 w_j^2 D_{j-1}.
$$

Each squared edge weight is 1 or $k$. The recurrence gives monic integer characteristic polynomials before scaling, so a nonintegral rational probe cannot give a zero pivot. The sign changes count eigenvalues above $a/b$ by symmetric elimination. Only the first two changes matter. Subtracting the root brackets bounds the gap. The no-tie proof on the search interval guarantees termination. Large orders may require substantial time and memory.

## Typeset

    pdflatex -halt-on-error double-comet-uniqueness.tex
    pdflatex -halt-on-error double-comet-uniqueness.tex
