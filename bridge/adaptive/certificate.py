"""Exact two-stage archive screen under the recorded Shome grade constraints.

Stdlib Python 3.10+. This file uses no output of the fixed screening analysis.
The default input is ../../components/projection.csv relative to this script.
"""
import argparse
import csv
from itertools import combinations, pairwise, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT = HERE.parent.parent / "components" / "projection.csv"
# Chosen after inspecting aggregate scores. These are deferred, not skipped.
DEFER = {
    "M1": {4, 6, 10},
    "M2": {6, 9, 12},
    "M3": {5, 9},
    "M4": {2, 6, 10},
    "M5": {2, 6, 8, 12},
    "M6": {4, 8, 10, 12},
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    observed = {m: {} for m in DEFER}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            m, w = row["mouse"], int(row["week"])
            v, s = int(row["vitreous"]), int(row["structure"])
            require(m in observed and w not in observed[m], "unexpected visit")
            require(0 <= v <= 8 and 0 <= s <= 6, "outside recorded caps")
            observed[m][w] = (v, s)
    for seq in observed.values():
        require(set(seq) == set(range(13)) and seq.pop(0) == (0, 0), "roster changed")
    require([seq[12][1] for seq in observed.values()] == [5, 5, 5, 6, 5, 3],
            "terminal reduction no longer applies")
    return observed


def legal(pair, last_m6=False):
    """All paired-eye (V,S) states for a single visit."""
    v, s = pair
    # Four end totals of 5 and one of 6 consume the six grade-3 eyes.
    # M6's final 3 must be 1+2 or 2+1. Other weeks remain unconstrained.
    return {((x, y), (v-x, s-y)) for x, y in product(range(5), range(4))
            if 0 <= v-x <= 4 and 0 <= s-y <= 3
            and not (last_m6 and 3 in (y, s-y))}


def hit(a, b):
    """The same eye has lower V and higher S at the later visit."""
    return any(v0 > v1 and s0 < s1 for (v0, s0), (v1, s1) in zip(a, b))


def open_neighbors(weeks, known, state):
    """Unknown adjacent weeks that could still form an event with this state."""
    require(state in weeks[known], "grades do not reconcile with the published totals")
    pending = set()
    if any(hit(x, state) for x in weeks.get(known-1, ())):
        pending.add(known-1)
    if any(hit(state, y) for y in weeks.get(known+1, ())):
        pending.add(known+1)
    return frozenset(pending)


def second_stage(weeks, first, records):
    """Apply to complete original records only. Never infer a missing flag."""
    require(set(records) == set(first), "every first-stage record is needed")
    pending = set()
    for w in first:
        pending.update(open_neighbors(weeks, w, records[w]))
    return pending - set(first)


def solve(m, seq):
    weeks = {w: legal(pair, (m, w) == ("M6", 12)) for w, pair in seq.items()}
    need = {w: {open_neighbors(weeks, w, x) for x in states}
            for w, states in weeks.items()}
    edges = {(w, t) for w, t in pairwise(sorted(seq))
             if any(hit(x, y) for x, y in product(weeks[w], weeks[t]))}
    active = {u for edge in edges for u in edge}

    # A single realizable history with an event on every possible edge.
    ends = weeks[1]
    for w in range(2, 13):
        ends = {y for y in weeks[w] if any(hit(x, y) == ((w-1, w) in edges)
                                           for x in ends)}
    require(ends, "worst-case witness not found")

    # Characterize every possible set left unread by a valid review, even
    # when earlier choices were adaptive. No skipped pair can be adjacent
    # across a possible edge. A read visit must have ONE allocation excluding
    # all its incident skipped neighbors simultaneously. These conditions
    # suffice because the visits have no other coupling in this model.
    def attainable(skipped):
        return (all(not (u in skipped and v in skipped) for u, v in edges)
                and all(any(flags.isdisjoint(skipped) for flags in need[w])
                        for w in active - skipped))

    maximum = max(k for k in range(len(active)+1)
                  if any(attainable(set(z)) for z in combinations(sorted(active), k)))
    defer = DEFER[m]
    require(defer <= active and len(defer) == maximum and attainable(defer),
            "displayed review list does not attain the optimum")
    first = active - defer
    # Propagate distinct sets of second-stage visits. A shared deferred
    # neighbor is counted once, regardless of which earlier read needs it.
    support = {frozenset()}
    for w in first:
        support = {old | (flags & defer) for old in support for flags in need[w]}
    sizes = set(map(len, support))
    require(sizes == set(range(maximum+1)), "unexpected second-stage range")

    favorable = {w: next(x for x in weeks[w]
                         if open_neighbors(weeks, w, x).isdisjoint(defer)) for w in first}
    require(not second_stage(weeks, first, favorable), "favorable example failed")
    if m == "M5":
        require({6, 8} <= defer and 7 in first, "example not covered")
        hypothetical = ((2, 0), (4, 3))
        require(not open_neighbors(weeks, 7, hypothetical), "example changed")
        # Check the opposite case with exactly the same aggregate at week 7.
        alternate = ((2, 3), (4, 0))
        require(open_neighbors(weeks, 7, alternate) == {6, 8}, "contrast changed")
        require(second_stage(weeks, first, {**favorable, 7: alternate}) == {6, 8},
                "intermediate workload check")
    return len(edges), active, first, sizes


def run(path):
    edges = placed = reads = 0
    extras = {0}
    for m, seq in read(path).items():
        n, active, first, sizes = solve(m, seq)
        edges += n
        placed += len(active)
        reads += len(first)
        extras = {x+y for x, y in product(extras, sizes)}
        print(m, "initial candidates", len(active), "first", *sorted(first),
              "defer", *sorted(active-first))
    require((edges, placed, reads) == (50, 58, 39) and extras == set(range(20)),
            "published totals changed")
    print("50 possible intervals, 58 candidate visits out of 72.")
    print("First stage 39, additional visits 0 to 19. No guaranteed gain over 58.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--projection", type=Path, default=DEFAULT)
    run(cli.parse_args().projection)
