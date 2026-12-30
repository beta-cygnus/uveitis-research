"""Exact two-group minimum TV with zero additive shift. Input order a0,b0,a1,b1."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import re
import sys


def check(ok):
    if not ok:
        raise ValueError("Check inputs or derivation")


def minimum(rows, gain):
    H = F(gain)
    check(H >= 1 and len(rows) == 2)
    L = 1/H
    groups = [(a0, b0-a0, a, b-a) for a0, b0, a, b in (map(F, r) for r in rows)]
    check(all(a > 0 and p > 0 for a0, p0, a, p in groups))
    # Feasible common changes in a and in the signed peak considered separately.
    lo = [max(g[j+2]*L-g[j] for g in groups) for j in (0, 1)]
    hi = [min(g[j+2]*H-g[j] for g in groups) for j in (0, 1)]
    gaps = tuple(max(F(0), l-h) for l, h in zip(lo, hi))
    if any(gaps):
        return None, gaps
    # A common a change x must lie in each band m*y+b +/- w*d.
    bands = [(a/p, a*p0/p-a0, a) for a0, p0, a, p in groups]
    lower = bands + [(0, lo[0], 0)]
    upper = bands + [(0, hi[0], 0)]
    # Eliminate x by placing every lower endpoint below every upper endpoint.
    lines = [((m-n)/(w+v), (b-c)/(w+v))
             for m, b, w in lower for n, c, v in upper if w+v]
    # Eliminate y. Each descending line supplies a lower limit on y at fixed d.
    bounds = [min(m*lo[1]+b, m*hi[1]+b) for m, b in lines]
    bounds += [(m*c-n*b)/(m-n) for m, b in lines if m < 0 for n, c in lines if n > 0]
    d = max(bounds)
    y = max([lo[1]] + [(d-b)/m for m, b in lines if m < 0])
    x = max(m*y+b-w*d for m, b, w in lower)
    check(lo[0] <= x <= hi[0] and lo[1] <= y <= hi[1] and 0 <= d <= H-L)
    D = d/(H-L) if H > L else F(0)
    # Construct two equally weighted eyes per group, then verify their means.
    achieved = []
    for a0, p0, a, p in groups:
        s, t = (x+a0)/a, (y+p0)/p
        alpha, pi = ((s-L)/(H-L), (t-L)/(H-L)) if H > L else (F(0), F(0))
        check(0 <= alpha <= 1 and 0 <= pi <= 1)
        for q, mean, target in ((alpha, a, x+a0), (pi, p, y+p0)):
            high, low = 2*q*mean, 2*(1-q)*mean
            check((high+low)/2 == mean and (H*high+L*low)/2 == target)
        achieved.append(abs(alpha-pi))
    check(max(achieved) == D)
    return D, (x, y)


def tests():
    # Endpoints, a collapsed gain interval and a positive two-eye counterexample.
    H = F(5, 4)
    L = 1/H
    A, B = (100, 200, 100, 200), (109, 209, 100, 200)
    check(minimum((A, A), 1)[0] == 0 and minimum((A, B), 1)[0] is None)
    check(minimum(((100, 245, 100, 200), (145, 245, 100, 200)), H)[0] == 1)
    check(minimum((A, B), H)[0] == F(1, 10))
    for alt, expected in ((False, True), (True, False)):
        # Each pair lists percentages of a and P contributed by the first eye.
        shares = [(40, 50), (80, 70) if alt else (60, 50)]
        fits = []
        for gains in product((L, H), repeat=4):
            changes = []
            for i, (a, p) in enumerate(shares):
                h, k = gains[2*i:2*i+2]
                changes.append((a*h+(100-a)*k-(100+9*i), p*h+(100-p)*k-100))
            if changes[0] == changes[1]:
                fits.append(gains)
        # Achieving the required difference forces both endpoint gains in both groups.
        check(fits == ([(H, L, H, L)] if expected else []))


def run(path):
    tests()
    source = path.read_text(encoding="utf-8")
    for name in ("split8", "split", "ou", "ou45", "mixed", "plain"):
        pattern = name + r":\{R:\[(.*?)\],V:\[(.*?)\],G:'([\d.]+)'"
        R, V, preset = re.search(pattern, source).groups()
        rows = [re.findall(r"'([^']+)'", r) for r in (R, V)]
        for g in ([preset, "1.20"] if name.startswith("split") else [preset]):
            D, result = minimum(rows, g)
            if D is None:
                print(name, g, "no fit, gaps in a and P", *map(str, result))
            else:
                print(name, g, "D", D, f"({float(D):.9f})", "common changes", *map(str, result))
                if name.startswith("split"):
                    # The lower bound is strictly increasing in y. Only V touches L.
                    x, y = result
                    H, L = F(g), 1/F(g)
                    (u, v, a, p), (r, s, c, q) = [
                        (i, j-i, k, l-k) for i, j, k, l in (map(F, row) for row in rows)]
                    check(a/p > c/q and y == q*L-s)
                    check((a*(y+v)/p-u-c*(y+s)/q+r)/(a+c) == D*(H-L))
                    check(all(L < h < H for h in ((x+u)/a, (x+r)/c, (y+v)/p)))


if __name__ == "__main__":
    run(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "ui.js")
