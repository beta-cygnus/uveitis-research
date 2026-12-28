"""Fixed input and log-slope cap one, with later shared-trough offsets."""
import argparse
import csv
from fractions import Fraction as Q
from io import StringIO
from itertools import product
from math import lcm
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
X = (10, 30, 100, 300)  # nominal input x 100
PCTS = (0, 5, 10, 20)
CAPS = {"fixed": Q(1), "ten": Q(11, 10), "fifteen": Q(23, 20), "free": None}
OFFSETS = (0, 5, 10, 20, 50, 100)


def check(ok, what):
    if not ok:
        raise ValueError(what)


def linear(*terms):
    # Constant, inverse gain r, then four alternating A and B knots. Row >= 0.
    scale = lcm(*(coef.denominator for i, coef in terms))
    row = [0]*10
    for i, coef in terms:
        row[i] += int(scale*coef)
    return tuple(row)


def compatible(solve, measurements, pct, gain, U):
    e = Q(pct, 100)
    boxes = [[(v/(1+e), v/(1-e)) for v in step] for step in measurements]
    rows = []
    if gain is not None:
        rows += [linear((1, gain), (0, -1)), linear((1, -1), (0, gain))]
    for j, (a, b, c, d) in enumerate(boxes):
        i = 2+2*j
        for k, earlier, later in ((i, a, c), (i+1, b, d)):
            rows += [linear((k, 1), (0, -earlier[0])), linear((k, -1), (0, earlier[1])),
                     linear((k, 1), (1, U-later[0])), linear((k, -1), (1, U+later[1]))]
        # Both corrected later values must allow the same additive offset.
        rows += [linear((i, 1), (i+1, -1), (1, d[1]-c[0])),
                 linear((i, -1), (i+1, 1), (1, c[1]-d[0]))]
    for peak in range(4):
        edges = []
        for j in (1, 2, 3):
            for wave in (0, 1):
                low, high = 2*j+wave, 2*j+wave+2
                if wave and j > peak:
                    low, high = high, low
                edges += [linear((high, 1), (low, -1)),
                          linear((low, X[j]), (high, -X[j-1]))]
        solution = solve(rows+edges, 9)
        if solution is None:
            continue
        # Check every box, offset and slope directly on the fitted knots.
        r, *knots = solution
        check(r > 0 and (gain is None or 1/gain <= 1/r <= gain), "gain")
        for j, (a, b, c, d) in enumerate(boxes):
            A, B = knots[2*j:2*j+2]
            check(a[0] <= A <= a[1] and b[0] <= B <= b[1], "baseline")
            u = max(-U, c[0]-A/r, d[0]-B/r)
            check(abs(u) <= U and c[0] <= A/r+u <= c[1] and d[0] <= B/r+u <= d[1],
                  "later values")
            if j:
                ra, rb = A/knots[2*j-2], B/knots[2*j-1]
                cap = Q(X[j], X[j-1])
                check(1 <= ra <= cap and 1 <= (rb if j <= peak else 1/rb) <= cap, "shape")
        return True
    return False


def without_shape(values, relaxed, pct, gain, U):
    """Clip the unbounded-offset gain interval at the specified U and G."""
    if relaxed is None:
        return False
    low, high = relaxed.low, relaxed.high
    e = Q(pct, 100)
    for a, b, c, d in values:
        for x, y in ((a, c), (b, d)):
            low = max(low, (y/(1+e)-U)/(x/(1-e)))
            cap = (y/(1-e)+U)/(x/(1+e))
            high = cap if high is None else min(high, cap)
    if gain is not None:
        low, high = max(low, 1/gain), min(high, gain)
    return high > 0 and low <= high


def replay(root):
    sys.path.insert(0, str(root/"calibration"/"records"))
    from joint import solve
    from observed import profiles, fit
    pig = root/"pig"
    rows = profiles(pig)
    with (pig/"smooth"/"ranges.csv").open(encoding="ascii", newline="") as f:
        earlier = {}
        for row in csv.DictReader(f):
            if row["slope"] == "1":
                key = row["animal"], int(row["pct"]), row["gain"]
                earlier.setdefault(key, False)
                if row["q_low"]:
                    earlier[key] |= Q(row["q_low"]) <= 1 <= Q(row["q_high"])
    check(len(earlier) == 132, "smooth comparison size")
    result = {}
    for m, choices in rows.items():
        values = choices["printed"]
        for pct in PCTS:
            relaxed = fit(values, pct)
            for name, u in product(CAPS, OFFSETS):
                ok = compatible(solve, values, pct, CAPS[name], u)
                check(ok == without_shape(values, relaxed, pct, CAPS[name], u),
                      "changed comparison with unrestricted shapes")
                if u == 0 and name != "fifteen":
                    check(ok == earlier[m, pct, name], "smooth zero-offset disagreement")
                result[m, pct, name, u] = int(ok)
    for (m, pct, name, u), ok in result.items():
        if ok:
            for axis, key in enumerate((PCTS, tuple(CAPS), OFFSETS), 1):
                case = [m, pct, name, u]
                ix = key.index(case[axis])
                if ix+1 < len(key):
                    case[axis] = key[ix+1]
                    check(result[tuple(case)], "nesting failed")
    # Step 6 alone forces this offset at 10% per reading with gain <= 1.10.
    values = rows["B416"]["printed"]
    minimum = values[3][3]/Q(11, 10) - Q(11, 10)*values[3][1]/Q(9, 10)
    check(minimum == Q(84151, 9900), "step 6 lower bound")
    check(compatible(solve, values, 10, CAPS["ten"], minimum), "endpoint unattained")
    check(not compatible(solve, values, 10, CAPS["ten"], minimum-Q(1, 10**6)), "below boundary")
    check(len(result) == 1056, "incomplete grid")
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--next", type=Path, default=HERE.parents[1])
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    result = replay(args.next.resolve())
    buffer = StringIO()
    out = csv.writer(buffer, lineterminator="\n")
    out.writerow(["animal", "pct", "gain", "U", "feasible"])
    out.writerows((*key, ok) for key, ok in result.items())
    file = HERE/"unchanged.csv"
    if args.write:
        file.write_text(buffer.getvalue(), encoding="ascii", newline="")
    check(buffer.getvalue() == file.read_text(encoding="ascii"), "stored table differs")
    print("PASS 1056 shape comparisons, 132 zero-shift comparisons and B416 endpoint")
    print("pct gain | feasible counts for U =", OFFSETS)
    for p, g in product(PCTS, CAPS):
        print(p, g, [sum(v for (_, ep, eg, eu), v in result.items()
                         if (ep, eg, eu) == (p, g, u)) for u in OFFSETS])


if __name__ == "__main__":
    main()
