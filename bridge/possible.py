"""Which whole bilateral intervals could contain a same-eye V fall and S rise?"""
import argparse
from collections import Counter
from itertools import product
from pathlib import Path

from tie_check import SOURCE, both, projection


def splits(total, cap):
    return [(x, total-x) for x in range(cap+1) if 0 <= total-x <= cap]


def terminal(data, cap):
    options = [splits(rows[12][2], cap) for rows in data.values()]
    feasible = [p for p in product(*options) if cap == 4 or sum(q.count(3) for q in p) == 6]
    per_mouse = [set(q) for q in zip(*feasible)]
    # Verify that all combinations of the projected end states are jointly valid.
    assert set(feasible) == set(product(*per_mouse)) and feasible
    return dict(zip(data, per_mouse))


def hit(a, b):
    (s, v), (t, u) = a, b
    return any(s[e] < t[e] and v[e] > u[e] for e in (0, 1))


def audit(data, cap):
    ends = terminal(data, cap)
    possible, forced, flags = set(), set(), Counter()
    for m, g in data.items():
        # Can one history realize all possible hits? Can another avoid all optional hits?
        def states(w):
            s = ends[m] if w == 12 else splits(g[w][2], cap)
            return set(product(s, splits(g[w][3], 4)))
        left = high = low = states(1)
        for w in range(1, 12):
            right = states(w+1)
            a, b = g[w], g[w+1]
            vmax = min(4, a[3])
            vmin = max(0, b[3]-4)
            smax = max(x for x, _ in ends[m]) if w == 11 else min(cap, b[2])
            smin = max(0, a[2]-cap)
            can = vmax > vmin and smax > smin
            observed = {(p, q): hit(p, q) for p, q in product(left, right)}
            assert can == any(observed.values())
            must = all(observed.values())
            low = {q for (p, q), h in observed.items() if p in low and h == must}
            high = {q for (p, q), h in observed.items() if p in high and h == can}
            assert low and high, "No common path"
            left = right
            if must:
                forced.add((m, w))
            if can:
                possible.add((m, w))
                for score, full in (("F", False), ("T", True)):
                    delta = both(b, full)[0] - both(a, full)[0]
                    flags[score, (delta > 0) - (delta < 0)] += 1
                flags["V"] += b[3] < a[3]
                flags["VS"] += b[3] < a[3] and b[2] > a[2]
        print(m, "candidate start weeks", *sorted(t for i, t in possible if i == m))
    visits = {(m, t) for m, w in possible for t in (w, w+1)}
    print("S cap", cap, "candidate intervals", len(possible), "distinct endpoints", len(visits))
    print("Forced", sorted(forced))
    for name in ("F", "T"):
        print(name, "fall/tie/rise among candidates", *(flags[name, s] for s in (-1, 0, 1)))
    print("Among candidates with bilateral V fall:", flags["V"], "with S rise too:", flags["VS"])
    assert forced == {("M4", 7)}
    if cap == 3:
        assert (len(possible), len(visits), flags["V"], flags["VS"]) == (50, 58, 19, 7)
        assert [flags[k, i] for k in ("F", "T") for i in (-1, 0, 1)] == [3, 9, 38, 10, 5, 35]
    return possible


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("projection", type=Path, nargs="?", default=SOURCE)
    rows = projection(parser.parse_args().projection)
    primary = audit(rows, 3)
    relaxed = audit(rows, 4)
    assert relaxed == primary | {("M4", 11)} and len(relaxed) == 51
