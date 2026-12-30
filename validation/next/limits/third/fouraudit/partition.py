"""Direct rectangle subdivision for Mdx with nonnegative or unrestricted week-8 peaks."""
import argparse
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from math import lcm
from pathlib import Path
from statistics import mean
from audit import LABELS, PAPER, G, default_root, require, sources
from both import filter_rosters, integer, pairings, weighted


def chart(data, second):
    marks, bars, _ = data
    @lru_cache(None)
    def groups(week, q, sign):
        k = week, q, "A" if sign == 1 else "B"
        orient = sign if q == "a" else -sign
        src = (bars if second else marks)[k]
        dots = [integer(orient*Q(src["y"+str(i)])) for i in range(1, 11)]
        cap = 4+orient*Q(bars[k]["bottom" if orient == 1 else "top"])
        return [tuple(sorted(row)) for row in pairings(dots)], integer(2*cap)

    @lru_cache(None)
    def upper(week, q, sign, weights):
        unit = lcm(*(v.denominator for v in weights))
        w = tuple(integer(v*unit) for v in weights)
        return weighted(*groups(week, q, sign), w, 5*unit)

    def ticks(week, q):
        row = marks[week, q, "A"]
        hi, lo = LABELS[week, q]
        for i, j in product((-4, 4), repeat=2):
            top, bot = Q(row["top_y"])+i, Q(row["bottom_y"])+j
            scale = Q(hi-lo)/(bot-top)
            yield hi+scale*top, scale

    @lru_cache(None)
    def costs(r, v, radius, offset):
        def lower_a(week):
            total = upper(week, "a", 1, r)+upper(week, "a", -1, v)
            return min((mean(r)-mean(v))*ref-scale*total for ref, scale in ticks(week, "a"))

        def upper_b(dr, dv):
            # Subtract a constant weight from each arm and apply the
            # one-decimal constraint to that constant part.
            cr, cv = mean(r)-dr, mean(v)-dv
            require(cr > 0 and cv > 0, "Mean coefficient")
            means = cr*(PAPER[8, "R"]+radius)-cv*(PAPER[8, "V"]-radius)
            total = (upper(8, "b", 1, tuple(x-cr for x in r)) +
                     upper(8, "b", -1, tuple(x-cv for x in v)))
            return means+max((dr-dv)*ref+scale*total for ref, scale in ticks(8, "b"))

        d = [(G-1/G)*i/100 for i in (0, 6, 20, 40)]
        a = lower_a(12)-offset*(mean(r)+mean(v))
        p = lower_a(8)-min(upper_b(u, w) for u, w in product(d, repeat=2))
        # Round only downwards to avoid enormous common denominators.
        return tuple(Q((x*10**10)//1, 10**10) for x in (a, p))
    return costs


def compatible(a, p, selected):
    # Seek a multiplier lambda >= 0 with every a + lambda*p strictly
    # positive. Each corner excludes an interval or all multipliers.
    lo, den, hi, div = 0, 1, 1, 0
    for i in selected:
        x, y = a[i], p[i]
        if x <= 0 and y <= 0:
            return True
        if y > 0 and -x*den > lo*y:
            lo, den = -x, y
        if y < 0 and x*div < -y*hi:
            hi, div = x, -y
    return lo*div >= hi*den


def screen(costs, controls, cases, positive, divide, radius=Q("0.05"), offset=Q(20)):
    # Test the whole rectangle first. Split all five V axes at the same
    # fraction to check any survivors without choosing orders or anchors.
    ends = (1/G, G)
    levels = (1/G, 1/G+(G-1/G)/4, G) if divide else ends
    R = tuple(product(levels if divide == "R" else ends, repeat=5))
    V = tuple(product(levels if divide == "V" else ends, repeat=5))
    patterns = {h:tuple(sorted(h)) for h in R+V}
    slopes = {(r, v):costs(r, v, radius, offset)
              for r in set(map(patterns.get, R)) for v in set(map(patterns.get, V))}
    pieces = {(i, h):((h-1)*a/5, (1-h)*(b-a)/5)
              for i, (a, b) in controls.items() for h in levels}
    unit = lcm(*(x.denominator for u in [*slopes.values(), *pieces.values()] for x in u))
    ints = {key:tuple(integer(x*unit) for x in row) for key, row in pieces.items()}
    coeff = {key:tuple(integer(x*unit) for x in row) for key, row in slopes.items()}
    costs2 = [coeff[patterns[r], patterns[v]] for r in R for v in V]
    @lru_cache(None)
    def terms(keys, left):
        return [(sum(ints[i, x][0] for i, x in zip(keys, h)),
                 sum(ints[i, x][1] for i, x in zip(keys, h))) for h in (R if left else V)]

    grid = list(product(R, V))
    children = []
    if divide:
        for z in product(ends, repeat=5):
            children.append([i for i, (r, v) in enumerate(grid)
                             if all(x == y or x == levels[1] for x, y in zip(r if divide == "R" else v, z))])
    else:
        children.append(range(len(grid)))
    require(all(len(z) == 1024 for z in children), "Rectangle corner count")
    clamps = []
    if positive:
        lookup = {r+v:i for i, (r, v) in enumerate(grid)}
        for j in range(10):
            favorable = G if j < 5 else 1/G
            clamps.append([(i, lookup[x[:j]+(favorable,)+x[j+1:]])
                           for x, i in lookup.items() if x[j] != favorable])
    survivors = []
    for left, right in cases:
        a, p = [], []
        prices = product(terms(left, True), terms(right, False))
        for ((ar, pr), (av, pv)), (x, y) in zip(prices, costs2):
            a.append(ar-av+x)
            p.append(pr-pv+y)
        # With P >= 0, increasing h in R or reducing h in V only lowers
        # the signed peak residual. Any such lower bound applies here.
        for moves in clamps:
            for i, j in moves:
                p[i] = max(p[i], p[j])
        if any(compatible(a, p, child) for child in children):
            survivors.append((left, right))
    return survivors


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--root", type=Path, default=default_root())
    data = sources(cli.parse_args().root)
    controls = data[2]
    extremes = [(1/G,)*(5-i)+(G,)*i for i in range(6)]
    for second in (False, True):
        costs = chart(data, second)
        bounds = {(i, j):costs(r, v, Q("0.05"), Q(20)) for i, r in enumerate(extremes)
                  for j, v in enumerate(extremes)}
        possible, counts = None, []
        for slope in ("1.45", "1.23", "1.30"):
            possible, tested, _ = filter_rosters(controls, bounds, Q(slope), possible)
            counts.append(len(possible))
        for divide in (None, "V"):
            possible = screen(costs, controls, possible, not second, divide)
            counts.append(len(possible))
        print("Reading", 1+int(second), "signed" if second else "nonnegative", counts, possible)
        if second:
            require(not possible, "Second reading")
        else:
            require(possible == [((1,5,6,14,15), (7,9,10,11,12))], "First reading")
            require(not screen(costs, controls, possible, True, "R", radius=Q("0.049")),
                    "Printed rounding")
            require(not screen(costs, controls, possible, True, "R", offset=Q("19.995")),
                    "Net shift")
            print("PASS both tighter assumptions separately")


if __name__ == "__main__":
    main()
