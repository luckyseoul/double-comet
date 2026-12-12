"""Double-comet gap certificates and optional dense eigensolver diagnostics."""
import argparse
import csv
from decimal import Decimal, localcontext
from functools import lru_cache
from math import isqrt
import platform
import sys

CASES = [(20, 4), (40, 7), (50, 9), (60, 10), (100, 14), (198, 25)]


def length(n, k):
    if k < 1 or n < 2*k+2:
        raise ValueError("require k >= 1 and n >= 2k+2")
    return n-2*k


def above(x, scale, k, ell):
    """Count eigenvalues above positive nonintegral x/scale by Sturm signs.

    Eliminate all leaves, then take leading determinants of the path.
    Scale each leading minor by x, and the full determinant by x squared.
    """
    if x <= 0 or x % scale == 0:
        raise ValueError("invalid Sturm test point")
    b = scale**2
    end = x*x - k*b
    prev, cur = x, end
    changes = int(cur < 0)
    for j in range(1, ell):
        if j == ell-1:
            nxt = end*cur - x*b*prev
        else:
            nxt = x*cur - b*prev
        if not cur or not nxt:
            raise ArithmeticError("zero determinant")
        changes += int((cur < 0) != (nxt < 0))
        prev, cur = cur, nxt
    return changes


@lru_cache(None)
def intervals(n, k):
    """Return disjoint certified intervals for the two leading eigenvalues."""
    ell = length(n, k)
    power = max(1, k-1)**(ell-2)
    bits = 80 + power.bit_length()//2
    while True:
        scale = 1 << bits

        # Try a narrow bracket first. Trust it only after both inertia tests.
        left, right = 0, (isqrt(n)+1)*scale
        if k >= 3:
            center = isqrt(k*k*scale**2//(k-1))
            width = isqrt(scale**2//power)+2
            l, h = (center-width) | 1, (center+width) | 1
            if l > 0 and above(l, scale, k, ell) >= 2 and above(h, scale, k, ell) == 0:
                left, right = l, h

        def enclose(rank):
            # Both top roots are positive by interlacing a four-vertex path.
            a, b = left, right
            while b-a > 2:
                x = ((a+b)//2) | 1
                if above(x, scale, k, ell) >= rank:
                    a = x
                else:
                    b = x
            return a, b

        a, b = enclose(1)
        c, d = enclose(2)
        lo, hi = a-d, b-c
        if lo > 0 and (hi-lo)*10**16 < lo:
            return a, b, c, d, scale
        bits *= 2


def certificate(n, k):
    """Return integer lo,hi,den with lo/den < gap < hi/den."""
    a, b, c, d, scale = intervals(n, k)
    return a-d, b-c, scale


def reference(n, k):
    lo, hi, den = certificate(n, k)
    with localcontext() as ctx:
        ctx.prec = 30
        return Decimal(lo+hi) / (2*den)


def adjacency(n, k, np, dtype):
    ell = length(n, k)
    mat = np.zeros((n, n), dtype=dtype)
    for i in range(ell-1):
        mat[i, i+1] = mat[i+1, i] = 1
    for j in range(ell, n):
        hub = 0 if j < ell+k else ell-1
        mat[hub, j] = mat[j, hub] = 1
    return mat


def diagnostics(n, k, backend="numpy", dtype="float64"):
    import numpy as np
    mat = adjacency(n, k, np, dtype)
    if backend == "numpy":
        w, V = np.linalg.eigh(mat)
    elif backend == "scipy":
        from scipy.linalg import eigh
        w, V = eigh(mat, driver="evr")
    elif backend == "cupy":
        import cupy as cp
        import cupyx
        with cupyx.errstate(linalg="raise"):
            w, V = cp.linalg.eigh(cp.asarray(mat))
        w, V = cp.asnumpy(w), cp.asnumpy(V)
    else:
        raise ValueError(backend)
    if not np.isfinite(w).all() or not np.isfinite(V).all():
        raise ArithmeticError("nonfinite solver result")
    # Diagnose on the CPU in binary64, including for binary32 inputs.
    gap = float(w[-1]) - float(w[-2])
    mat, V = mat.astype(float), V.astype(float)
    j = length(n, k)-1
    raw = V[:, -1]
    block = V[:, -2:]
    projected = block @ (block[0] + block[j])
    projected /= np.linalg.norm(projected)

    def imbalance(v):
        return abs(v[0]-v[j]) / (abs(v[0])+abs(v[j]))

    def residual(v):
        return np.linalg.norm(mat @ v - float(w[-1])*v)

    return (gap, abs(Decimal.from_float(gap)/reference(n, k)-1), imbalance(raw),
            residual(raw), imbalance(projected), residual(projected))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--case", nargs=2, type=int, action="append", metavar=("N", "K"))
    ap.add_argument("--backend", choices=["exact", "numpy", "scipy", "cupy"],
                    default="exact")
    ap.add_argument("--dtype", choices=["float32", "float64"], default="float64")
    args = ap.parse_args()
    writer = csv.writer(sys.stdout, lineterminator="\n")
    fields = ["n", "k", "ell", "gap_estimate", "relaxation_estimate"]
    if args.backend == "exact":
        fields += ["lower_num", "upper_num", "denominator"]
    else:
        import importlib
        lib = importlib.import_module(args.backend)
        print(platform.machine(), platform.python_version(), args.backend,
              lib.__version__, args.dtype, file=sys.stderr)
        if args.backend == "cupy":
            print(lib.cuda.runtime.getDeviceProperties(lib.cuda.Device().id)["name"],
                  file=sys.stderr)
        fields += ["backend", "dtype", "observed_gap", "relative_gap_error",
                   "hub_imbalance", "residual", "projected_imbalance", "projected_residual"]
    writer.writerow(fields)
    for n, k in args.case or CASES:
        try:
            g = reference(n, k)
        except ValueError as exc:
            ap.error(str(exc))
        row = [n, k, n-2*k, f"{g:.12e}", f"{1/g:.12e}"]
        if args.backend == "exact":
            row.extend(certificate(n, k))
        else:
            row.extend([args.backend, args.dtype])
            row.extend(f"{x:.12e}" for x in diagnostics(n, k, args.backend, args.dtype))
        writer.writerow(row)


if __name__ == "__main__":
    main()
