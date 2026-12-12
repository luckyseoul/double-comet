"""Independent check for n=2..20 by centroid enumeration. Python 3.9+."""
from functools import lru_cache
from pathlib import Path
from runpy import run_path

module = run_path(str(Path(__file__).with_name("verify.py")))
count, check = module["count"], module["check"]

C = 1 << 28


@lru_cache(None)
def rooted(n):
    return tuple(forests(n-1, n-1))


def forests(n, cap, start=0):
    """Unordered forests of total size n in nonincreasing size order."""
    if n == 0:
        yield ()
        return
    for k in range(min(n, cap), 0, -1):
        trees = rooted(k)
        for i in range(start if k == cap else 0, len(trees)):
            for rest in forests(n-k, k, i):
                yield (trees[i],) + rest


def representative(t):
    return tuple(sorted(map(representative, t)))


def comet(n, k):
    tail = ()
    for _ in range(k):
        tail += ((),)
    for _ in range(n-2*k-2):
        tail = (tail,)
    return ((),)*k + (tail,)


def rootings(t):
    # Move the root along each edge, away from the original root.
    def visit(children, parent):
        yield representative(children + parent)
        for i, child in enumerate(children):
            yield from visit(child, (children[:i]+children[i+1:]+parent,))
    return set(visit(t, ()))


def enclosure(t, i):
    lo, hi = -6*C, 6*C
    while hi-lo > 2:
        x = ((lo+hi)//2) | 1
        if count(t, x, C) >= i:
            lo = x
        else:
            hi = x
    return lo, hi


@lru_cache(200000)
def pivot(t, x):
    a, b, neg = x, 1, 0
    for s in t:
        g, h, c = pivot(s, x)
        a, b, neg = a*g-C*C*b*h, b*g, neg+c
    check(a != 0)
    return a, b, neg + int(a*b < 0)


def larger(t, U):
    # Find an interval wider than the comparator gap between lambda_2 and lambda_1.
    lo, hi = -6*C, 6*C
    while hi-lo > 2:
        x = ((lo+hi)//2) | 1
        c = pivot(t, x)[2]
        if c == 1 and pivot(t, x+U)[2] >= 1:
            return True
        if c >= 2:
            lo = x
        else:
            hi = x
    return False


def run(n):
    k = 0 if n <= 8 else 2 if n <= 11 else 3 if n <= 15 else 4
    t = comet(n, k)
    winners = rootings(t)
    U = enclosure(t, 1)[1] - enclosure(t, 2)[0]
    check(U > 0 and U % 2 == 0)
    seen = tested = 0
    for tree in forests(n-1, n//2):
        if representative(tree) in winners:
            seen += 1
        else:
            check(larger(tree, U))
            tested += 1
    check(seen > 0)
    print(n, k, seen, tested, flush=True)


if __name__ == '__main__':
    print('n k winner_rootings other_centroid_trees')
    for n in range(2, 21):
        run(n)
    print('PASS 2..20')
