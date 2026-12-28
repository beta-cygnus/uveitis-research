"""Independent enumeration of tied intervals in the six-mouse projection."""
import argparse
import csv
from itertools import product
from pathlib import Path


MICE = tuple(f"M{i}" for i in range(1, 7))
SOURCE = Path(__file__).resolve().parents[1] / "components" / "projection.csv"


def projection(path):
    g = {m: {} for m in MICE}
    with path.open(encoding="utf-8-sig", newline="") as src:
        reader = csv.reader(src)
        assert next(reader) == "mouse week three upper structure vitreous layer".split()
        for m, tick, *r in reader:
            w = int(tick)
            if w:
                assert w not in g[m]
                g[m][w] = tuple(map(int, r))
    assert all(set(x) == set(range(1, 13)) for x in g.values())
    assert [x[12][2] for x in g.values()] == [5, 5, 5, 6, 5, 3]
    # The first five mice thus account for exactly six terminal 3s.
    return g


def both(row, six):
    h, _, s, v, r = row
    return h + s + six*(v+r), s, v


def states(row, six):
    """A state is a pair of triples (score,S,V), with both eyes retained."""
    h, u, s, v, r = row
    def split(x, cap):
        return range(max(0, x-cap), min(x, cap)+1)
    cases = set()
    for a, b, c, d in product(range(h-u, u+1), split(s, 3), split(v, 4), split(r, 4)):
        one = a + b + six*(c+d), b, c
        cases.add((one, tuple(t-x for t, x in zip(both(row, six), one))))
    return cases


def gains(a, b):
    # An event always requires an increase of S in that very eye.
    n = [0]*4
    for (x, s, v), (y, t, u) in zip(a, b):
        if t > s:
            n[0] += y == x
            n[1] += y <= x
            n[2] += y == x and u < v
            n[3] += y <= x and u < v
    return tuple(n)


def add(x, y):
    return tuple(a+b for a, b in zip(x, y))


def tie_counts(rows, weeks, six):
    """Propagate possible four-count vectors keyed by the full shared visit."""
    previous = None
    reach = {(0,)*4}
    individual = []
    for w in weeks:
        if previous != w:
            tails = {a: reach for a in states(rows[w], six)}
        following = {}
        local = set()
        for b in states(rows[w+1], six):
            counts = set()
            for a, values in tails.items():
                inc = gains(a, b)
                local.add(inc)
                counts.update(add(v, inc) for v in values)
            following[b] = counts
        # A common zero-event witness is required for each interval.
        assert (0,)*4 in local
        if six and rows[w+1][2] > rows[w][2]:
            assert all(v[:2] == v[2:] for v in local)
        individual.append((w, *map(max, zip(*local))))
        previous, tails = w+1, following
        reach = set().union(*tails.values())
    assert (0,)*4 in reach
    maxima = tuple(map(max, zip(*reach)))
    assert maxima in reach
    return individual, maxima


def inspect(g, six):
    print("T" if six else "F", "down/tie/up each (n, S+, V-, both)")
    totals, limits = [(0,)*4]*3, (0,)*4
    for mouse, rows in g.items():
        buckets = [(0,)*4]*3
        ties = []
        for w in range(1, 12):
            x, s, v = both(rows[w], six)
            y, t, u = both(rows[w+1], six)
            q = 1+(y > x)-(y < x)
            buckets[q] = add(buckets[q], (1, t > s, u < v, t > s and u < v))
            if x == y:
                ties.append(w)
        assert mouse != "M6" or not ties  # Terminal S=1+2 then never enters the tie search.
        detail, maxima = tie_counts(rows, ties, six)
        limits = add(limits, maxima)
        totals = [add(i, j) for i, j in zip(totals, buckets)]
        print(mouse, *buckets, "tie maxima (start, =, <=, =V-, <=V-)", detail)
    print("all", *totals, "joint tied-week maxima", limits)
    expected = ([(12, 1, 12, 1), (5, 2, 3, 2), (49, 22, 8, 4)] if six else
                [(4, 0, 4, 0), (11, 0, 4, 0), (51, 25, 15, 7)])
    assert totals == expected
    assert limits == (6 if six else 8,)*4


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("projection", type=Path, nargs="?", default=SOURCE)
    data = projection(args.parse_args().projection)
    for use_all in (False, True):
        inspect(data, use_all)
