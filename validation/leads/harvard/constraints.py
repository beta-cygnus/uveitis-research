"""Exact sensitivity checks on Figure 7A chart readings, no individual records.

Python 3.11+ standard library. Heights are pixels within wave, with one shared
zero, earlier and later bar rows and top caps each varied separately.
"""
from fractions import Fraction as F
from itertools import product
from math import ceil
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "profiles"))
from profile_bounds import prepare, witness

S = (1, 10, 100)
# x, y, sample sd of x, sample sd of y. No pairing is inferred here.
A = tuple((F(x, 2), F(y, 2), a, b) for x, y, a, b in
          ((195, 123, 44, 26), (399, 219, 63, 45), (563, 405, 67, 57)))
B = ((193, 142, 32, 38), (250, 155, 61, 35), (372, 206, 57, 35))


def corners(row, px):
    x, y, a, b = row
    for z, p, l, r, s in product((-px, px), repeat=5):
        yield x+z-p, y+z-l, a+p-r, b+l-s


def count(t, row, n=8):
    """Guaranteed number tX > Y using only first and second moments."""
    x, y, a, b = map(F, row)
    assert min(x, y, a, b) > 0
    d = t*x-y
    return ceil(n*n*d*d/(n*d*d+(n-1)*(t*a+b)**2)) if d > 0 else 0


def minimum_count(t, row, px):
    return min(count(t, r) for r in corners(row, px))


def decline_upper(row, px):
    x, y, a, b = map(F, row)
    m = 2*px
    return 1-(y-m)**2/((x+m)*(y-m)+(a+m)*(b+m))


def joint_error(curves, q):
    """Minimum error at a common q, g=1. Separate monotone curves by wave."""
    best = max(prepare(S, x, y, q, q).requirement(1)[0] for x, y in curves)
    for x, y in curves:
        witness(S, x, y, q, 1, best)
    return best


def joint_minimum(curves):
    # Includes every constant-order region on 0 < q < infinity and exact ties.
    cuts = sorted({F(i, j) for i in S for j in S})
    q = cuts + [(i+j)/2 for i, j in zip([F(0)] + cuts, cuts + [2*cuts[-1]])]
    return min(joint_error(curves, z) for z in q)


def crossing(delta, total, px):
    # A shared shift z of the zero and independent changes p, l of the two bars.
    return min(F(delta-p+l, total+2*z-p-l) for z, p, l in product((-px, px), repeat=3))


def main():
    out = [ceil(1000*decline_upper(v, 3)) for v in B]
    assert out == [357, 458, 489]
    print("b-wave mean individual fall upper bounds, percent", [k/10 for k in out])
    for t, nominal, varied in ((F(1), [4, 5, 7], [3, 4, 6]),
                               (F(4, 5), [1, 2, 5], [1, 2, 5])):
        for px, expected in ((0, nominal), (3, varied)):
            actual = [minimum_count(t, row, px) for row in B]
            assert actual == expected
            print("t", t, "px", px, "per-strength count bounds", actual)
    curves = [[list(k) for k in list(zip(*wave))[:2]] for wave in (A, B)]
    for px, ca, cb in ((0, F(12, 207), F(38, 348)), (3, F(6, 213), F(32, 354))):
        assert crossing(12, 207, px) == ca and crossing(38, 348, px) == cb
        # Attain the lower envelope for q <= 1/10. Move the zero down by px,
        # move the first earlier bar up by px, all other a bars down by px.
        changed = [[list(k) for k in wave] for wave in curves]
        changed[0][0][0] += 2*px
        assert joint_error(changed, F(1, 20)) == joint_minimum(changed) == ca
        print("px", px, "shared-q minimum", ca, "q >= 0.1 lower bound", cb)
    assert joint_error(curves, F(1, 2)) == F(38, 348)
    assert joint_error(curves, F(1)) == F(30, 103)
    cross_b = (B[0][0], B[1][1], B[0][2], B[1][3])
    for px, expected in ((0, [3, 1, 1]), (3, [2, 1, 0])):
        got = [minimum_count((1-e)/(1+e), cross_b, px)
               for e in (F(0), F(1, 20), F(1, 10))]
        assert got == expected
        print("px", px, "guaranteed q < 0.1 at 0%, 5%, 10% error", got)
    print("PASS conditional chart, count and common-shift bounds")


if __name__ == "__main__":
    main()
