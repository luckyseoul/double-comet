"""Exact finite verification of the double-comet conjecture, 21 <= n <= 199.
Python 3.9+, standard library only. Run: python3 -I verify.py
A rooted tree is a tuple of its child trees. The empty tuple is a leaf.
"""
from functools import lru_cache
from itertools import product
from math import isqrt

F = 1 << 40     # interval bounds
Q = 1 << 64     # small-tree comparisons
B = 1 << 448    # double-comet comparisons


def check(p):
    if not p:
        raise ArithmeticError("certificate failed")


def ceil(x, y):
    return -(-x // y)


def count(tree, x, scale=Q):
    """Number of eigenvalues above x/scale. Abort on a zero pivot."""
    square = scale**2

    def visit(t):
        a, b, neg = x, 1, 0
        for child in t:
            g, h, c = visit(child)
            a, b, neg = a*g - square*b*h, b*g, neg+c
        check(a != 0)
        return a, b, neg + int(a*b < 0)
    return visit(tree)[2]


def comparator(n):
    """Certify g(C(k,n-2k)) < u/B. The guesses only choose trial points."""
    k = max(range(3, (n-3)//2+1), key=lambda j: (j-1)**(n-2*j-2))
    length = n - 2*k
    leaves = ((),)*k
    tree = leaves
    for _ in range(length-2):
        tree = (tree,)
    tree = leaves + (tree,)
    x = isqrt(B*B*k*k//(k-1))
    w = isqrt(B*B//(k-1)**(length-2)) + 1
    pct = {5:71, 6:77, 7:82, 8:84, 9:87, 10:88}.get(k, 100)
    d = ceil(w*pct, 200)
    check(count(tree, x-d, B) == 2 and count(tree, x+d, B) == 0)
    return 2*d, k


@lru_cache(1000)
def path(R):
    """P[j]/F and S[j]/F enclose P_j(R/F) and its squared partial sum above."""
    P, S, diff = [F], [F], F
    for _ in range(199):
        diff += ceil((R-2*F)*P[-1], F)
        P.append(P[-1] + diff)
        S.append(S[-1] + ceil(P[-1]**2, F))
    return P, S


def scan(n, u):
    eps = ceil(u*F, B)
    # beta <= 2. Pad the two component orders to sum to n.
    _, S = path(2*F+eps)
    for h in range(1, n):
        check(u*u*S[h-1]*S[n-h-1]*(2*F+eps)**2 < 4*B*B*F**4)

    # beta = t + 1/t, t > 1. m is the smaller off-path count.
    for m in range(3, (n-2)//2+1):
        a = n-2*m-2
        stack = [(F, isqrt((m-1)*F*F)+1)]
        while stack:
            lo, hi = stack.pop()
            r = lo + F*F//lo
            R = hi + ceil(F*F, hi) + eps
            P, S = path(R)
            # Quick rejection: s <= a, normalized path sum <= a+1,
            # each off-path mass <= n, inverse compression factor <= R/(2F).
            if u*P[a//2]*P[(a+1)//2]*(a+1+n)*R < 2*B*F**3:
                continue

            def budget(M):
                if lo == F:
                    return M
                # Clamp at 0: a negative value only arises where lo*lo > (M-1)*F*F,
                # which no tree reaches; 0 keeps mass() conservative there.
                return max(0, min(M, ((M-1)*F*F-lo*lo)*lo//(F*F*(lo-F))))

            def mass(M, c):
                return min(M*F, ceil(F*F*(M*F+(r+F)*c), r*r))

            b = budget(m)
            X = mass(m, b)

            def survives(s, v, Y):
                if s < 0:
                    return False
                Z = min((s+1)*F, ceil(hi*hi*F, hi*hi-F*F))
                return (u*P[s//2]*P[(s+1)//2]*(2*Z+X+Y)*(R if v else 2*F)
                        >= 4*B*F**4)

            # e=0 and b=0 already forces a balanced double comet.
            # For all e>=1 use s<=a-1-v and second mass <=n.
            if not any((b and survives(a-v, v, X)) or survives(a-1-v, v, n*F)
                       for v in (0, 1)):
                continue
            if hi-lo > F//256:
                mid = (lo+hi)//2
                stack.extend([(lo, mid), (mid, hi)])
                continue

            for v in (0, 1):
                for e in range(int(b == 0), a+1-v):
                    s = a-e-v
                    c = budget(m+e)
                    Y = mass(m+e, c)
                    if not survives(s, v, Y):
                        continue
                    for D in range(s+1):
                        E = s-D
                        A = S[D]*F*F + P[D]**2*X
                        C = S[E]*F*F + P[E]**2*Y
                        if u*u*A*C*(R if v else 2*F)**2 >= 4*B*B*F**8:
                            yield (m,e,v,D,E), (b,c,r,R)


def collect(n, u):
    # Enlarge by taking the hull of all intervals for each discrete key.
    L = {}
    for key, (b,c,r,R) in scan(n, u):
        i,j,l,h = L.get(key, (b,c,r,R))
        L[key] = max(i,b), max(j,c), min(l,r), max(h,R)
    return L


@lru_cache(None)
def add(t):
    """Add a leaf anywhere in the unordered rooted tree t."""
    out = {((),)+t}
    for i, h in enumerate(t):
        for k in add(h):
            out.add(tuple(sorted(t[:i]+(k,)+t[i+1:])))
    return out


@lru_cache(None)
def marked(D, m, b):
    """Forests at w,...,a. Grow b indirect vertices in parent-first order."""
    if b == 0:
        return {(((),)*m,)+((),)*D}
    out = set()
    for t in marked(D, m-1, b-1):
        for i, h in enumerate(t):
            for k in add(h):
                if i or len(k) == len(h):  # never add directly to w
                    out.add(t[:i]+(k,)+t[i+1:])
    return out


@lru_cache(None)
def shapes(D, m, b):
    out = set()
    for t in marked(D, m, b):
        tree = t[0]
        for forest in t[1:]:
            tree = tuple(sorted(forest+(tree,)))
        out.add(tree)
    return out


@lru_cache(None)
def upper(t):
    # Maintain only a certified upper bound. Test nonintegral rationals.
    lo, hi = 0, 16*Q+1
    check(count(t, hi) == 0)
    while hi-lo > 2:
        x = ((hi+lo)//2) | 1
        if count(t, x):
            lo = x
        else:
            hi = x
    return hi


def possible(d, m, b, l, h):
    # degree of w is at least the spectral radius
    for j in range(min(b, m+int(d>0)-ceil(l,F))+1):
        for t in shapes(d, m, j):
            if count(t, l*(Q//F)-1) and not count(t, h*(Q//F)+1):
                yield t, j, upper(t)


def finish(u, L):
    tests = 0
    for (m,e,v,d,f), (b,c,r,R) in sorted(L.items()):
        for z in range(1+e*v):
            I = possible(d, m, b, r, R)
            J = possible(f, m+e-z, c, r, R)
            for (t,i,h), (s,j,q) in product(I, J):
                if e == 0 and i == j == 0:
                    continue
                tree = (t,s) if v else t+(s,)
                # beta <= min(r1,r2), R >= radius of the joined subtree
                check(count(tree, (min(h,q)+ceil(u*Q,B)) | 1) > 0)
                tests += 1
    return tests


if __name__ == '__main__':
    print('n k keys joins')
    total = keys = last = 0
    for n in range(21, 200):
        u, k = comparator(n)
        L = collect(n, u)
        tests = finish(u, L)
        keys += len(L)
        total += tests
        if L:
            last = n
        print(n, k, len(L), tests, flush=True)
    print('PASS 21..199, keys', keys, 'joins', total, 'last key at', last)
