"""Robustness of the two-stage screen. Read recorded grades, not latent truth."""
import argparse
from itertools import combinations, pairwise, product
from pathlib import Path
from certificate import read, require, DEFAULT, DEFER

# Conditional deferrals for the one-under-read model, chosen from aggregate scores.
FREE_DEFER = {
    "M1": {4, 6}, "M2": {6, 9}, "M3": {5, 9},
    "M4": {2, 10}, "M5": {2, 12}, "M6": {2, 4, 10, 12},
}
# name, structural cap, six grade-3 ends, latent rule, expected results
# Results: candidate intervals, fixed visits, favorable visits, simultaneous intervals.
CASES = (
    ("recorded", 3, True, "none", (50, 58, 39, 50)),
    ("no terminal count", 3, False, "none", (50, 58, 39, 50)),
    ("cap 4", 4, False, "none", (51, 60, 41, 51)),
    ("one possible error", 3, True, "free", (55, 65, 51, 51)),
    ("no increase on V fall", 3, True, "ordered", (50, 58, 39, 50)),
)


def allocations(v, s, cap, terminal):
    return {((a, b), (v-a, s-b)) for a, b in product(range(5), range(cap+1))
            if 0 <= v-a <= 4 and 0 <= s-b <= cap
            and not (terminal and 3 in (b, s-b))}


def potential(x, y, rule):
    # Adding a point to earlier S cannot help the event. At the later
    # visit it can turn only a tie into a rise, and only in the free case.
    return any(a > b and (t > s or (rule == "free" and t == s and t < 4 and b >= 2))
               for (a, s), (b, t) in zip(x, y))


def latent_edges(x, y, rule):
    """Enumerate before/after error positions, -1 meaning no error at this visit."""
    choices = (-1,) if rule == "none" else (-1, 0, 1)
    for before, after in product(choices, repeat=2):
        if before >= 0 and after >= 0:
            continue
        if any(i >= 0 and (state[i][0] < 2 or state[i][1] >= 4)
               for state, i in ((x, before), (y, after))):
            continue
        if rule == "ordered" and after >= 0 and x[after][0] > y[after][0]:
            continue
        event = any(a > b and t+(after == j) > s+(before == j)
                    for j, ((a, s), (b, t)) in enumerate(zip(x, y)))
        yield before, after, event


def analyze(m, seq, cap, terminal, rule):
    # As in certificate.py, the last M6 total must split as 1 and 2
    # when the six terminal grade-3 eyes are required.
    weeks = {w: allocations(*seq[w], cap, terminal and m == "M6" and w == 12)
             for w in range(1, 13)}
    pending = {w: {x: set() for x in states} for w, states in weeks.items()}
    edges = set()
    # First pass: all possible intervals over individual uncertainty sets.
    for u, v in pairwise(weeks):
        for x, y in product(weeks[u], weeks[v]):
            if potential(x, y, rule):
                edges.add((u, v))
                pending[u][x].add(v)
                pending[v][y].add(u)
    active = set().union(*edges)

    # Two different path checks. 1. Can one recorded profile require
    # every candidate visit, with an unresolved offset anywhere? 2. With
    # one fixed offset history, how many intervals can actually qualify?
    cover = {(x, False) for x in weeks[1]}
    budget = {(x, -1, 0): 0 for x in weeks[1]}  # week 1 has V < 2
    require(seq[1][0] < 2, "first visit would need offset enumeration")
    for u, v in pairwise(weeks):
        nxt, scores = set(), {}
        for x, y in product(weeks[u], weeks[v]):
            opts = list(latent_edges(x, y, rule))
            open_edge = any(hit for _, _, hit in opts)
            require(open_edge == potential(x, y, rule), "local rule disagrees")
            for prior in (True, False):
                if (x, prior) in cover and (u not in active or prior or open_edge):
                    nxt.add((y, open_edge))
            for before, after, hit in opts:
                for used in (0, 1):
                    prev = x, before, used
                    if prev in budget and used+(after >= 0) <= 1:
                        key = y, after, used+(after >= 0)
                        scores[key] = max(scores.get(key, -1), budget[prev]+hit)
        cover, budget = nxt, scores
    require(any(flag or 12 not in active for _, flag in cover), "no worst-case profile")
    clean = max(n for (_, _, used), n in budget.items() if not used)
    gain = max(budget.values()) - clean

    # A feasible final skip set cannot hide an entirely unread candidate.
    # One consistent state per read visit must close all adjacent skips.
    def feasible(skips):
        return (all(i not in skips or j not in skips for i, j in edges)
                and all(any(s.isdisjoint(skips) for s in pending[w].values())
                        for w in active-skips))

    largest = max(k for k in range(len(active)+1)
                  if any(feasible(set(z)) for z in combinations(sorted(active), k)))
    defer = (FREE_DEFER if rule == "free" else DEFER)[m]
    require(defer <= active and len(defer) == largest and feasible(defer), "deferral list")
    extra = {frozenset()}
    for w in active-defer:
        extra = {old | (s & defer) for old in extra for s in pending[w].values()}
    require(set(map(len, extra)) == set(range(largest+1)), "second stage range")
    return edges, active, len(active-defer), clean, gain


def run(path):
    data = read(path)
    reference = None
    for label, cap, terminal, rule, expected in CASES:
        rows = {m: analyze(m, seq, cap, terminal, rule) for m, seq in data.items()}
        if reference is None:
            reference = rows
        # At most one mouse in the whole cohort can consume the single error.
        peak = sum(r[3] for r in rows.values()) + max(r[4] for r in rows.values())
        result = (sum(len(r[0]) for r in rows.values()), sum(len(r[1]) for r in rows.values()),
                  sum(r[2] for r in rows.values()), peak)
        require(result == expected, label+" changed")
        print(label, "| candidate intervals, fixed visits, best visits, simultaneous intervals",
              *result)
        for m, r in rows.items():
            extra = r[0] - reference[m][0]
            if extra:
                print(" ", m, "extra pairs", sorted(extra), "extra visits",
                      sorted(r[1] - reference[m][1]))
    # M4 weeks 11 to 12. This is a hypothetical allocation, not a recovered side.
    a, b = ((3, 3), (2, 3)), ((2, 3), (1, 3))
    require(a in allocations(*data["M4"][11], 3, False)
            and b in allocations(*data["M4"][12], 3, False), "M4 example")
    require(potential(a, b, "free") and not potential(a, b, "ordered"), "M4 rule")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--projection", type=Path, default=DEFAULT)
    run(parser.parse_args().projection)
