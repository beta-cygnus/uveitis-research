"""Check the entire discrete calibration grid without the search code.

A signed gain term s and ratio t predict changes t*s+u, (1-t)*s+u.
Project a polygon separately for each sign of s. Use Hall's condition
on all nonempty subsets of the ten markers to verify failure. A cross-
date match is necessary only. Positive conclusions require certificates.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from fractions import Fraction as Q
from itertools import product
from math import lcm
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
DATES = (8, 10, 12)
CS = (0, 25, 50, 75, 100, 125, 150, 175, 200, 250, 300, 400, 600, 800)
US = (0, 5, 10, 20, 25, 40, 50, 75, 100, 125, 150, 200)
KEY = "series,reading,pixels,sign,order,C"
N = 10
ALL = (1 << N) - 1


def check(ok, why):
    if not ok:
        raise ValueError(why)


def read(path, suffix):
    with path.open(encoding="ascii", newline="") as f:
        table = csv.reader(f, strict=True)
        header = (KEY + "," + suffix).split(",")
        check(next(table) == header, "changed header")
        for row in table:
            check(len(row) == len(header), "changed column count")
            a, b, c, d, e, f, *values = row
            yield (a, int(b), int(c), int(d), e, int(f)), values


def boxes(data, group):
    label, reading, pixels, sign, order = group
    panels = {}
    for date, wave in product(DATES, "ab"):
        cell = data[wave, label, date]
        r = 2*pixels*cell[0]
        k = sign if wave == "a" else 1
        panels[date, wave] = [(k*v-r, k*v+r) for v in cell[reading+1]]
    # Even integers keep the diagonal/sum intersections integral.
    unit = 2*lcm(*(v.denominator for row in panels.values() for pair in row for v in pair))
    return unit, {key: [(int(a*unit), int(b*unit)) for a, b in row]
                  for key, row in panels.items()}


def project(x, y, C, U, stop):
    """Closed hulls of possible t, restricted to (0,stop) at use."""
    a, b = x
    c, d = y
    if a <= U and c <= U and b >= -U and d >= -U and a <= d and c <= b:
        return [(0, stop)]  # s=0 permits all t.
    result = []
    for xl, xh, yl, yh in ((a, b, c, d), (-b, -a, -d, -c)):
        # p=t*|s|, q=(1-t)*|s|. Change sign of u as well as the boxes.
        # [-U,U], [xl-p,xh-p] and [yl-q,yh-q] must intersect.
        l, h = max(0, xl-U), xh+U
        r, z = max(0, yl-U), yh+U
        m, n = xl-yh, xh-yl
        if l > h or r > z or l+r > C or h-r < m or l-z > n:
            continue
        # Intersect each nonparallel pair of boundary lines.
        pts = [(p, q) for p in (l, h) for q in (r, z, p-m, p-n, C-p)]
        pts.extend((p, q) for q in (r, z) for p in (q+m, q+n, C-q))
        pts.extend(((C+delta)//2, (C-delta)//2) for delta in (m, n))
        # The origin was handled above. On the rest, p/(p+q)
        # along a segment lies between the two endpoint ratios.
        low, high = 1, 0
        for p, q in pts:
            if l <= p <= h and r <= q <= z and p+q <= C and m <= p-q <= n:
                t = Q(p, p+q)
                low, high = min(low, t), max(high, t)
        if low <= high and low < stop and high > 0:
            result.append((low, min(high, stop)))
    return result


def hall(rows):
    """Discard impossible edges by tight sets. Return None on deficiency."""
    neighbors = [0]*(ALL+1)
    kept = list(rows)
    for group in range(1, ALL+1):
        bit = group & -group
        used = neighbors[group-bit] | rows[bit.bit_length()-1]
        neighbors[group] = used
        excess = used.bit_count() - group.bit_count()
        if excess < 0:
            return None
        if excess == 0:
            # Every matched column in a tight set is needed inside it.
            outside = ALL ^ group
            while outside:
                bit = outside & -outside
                kept[bit.bit_length()-1] &= ~used
                outside -= bit
    return kept


def date_support(X, Y, C, U, stop):
    edges = {}
    rows = []
    for i, x in enumerate(X):
        mask = 0
        for j, y in enumerate(Y):
            pieces = project(x, y, C, U, stop)
            if pieces:
                edges[i, j] = pieces
                mask |= 1 << j
        if not mask:
            return None
        rows.append(mask)
    kept = hall(rows)
    if kept is None:
        return None
    return {(i, j): value for (i, j), value in edges.items() if kept[i] >> j & 1}


def link_failure(weeks, label):
    date, wave = {"link_8a_10a": (10, 0), "link_8b_12b": (12, 1)}[label]
    left, right = [], []
    for when, dest in ((8, left), (date, right)):
        for i in range(N):
            dest.append([pair for key, parts in weeks[when].items()
                         if key[wave] == i for pair in parts])
    # Each surviving interval contains an interior ratio. An overlap at
    # 0 or stop alone would need a discarded single-point interval.
    adjacency = [sum(1 << j for j, b in enumerate(right)
                     if any(x <= v and u <= y for x, y in a for u, v in b))
                 for a in left]
    return hall(adjacency) is None


def certificates(path):
    result = defaultdict(dict)
    for key, (u, tr, w, a, b, t) in read(path, "U,trajectory,week,a,b,t"):
        node = key + (int(u),)
        slot = int(tr), int(w)
        check(slot not in result[node], "repeated certificate slot")
        result[node][slot] = int(a)-1, int(b)-1, Q(t)
    return result


def check_certificate(slots, weeks, stop):
    ids = set(range(N))
    check(set(slots) == set(product(range(1, N+1), DATES)), "missing slots")
    for w in DATES:
        for k in (0, 1):
            check({slots[i+1, w][k] for i in ids} == ids, "not a permutation")
    for i in ids:
        t = slots[i+1, 8][2]
        check(0 < t < stop, "excluded ratio")
        for w in DATES:
            a, b, ratio = slots[i+1, w]
            check(t == ratio and any(l <= t <= h for l, h in weeks[w].get((a, b), ())),
                  "fixed ratio outside polygon")


def previous(u):
    if u is None:
        return US[-1]
    check(u in US, "off-grid bound")
    return US[US.index(u)-1] if u else None


def run(root, directory):
    sys.path.insert(0, str(root/"validation"/"next"/"shayan"))
    from trough import data
    readings = data(root)
    rows = list(read(directory/"grid.csv", "visit_min_U,joint_min_U,last_failed_U,exclusion"))
    cert = certificates(directory/"certificates.csv")
    groups = list(product("AB", (1, 2), (2, 4), (1, -1), ("either", "higher")))
    expected = {g+(c,) for g, c in product(groups, CS)}
    grid = dict(rows)
    check(set(grid) == expected and len(rows) == len(grid), "incomplete grid")
    counts = Counter()
    checked = set()
    for group in groups:
        unit, panels = boxes(readings, group)
        stop = Q(1, 2) if group[-1] == "higher" else Q(1)
        for C in CS:
            key = group+(C,)
            v, j, last, reason = grid[key]
            v, j, last = [int(k) if k else None for k in (v, j, last)]
            check(previous(j) == last, ("wrong previous U", key))
            cache = {}

            def visits(U):
                if U not in cache:
                    weeks = {}
                    for w in DATES:
                        edges = date_support(panels[w, "a"], panels[w, "b"], C*unit, U*unit, stop)
                        if edges is None:
                            weeks = None
                            break
                        weeks[w] = edges
                    cache[U] = weeks
                return cache[U]

            # Monotonicity covers all U below a failure and all C above a fit.
            if v is not None:
                check(visits(v), ("false visit fit", key))
            if previous(v) is not None:
                check(not visits(previous(v)), ("missed visit fit", key))
            if last is not None:
                bad = visits(last)
                if reason == "visit":
                    check(not bad, ("visit failure unsupported", key))
                else:
                    check(bad and link_failure(bad, reason), ("link failure unsupported", key, last))
                counts[reason] += 1
            if j is not None:
                check(v is not None and v <= j, ("visit/joint conflict", key))
                if key+(j,) in cert:
                    check_certificate(cert[key+(j,)], visits(j), stop)
                    checked.add(key+(j,))
                check(any(group+(c, j) in checked for c in CS if c <= C),
                      ("no supporting assignment", key))
                counts["positive"] += 1
    check(set(cert) == checked, "unchecked certificate")
    print("PASS", len(grid), "grid rows,", len(checked), "certificates,", dict(counts))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=HERE.parents[2])
    parser.add_argument("--dir", type=Path, default=HERE)
    args = parser.parse_args()
    run(args.root.resolve(), args.dir.resolve())
