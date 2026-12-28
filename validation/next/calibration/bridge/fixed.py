"""Exact B416 q=1 bounds at 10 percent. See NoShift.md."""
from argparse import ArgumentParser
import csv
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve().parent
STEPS = (Q("0.1"), Q("0.3"), Q(1), Q(3))


def check(ok):
    if not ok:
        raise ValueError("B416 certificate failed")


def read(pig):
    rows = {}
    with (pig/"printed.csv").open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            j = int(r["step"])
            if (r["animal"], r["eye"], r["adapt"]) != ("B416", "OD", "DA") or j < 3:
                continue
            key = r["visit"], j
            check(key not in rows and r["label"] == "Single")
            rows[key] = (Q(r["a_uv"]), Q(r["b_uv"]))
    check(len(rows) == 8)
    return tuple(tuple(rows[v, j][i] for j in range(3, 7))
                 for v in ("base", "later") for i in (0, 1))


def curve(a, b):
    # Squaring removes the square root in the K=1/2 log-slope constraint.
    for i in range(3):
        check(0 < a[i] <= a[i+1] and (b[i] <= b[i+1] if i == 0 else b[i] >= b[i+1]))
        for wave in (a, b):
            x, y = sorted(wave[i:i+2])
            check(x > 0 and y*y*STEPS[i] <= x*x*STEPS[i+1])


def main(pig):
    a, b, x, y = read(pig)
    lo, hi = Q("0.90"), Q("1.10")
    # A single earlier profile suffices for the entire construction.
    A = (a[0]/hi, a[1]/hi, Q(64), Q(83))
    B = (Q(190), b[1]/lo, b[2]/lo, b[3]/lo)
    curve(A, B)
    delta = B[1]-A[1]
    check(delta > 0 and B[3] > A[0])
    start = (y[1]/hi-x[1]/lo)/delta
    shared = (y[3]/hi-x[0]/lo)/(B[3]-A[0])
    zero = (y[3]/hi)/B[3]
    check((start, shared, zero) == (Q(104904,103133), Q(166011,146362), Q(193896,168619)))
    check(1 < start < hi < shared < zero < Q("1.15"))
    for g in (start, hi, shared, zero):
        # Linearly interpolate the offset vectors between these gain values.
        last = y[3]/hi-g*B[3]
        first = x[0]/lo-g*A[0]
        check(last >= 0 and first > 0)
        u = [min(first, last)]*3 + [last]
        if g == start:
            u[1:3] = [y[i]/hi-g*B[i] for i in (1, 2)]
        peak, spread = max(map(abs, u)), max(u)-min(u)
        check(peak == last and spread == max(0, last-first))
        if g == hi:
            check((peak, spread, first) == (Q(84151,9900), Q(12532,2475), Q(1031,300)))
        if g == shared:
            check(spread == 0 and peak == Q(128799181,48299460))
        X = [g*v+w for v, w in zip(A, u)]
        Y = [g*v+w for v, w in zip(B, u)]
        for measured, fitted in ((a, A), (b, B), (x, X), (y, Y)):
            check(all(0 < lo*v <= m <= hi*v for m, v in zip(measured, fitted)))
        if g >= hi:
            curve(X, Y)  # extra check, not needed for the latent-curve model
        print(f"g={g}  max absolute shift={peak}  spread={spread} uV")
    print("PASS B416, unchanged input, four knots, K=1/2 and K=1")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pig", type=Path, default=HERE.parents[1]/"pig")
    main(parser.parse_args().pig)
