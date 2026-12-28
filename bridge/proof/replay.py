"""Independent replay of all visit budgets using an exact missed-event identity."""
from argparse import ArgumentParser
from collections import defaultdict
import csv
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
MICE = tuple(f"M{i}" for i in range(1, 7))
MODES = ("unrestricted", "force_M4", "all_mice", "all_seven")


def check(condition, why):
    if not condition:
        raise ValueError(why)


def load(path):
    t = defaultdict(dict)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            m, w = row["mouse"], int(row["week"])
            check(w not in t[m], "duplicate week")
            t[m][w] = int(row["vitreous"]), int(row["structure"])
    check(set(t) == set(MICE) and all(set(a) == set(range(13)) for a in t.values()),
          "unexpected roster")
    check([t[m][12][1] for m in MICE] == [5, 5, 5, 6, 5, 3], "unexpected final S")
    return t


def certify(series):
    possible, bilateral, doubles = set(), set(), set()

    def count(x, y):
        return sum(x[j] > y[j] and x[j+1] < y[j+1] for j in (0, 2))

    for m in MICE:
        t = series[m]
        # Four 5s and one 6 account for all six eyes ending at S=3.
        # The remaining bilateral total of 3 must split as 1+2 or 2+1.
        states = {}
        for w in range(1, 13):
            v, s = t[w]
            states[w] = {(a, b, v-a, s-b) for a, b in product(range(5), range(4))
                         if 0 <= v-a <= 4 and 0 <= s-b <= 3
                         and not (m == "M6" and w == 12 and 3 in (b, s-b))}
            check(states[w], "no allowed grade allocation")

        maxima = {}
        for w in range(1, 12):
            high = max(count(x, y) for x, y in product(states[w], states[w+1]))
            maxima[w] = high
            if high:
                possible.add((m, w))
            if high == 2:
                doubles.add((m, w))
            if t[w][0] > t[w+1][0] and t[w][1] < t[w+1][1]:
                bilateral.add((m, w))

        if m == "M4":
            check(max(count(x, y)+count(y, z)
                      for x, y, z in product(states[8], states[9], states[10])) == 2,
                  "M4 conflict changed")
        # Construct exact simultaneous support without using schedule weights.
        for exception in ((8, 9) if m == "M4" else (None,)):
            reachable = states[1]
            for w in range(1, 12):
                target = maxima[w] - int(exception == w)
                reachable = {y for y in states[w+1]
                             if any(count(x, y) == target for x in reachable)}
            check(reachable, "required full-history witness missing")
    check(doubles == {("M2", 2), ("M4", 9)} and len(possible) == 50, "identity changed")
    check(len(bilateral) == 7 and bilateral <= possible, "unexpected bilateral examples")
    return possible, bilateral


def optimize(possible, bilateral, mode, by_windows=False):
    """Sweep all 72 binary visit choices, including irrelevant or unused ones."""
    # Ranking is by benefit (51 minus worst loss), covered windows, anchor,
    # mice represented, bilateral examples, then negative integer week masks.
    best = {0: (0, 0, 0, 0, 0, (0,)*6)}
    for index, mouse in enumerate(MICE):
        paths = {(spent, False, False, False): rank for spent, rank in best.items()}
        for w in range(1, 13):
            edge = mouse, w-1
            anchor = edge == ("M4", 7)
            shown = edge in bilateral
            next_paths = {}
            for (cost, prev, represented, prior8), rank in paths.items():
                for read in (False, True):
                    keep = read and prev and edge in possible
                    if not keep and ((mode == "force_M4" and anchor)
                                     or (mode == "all_seven" and shown)):
                        continue
                    # Reward covering M2's double; penalize covering M4 8→9
                    # without covering M4 9→10. Both are known by this step.
                    bonus = int(keep and edge == ("M2", 2)) - int(prior8 and not keep)
                    benefit, pairs, forced, mice, examples, masks = rank
                    chosen = list(masks)
                    chosen[index] -= read << (w-1)
                    candidate = (benefit + keep + (0 if by_windows else bonus),
                                 pairs+keep, forced+(keep and anchor),
                                 mice+(keep and not represented), examples+(keep and shown),
                                 tuple(chosen))
                    state = cost+read, read, represented or keep, keep and edge == ("M4", 8)
                    if state not in next_paths or candidate > next_paths[state]:
                        next_paths[state] = candidate
            paths = next_paths
        best = {}
        for (spent, _, represented, _), rank in paths.items():
            if mode == "all_mice" and not represented:
                continue
            if spent not in best or rank > best[spent]:
                best[spent] = rank
    # At most the budget. Prefer lower expenditure before breaking mask ties.
    return {b: max((*r[:5], -c, r[5]) for c, r in best.items() if c <= b)
            for b in range(min(best), 73)}


def replay(projection, cost):
    possible, bilateral = certify(load(projection))
    expected = []
    loss = {}
    for mode in MODES:
        eyes = optimize(possible, bilateral, mode)
        windows = optimize(possible, bilateral, mode, by_windows=True)
        loss[mode] = {}
        for budget, (gain, n, a, m, r, neg_cost, masks) in eyes.items():
            loss[mode][budget] = 51-gain
            record = dict(policy=mode, budget=budget, used=-neg_cost, missed_eyes_max=51-gain,
                          covered_windows=n, missed_windows_max=50-n,
                          optimum_missed_windows=50-windows[budget][1],
                          anchor=a, represented=m, bilateral_events=r)
            for mouse, neg_mask in zip(MICE, masks):
                record[mouse] = "|".join(str(w) for w in range(1, 13)
                                         if (-neg_mask) & (1 << (w-1)))
            expected.append({k: str(v) for k, v in record.items()})
    with cost.open(encoding="utf-8-sig", newline="") as stream:
        check(len(expected) == 264 and list(csv.DictReader(stream)) == expected,
              "schedule or result differs from cost.csv")
    a, b = loss["unrestricted"], loss["force_M4"]
    check(all(a[i] == 51-i and b[i] == 52-i for i in range(2, 12)), "small budgets")
    check(all(b[i]-a[i] == int(i <= 11 or i in (21, 22)) for i in b), "anchor cost")
    print("Verified 264 choices, including every week mask and tie field.")
    print("Extra worst-case eye events missed when forcing M4: +1 at 2-11 and 21-22 visits.")


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--projection", type=Path, default=HERE.parents[1]/"components"/"projection.csv")
    cli.add_argument("--cost", type=Path, default=HERE.parent/"cost.csv")
    args = cli.parse_args()
    replay(args.projection, args.cost)
