"""Conditional Figure 4 display arithmetic, with no inferred eye identifiers."""
import argparse
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys

# Zero-based y at +200, -200, displayed zero, trough, peak. Week 0 then 12.
DA = {"A": ((87, 213, 150, 188, 116), (87, 213, 150, 177, 124)),
      "B": ((313, 439, 376, 414, 344), (313, 439, 376, 403, 330))}


def require(ok):
    if not ok:
        raise ArithmeticError("Representative trace check failed")


def read(row):
    high, low, zero, trough, peak = row
    require(high < peak < zero < trough < low)
    scale = F(400, low-high)
    return scale*(trough-zero), scale*(zero-peak)


def contrast(first, later):
    t, p = read(first)
    v, w = read(later)
    g = w/p
    return v-t, (v+w)-(t+p), g, v-g*t


def bounds(traces, r):
    def ends(row):
        return product(*(sorted({y-r, y+r}) for y in row))
    values = (contrast(*pair) for pair in product(*(ends(t) for t in traces)))
    return [(min(col), max(col)) for col in zip(*values)]


def screen(dots, series, r, intervals):
    # Separate outer overlap counts. No assumption of ordered eyes across waves.
    out = []
    for wave, (left, right) in zip("ab", intervals[:2]):
        slope, _, *readings = dots[wave, series, 12]
        pad = 2*r*slope
        counts = [sum(left-pad <= v <= right+pad for v in d) for d in readings]
        require(counts[0] == counts[1])
        out.append(counts[0])
    return tuple(out)


def alternatives(dots, series, reading):
    # Hold scatter points, axes and displayed zero fixed. Move only the four
    # trace ordinates by equal and opposite amounts at baseline and later.
    first, later = DA[series]
    a0, b0, _, _ = contrast(first, later)
    scale = F(400, 126)
    possible = set()
    for a, b in product(*(dots[w, series, 12][reading] for w in "ab")):
        dt = ((a-a0)/(2*scale))
        dp = ((b-a)-(b0-a0))/(2*scale)
        if max(abs(dt), abs(dp)) <= 2:
            t = (*first[:3], first[3]-dt, first[4]+dp)
            v = (*later[:3], later[3]+dt, later[4]-dp)
            require(contrast(t, v)[:2] == (a, b))
            possible.add((a, b))
    return len(possible)


def witness(dots):
    # Post hoc refinement of the four-pixel stress. All points and axes fit
    # within three pixels, while keeping the zero exactly halfway between ticks.
    scale = F(400, 126)
    for reading in (2, 3):
        a = dots["a", "B", 12][reading][1]
        b = dots["b", "B", 12][reading][2]
        first = (316, 442, 379, 411, 341)
        later = (310, 436, 373, 405+a/scale, 335-(b-a)/scale)
        for orig, alt in zip(DA["B"], (first, later)):
            require(max(abs(x-y) for x, y in zip(orig, alt)) <= 3)
            require(2*alt[2] == alt[0]+alt[1])
        da, db, g, u = contrast(first, later)
        t, p = read(first)
        budget = abs(g-1)*(2*t+p)
        require((da, db) == (a, b) and budget < 30 and abs(u) < 10)
    print(f"Series B example at 3 px: g={float(g):.3f}, u={float(u):.2f} uV, C used={float(budget):.2f} uV")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path)
    root = parser.parse_args().root or Path(__file__).resolve().parents[4]
    sys.path.insert(0, str(root / "validation" / "next" / "shayan"))
    from trough import data
    dots = data(root)
    expected = {("A", 2): (7, 3), ("B", 2): (7, 6),
                ("A", 4): (10, 7), ("B", 4): (10, 8)}
    for series, traces in DA.items():
        print("Series", series)
        for row in traces:
            t, p = read(row)
            print(f"  nominal a={float(t):.1f}, b={float(t+p):.1f} uV")
        for r in (0, 2, 4):
            intervals = bounds(traces, r)
            g, u = intervals[2:]
            if r == 2 and series == "B":
                require(u[1] == -F(80, 3))
            fmt = lambda pair: ", ".join(f"{float(v):.3f}" for v in pair)
            print(f"  {r} px: g [{fmt(g)}], u [{fmt(u)}] uV")
            if r:
                counts = screen(dots, series, r, intervals)
                require(counts == expected[series, r])
                print("    separate outer counts a, b:", *counts)
        require(all(alternatives(dots, series, j) >= 2 for j in (2, 3)))
    witness(dots)
    print("PASS two readings, no eye linkage assumed in the source")


if __name__ == "__main__":
    main()
