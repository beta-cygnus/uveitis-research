"""Independent check from the bilateral projection. Python 3.9+, standard library."""
import argparse
import csv
from io import StringIO
from itertools import combinations, product
from math import prod
from pathlib import Path

import value

SOURCE = Path(__file__).resolve().parents[2] / "components" / "projection.csv"
DEFER = ([4, 6, 10], [6, 9, 12], [5, 9], [2, 6, 10], [2, 6, 8, 12], [4, 8, 10, 12])


def check(ok):
    if not ok:
        raise ValueError("Unexpected certificate or cost result")


def states(v, s, special):
    return [(x, v-x, y, s-y) for x in range(5) for y in range(4)
            if 0 <= v-x <= 4 and 0 <= s-y <= 3 and not (special and 3 in (y, s-y))]


def event(x, y):
    return any(x[i] > y[i] and x[i+2] < y[i+2] for i in (0, 1))


def subsets(pool):
    for n in range(len(pool)+1):
        yield from map(frozenset, combinations(sorted(pool), n))


def solve(m, series, defer):
    w = {t: states(*series[t], m == 6 and t == 12) for t in range(1, 13)}
    edges = {t: {event(x, y) for x, y in product(w[t], w[t+1])} for t in range(1, 12)}
    # For each known state, which neighbors still matter if left unopened?
    def flags(t, x, label_only):
        result = set()
        for u in (t-1, t+1):
            if u in w:
                possible = {event(x, y) if u > t else event(y, x) for y in w[u]}
                if (len(possible) > 1 if label_only else True in possible):
                    result.add(u)
        return frozenset(result)

    def certify(label_only):
        need = {t: {flags(t, x, label_only) for x in w[t]} for t in w}
        # Unread pairs cannot have uncertain labels, or any possible event
        # if both original endpoints must be reviewed for positive windows.
        relevant = [{t, t+1} for t, r in edges.items()
                    if True in r and (not label_only or False in r)]
        mandatory = set().union(*(v for opts in need.values() for v in opts))
        least = next(q for q in subsets(w)
                     if all(e & q for e in relevant)
                     and all(any(r <= q for r in need[t]) for t in q))
        return need, mandatory, least

    source, fixed, min_source = certify(False)
    _, essential, min_label = certify(True)
    check(essential == fixed and defer <= fixed)
    first = fixed - defer
    check(len(first) == len(min_source))
    check(all(t in first or t+1 in first for t, r in edges.items() if True in r))
    support = {frozenset()}
    for t in first:
        support = {q | (r & defer) for q in support for r in source[t]}
    expected = {q for q in subsets(defer) if m != 6 or 12 not in q or 10 in q}
    check(support == expected)
    return len(fixed), len(first), len(min_label), len(support)


def grades(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = [(r["mouse"], int(r["week"]), int(r["vitreous"]), int(r["structure"]))
                for r in csv.DictReader(stream) if int(r["week"]) != 0]
    data = {(m, w): (v, s) for m, w, v, s in rows}
    check(len(data) == len(rows) == 72)
    check([data[f"M{i}", 12][1] for i in range(1, 7)] == [5, 5, 5, 6, 5, 3])
    # Four pairs totaling 5 and one totaling 6 already supply six end-grade 3s.
    stats = [solve(m, {t: data[f"M{m}", t] for t in range(1, 13)}, set(d))
             for m, d in enumerate(DEFER, 1)]
    fixed, opened, labels, support = zip(*stats)
    check((sum(fixed), sum(opened), sum(labels), prod(support)) == (58, 39, 36, 393216))
    check(labels == (6, 7, 7, 5, 7, 4) and support == (8, 8, 4, 8, 16, 12))


def costs():
    rates = value.UNIFORM.read_text(encoding="utf-8")
    rows = list(value.compare(value.rates(StringIO(rates)), screen=2*value.SCALE,
                              plan=value.SCALE, batch=3*value.SCALE))
    for n, *row in rows:
        a = 39+2+1+n+(3 if n else 0)
        check(row == [v*value.SCALE for v in (72, 60, 12, a, a, 72-a, 72-a, 60-a, 60-a)])
    unequal = rates.replace("1,0,0", "0.25,1,2.5")
    check(value.rates(StringIO(unequal))["first"][0] == 3750000)
    check(value.rates(StringIO(unequal), True)["first"][0] == 1250000)
    check(value.show(-value.amount("1.000001")) == "-1.000001")
    for bad in ("1e5", "0.0000001", "-1", "NaN", ""):
        try:
            value.amount(bad)
        except ValueError:
            continue
        raise AssertionError("Invalid cost accepted")
    try:
        value.rates(StringIO(rates.replace("omit,14", "omit,13")))
    except ValueError:
        pass
    else:
        raise AssertionError("Incomplete allocation accepted")
    # Compare sorting against every small admissible subset with uneven costs.
    weights = [3, 0, 7, 2, 19, 1]
    for n in range(7):
        possible = [sum(weights[i] for i in c) for c in combinations(range(6), n)
                    if 5 not in c or 4 in c]
        check(value.later_bounds(weights[:-2], 19, 1, n) == (min(possible), max(possible)))
    check(value.later_bounds([1]*17, 1, 100, 1) == (1, 1))
    check(value.later_bounds([1]*17, 1, 100, 2) == (2, 101))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("projection", nargs="?", default=SOURCE, type=Path)
    grades(cli.parse_args().projection)
    costs()
    print("PASS 58 fixed, 39 first, 393216 possible follow-up sets, 36 label-only best case and cost checks")
