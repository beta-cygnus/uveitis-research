"""Exact disjoint-set enumeration for a single published-control scale check.

Inputs: ../contrast.py (only for paired chart readings), ../scales/scales.csv.
Derived counts from Liber et al. (CC BY-SA 4.0). See README.md for scope.
"""
import argparse
from bisect import bisect_left
import csv
from fractions import Fraction as F
import io
from itertools import combinations
from math import ceil, comb, lcm
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
G = (F(11, 10), F(23, 20), F(6, 5))
K = 5


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_scales(folder):
    groups = {}
    reused = 0
    with (folder / "scales/scales.csv").open(newline="", encoding="ascii") as f:
        for row in csv.DictReader(f):
            if row["log_level"] != "0.3":
                continue
            name = row["panel"]
            require(int(row["reused"]) == (name == "Mdx52"), "panel reuse")
            if name == "Mdx52":
                reused += 1
                continue
            p = F(row["b_uv"]) - abs(F(row["a_uv"]))
            require(p == F(row["p_uv"]) > 0 and row["n_complete_eyes"] == "2",
                    "expected complete bilateral positive scale")
            panel = groups.setdefault(name, {})
            mouse = int(row["rank"])
            require(mouse not in panel, "non-unique mouse")
            panel[mouse] = p
    require(reused == 6 and {k: len(v) for k, v in groups.items()} ==
            {"DMDnull":12, "Mdx":16, "Mdx2cv":16, "Mdx5cv":16}, "panel sizes")
    return {k: tuple(v[i] for i in range(1, len(v)+1)) for k, v in groups.items()}


def cutoffs(charts, gains):
    # Retain each chart pair intact. Minimize its affine intercept once per date.
    return {g: tuple(min(v - g*g*r for r, v in chart) / (g-1)
                     for chart in charts) for g in gains}


def split_counts(values, charts, gains):
    n = len(values)
    require(n >= 2*K and all(g > 1 for g in gains), "unsupported case")
    require(all(min(values) + min(r, v) >= 0 and v > r
                for chart in charts for r, v in chart), "endpoint or sign condition")
    scale = lcm(*(p.denominator for p in values))
    units = [int(p * scale) for p in values]
    denominator = K * scale
    cuts = {g: tuple(ceil(c * denominator * g.denominator) for c in levels)
            for g, levels in cutoffs(charts, gains).items()}
    result = {g: [0, 0, 0, 0] for g in gains}
    # Each allocation has exactly one union of ten. Enumerate every five-of-ten
    # choice for R. V gets exactly the other five. Preserve repeated values.
    splits = tuple(combinations(range(10), 5))
    for x in combinations(units, 10):
        total = sum(x)
        reg = sorted(x[a]+x[b]+x[c]+x[d]+x[h] for a,b,c,d,h in splits)
        for g, (t8, t12) in cuts.items():
            # After multiplying by the gain denominator q,
            # q * Vsum + p * Rsum = q * total + (p-q) * Rsum.
            p, q = g.numerator, g.denominator
            first8 = bisect_left(reg, -((q*total-t8)//(p-q)))
            first12 = bisect_left(reg, -((q*total-t12)//(p-q)))
            row = result[g]
            row[0] += len(reg)
            row[1] += len(reg)-first8
            row[2] += len(reg)-first12
            row[3] += len(reg)-max(first8, first12)
    require(all(row[0] == comb(n,K)*comb(n-K,K) for row in result.values()),
            "allocation total")
    return result

def toy():
    # Direct evaluation on two small panels. Include ties, zero endpoint,
    # equality at the cutoff and a change in which week is more restrictive.
    for n in (10, 11):
        values = tuple(F(10+i%4) for i in range(n))
        charts = (((F(-1), F(3)), (F(-2), F(2))),
                  ((F(-3), F(1,2)), (F(-10), F(0))))
        expected = {g: [0]*4 for g in G}
        indexes = set(range(n))
        for a in combinations(indexes, K):
            r = sum(values[i] for i in a) / K
            for b in combinations(indexes.difference(a), K):
                v = sum(values[i] for i in b) / K
                for g in G:
                    x, y = (any((v+dv)/g - v - g*(r+dr) + r <= 0
                                for dr,dv in chart) for chart in charts)
                    z = expected[g]
                    z[0] += 1
                    z[1] += x
                    z[2] += y
                    z[3] += x and y
        require(split_counts(values, charts, G) == expected, "toy direct evaluation")
    exact = (((F(0), F(22,5)),), ((F(0), F(22,5)),))
    require(split_counts((F(10),)*10, exact, [F(6,5)])[F(6,5)] == [252]*4,
            "inclusive equality")


def witness(values, charts):
    """Check one favorable split via intersecting change intervals, without thresholds."""
    r, v = (sum(values[i-1] for i in keys)/5 for keys in
            ((1, 2, 3, 4, 5), (6, 7, 8, 11, 12)))
    g = F(23, 20)
    for week, chart in zip((8, 12), charts, strict=True):
        for x, y in sorted(chart):
            lo = max((r+x)/g-r, (v+y)/g-v)
            hi = min((r+x)*g-r, (v+y)*g-v)
            if lo <= hi:
                m = (lo+hi)/2
                gr, gv = (r+x)/(r+m), (v+y)/(v+m)
                require(1/g <= gr <= g and 1/g <= gv <= g and
                        (r+x)/gr-r == (v+y)/gv-v == m, "gain witness")
                print(f"DMDnull w{week} common change and gains:",
                      *(f"{float(z):.6f}" for z in (m,gr,gv)))
                break
        else:
            raise ValueError("no equal change in example")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--limits", type=Path, default=HERE.parent)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    toy()
    sys.path.insert(0, str(args.limits.resolve()))
    from contrast import combined
    charts = tuple(combined(w, 4, "peak", True) for w in (8, 12))
    require(tuple(map(len, charts)) == (120, 120), "unexpected chart counts")
    out = io.StringIO(newline="")
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["panel","gain_cap","ordered_pairs","week8","week12","both"])
    totals = {g: [0]*4 for g in G}
    panels = read_scales(args.limits)
    witness(panels["DMDnull"], charts)
    for panel, values in sorted(panels.items()):
        for g, row in split_counts(values, charts, G).items():
            writer.writerow([panel, str(g), *row])
            totals[g] = [a+b for a, b in zip(totals[g], row)]
    for g, row in totals.items():
        writer.writerow(["all", str(g), *row])
    target = HERE / "counts.csv"
    if args.write:
        target.write_text(out.getvalue(), encoding="ascii", newline="\n")
    require(target.read_text(encoding="ascii") == out.getvalue(), "counts.csv mismatch")
    print("PASS two toy panels, exact tie, four control panels")
    for g, row in totals.items():
        print(g, *row)


if __name__ == "__main__":
    main()
