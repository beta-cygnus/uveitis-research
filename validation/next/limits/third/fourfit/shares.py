"""A required difference in measured signal shares for the last possible Mdx split."""
from argparse import ArgumentParser
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from statistics import mean
import sys


def require(ok, label):
    if not ok:
        raise ArithmeticError(label)


def verify(root):
    base = root / "validation/next/limits"
    sys.path[:0] = [str(base / sub) for sub in ("fouredge", "mixedwitness")]
    import cap
    import curve
    import dots
    from proof import REMAINING

    data, controls = dots.load(root)
    marks, _, printed = data
    r, v = REMAINING
    require((r, v) == ((1, 5, 6, 14, 15), (7, 9, 10, 11, 12)), "Screen survivor")
    H, L, e = F(cap.H, cap.W), F(cap.L, cap.W), cap.E
    require(H == F("1.15") == 1/L and e == 4, "Assumptions")
    radius = F("0.05")
    table = curve.chart(data, False, radius=radius, offset=20)

    def starts(arm, bits):
        return tuple(mean(((H if h else L)-1) * controls["Mdx", i][q]
                          for i, h in zip(arm, bits)) for q in (0, 1))

    def bounds(x, y):
        a, p = table(curve.unit(sum(x)), curve.unit(sum(y)))
        ar, pr = starts(r, x)
        av, pv = starts(v, y)
        return a+ar-av, p+pv-pr

    # The actual objective is affine in h for any one fixed set of observations.
    corners = list(product((0, 1), repeat=5))
    live = []
    for x, y in product(corners, repeat=2):
        a, p = bounds(x, y)
        if a+2*p <= 0:
            live.append((x, y, a))
    require(len(live) == 1, "Expected one possible gain vertex")
    x, y, a = live[0]
    require(x == (0,1,1,1,1) and y == (0,1,0,0,0), "Endpoint labels")
    # Replacing h of V9 by L reduces the actual signed P term by (H-L)*P9/5.
    _, clamped = bounds(x, (0,)*5)
    p9_max = 5*(-a/2-clamped)/(H-L)

    def changes(wave):
        row = marks[8, wave, "B"]
        hi, lo = dots.SCALES[wave, 8]
        t, b = (F(row[k]) for k in ("top_y", "bottom_y"))
        ys = sorted(F(row["y"+str(i)]) for i in range(1, 11))
        require(t+e < min(ys)-e and max(ys)+e < b-e, "Interior markers")
        # Higher amplitudes use larger axis ordinates and smaller dot ordinates.
        if wave == "a":
            return hi - (hi-lo)*(mean(ys)-t-2*e)/(b-t)
        return hi - (hi-lo)*(mean(ys[-2:])-t+2*e)/(b-t)

    a_max = mean(controls["Mdx", i][0] for i in v) + changes("a")
    b_min = mean(sum(controls["Mdx", i]) for i in v) + printed[8][1] - radius
    b9_min = sum(controls["Mdx", 9]) + changes("b")
    require(0 < a_max < b_min and 0 < p9_max < b9_min, "Positive upper bounds")
    # The difference in a and P shares on the two eyes of V9 is at most TV.
    d_min = (b9_min-p9_max)/(5*a_max) - p9_max/(5*(b_min-a_max))
    require(F("0.2044") < d_min < F("0.2045"), "Share bound")
    print("Week-8 V9 peak upper bound in microvolts", float(p9_max))
    print("Group a upper, group b lower, V9 b lower", *map(float, (a_max,b_min,b9_min)))
    print("Required week-8 V total variation at least", float(d_min))
    print("PASS 1,024 gain vertices for the one split surviving the separate screen")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path)
    args = parser.parse_args()
    root = args.root or next(p for p in Path(__file__).resolve().parents
                             if (p/"validation/next/shayan/marks.csv").is_file())
    verify(root.resolve())
