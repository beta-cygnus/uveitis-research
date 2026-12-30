"""Aggregate, conditional OCT bounds for the Kiel dissertation. See OCT.md."""
import argparse
from collections import Counter
from itertools import combinations
from pathlib import Path

# Appendix EAU visit histograms of acuity x 1000. Within each visit the columns
# are fundus grade zero, 0.5 or 1, and 2–4. An acuity code of zero is a floor.
HIST = (
    ({367: 1, 397: 3, 428: 14, 458: 6, 489: 5, 519: 3}, {}, {}),
    ({306: 1, 367: 2, 397: 6, 428: 9, 458: 10, 489: 4}, {}, {}),
    ({397: 4, 428: 4}, {306: 1, 367: 3, 397: 1, 428: 5, 458: 2},
     {0: 2, 122: 1, 367: 1}),
    ({}, {397: 2}, {0: 13, 306: 1}),
    ({}, {306: 1}, {0: 2, 214: 1, 244: 2, 275: 1, 397: 1}),
)
# Joint counts for day 13 acuity, day 18 acuity and a strict fundus fall.
PAIRS = {(0, 0, True): 1, (0, 0, False): 1, (0, 214, False): 1,
         (0, 244, True): 2, (0, 275, True): 1, (397, 306, False): 1,
         (397, 397, False): 1}
T6 = ((32, 0, 0), (32, 0, 0), (8, 13, 3), (0, 2, 14), (0, 4, 4))


def verify(path):
    # Optional replay from the original PDF via the companion appendix reader.
    from check import read
    rows = {k: (f, a) for k, (g, f, a, c) in read(path).items() if g == 1}
    hist = tuple(tuple(Counter(a for (_, _, t), (f, a) in rows.items()
                               if d == t and int(f > 0) + int(f >= 4) == group)
                       for group in range(3)) for d in range(5))
    pairs = Counter()
    for (m, s, d), (g, b) in rows.items():
        if d == 4:
            f, a = rows[m, s, 3]
            pairs[a, b, g < f] += 1
    assert hist == HIST and pairs == PAIRS
    print('Appendix histograms and paired counts verified. Tables 6 and 17 entered by hand.')


def selections(indices, count):
    return [set(ids) for ids in combinations(indices, count)]


def possible_twice_sum(n, hundredths):
    # Mean within half a printed unit, even allowing both rounding endpoints.
    return [s for s in range(2 * n, 225 * n) if abs(100 * s - 2 * n * hundredths) <= n]


def replay():
    dates = [sum((Counter(h) for h in groups), Counter()) for groups in HIST]
    assert [sum(h.values()) for h in dates] == [sum(row) for row in T6]
    pool = sum(dates, Counter())
    assert sum(pool.values()) == 112
    # Twice each midrank, counting ties exactly.
    rank = {a: 1 + pool[a] + 2 * sum(n for b, n in pool.items() if b < a) for a in pool}
    assert sum(n * rank[a] for a, n in pool.items()) == 2 * 6328
    low = [sorted(h.elements())[:t[2]] for h, t in zip(dates, T6)]
    subtotal = [sum(rank[a] for a in values) for values in low]
    assert subtotal == [0, 0, 72, 283, 115]
    n2 = sum(row[2] for row in T6)
    assert possible_twice_sum(n2, 1119) == [sum(subtotal)] == [470]
    # The cutoffs select only fundus 2–4 for either choice at the last tie.
    assert all(not values or all(a > max(values) for h in groups[:2] for a in h)
               for values, groups in zip(low, HIST))
    grouped = [sum(sum(g[c].values()) for g in HIST) for c in range(3)]
    assert grouped == [72, 15, 25]  # pooled Table 10 gives 72, 16, 24
    # Feasibility check only. Set OCT 0 to fundus 0, compatible with both tallies.
    assert all(sum(g[0].values()) == row[0] for g, row in zip(HIST, T6))
    zero_sum = sum(rank[a] * n for g in HIST for a, n in g[0].items())
    one_sum = 2 * 6328 - zero_sum - sum(subtotal)
    assert zero_sum in possible_twice_sum(72, 7219)
    assert one_sum in possible_twice_sum(19, 4711)
    print('OCT 2 minima by date', [x / 2 for x in subtotal], 'sum', sum(subtotal) / 2)
    print('Feasible rank sums for OCT 0, 1, 2:', zero_sum / 2, one_sum / 2, sum(subtotal) / 2)

    pairs = list(Counter(PAIRS).elements())
    ids = set(range(len(pairs)))
    falls = {i for i, (_, _, lower) in enumerate(pairs) if lower}
    gains = {i for i, (a, b, _) in enumerate(pairs) if b > a}
    assert (len(falls), len(falls & gains)) == (4, 3)
    # Enumerate on the eight returning positions, ignoring order and identity.
    early = Counter(a for a, b, f in pairs)
    assert early <= dates[3] and Counter(b for a, b, f in pairs) == dates[4]
    omitted = dates[3] - early
    assert omitted == Counter({0: 7, 306: 1})
    margins, ranked = [], []
    for n in range(T6[3][2] - sum(omitted.values()), len(ids) + 1):
        for first in selections(ids, n):
            for last in selections(ids, T6[4][2]):
                both = first & last
                stats = (len(both), len(last - first), len(first - last),
                         len(both & falls), len(both & falls & gains))
                margins.append(stats)
                # Require the minimum rank multiset at each date. All eight
                # omitted day-13 readings have values below or at its cutoff.
                if (Counter(pairs[i][0] for i in first) + omitted == Counter(low[3])
                        and Counter(pairs[i][1] for i in last) == Counter(low[4])):
                    ranked.append(stats)
    limits = [(min(v), max(v)) for v in zip(*margins)]
    assert limits == [(2, 4), (0, 2), (2, 4), (0, 4), (0, 3)]
    assert ranked == [(4, 0, 2, 2, 1)] * 2
    print('Persistent, new 2, lower OCT, persistent with fall, also higher acuity')
    print('Daily counts only', limits)
    print('Conditional on rank inputs', ranked[0], 'under either tie choice')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--pdf', type=Path)
    args = parser.parse_args()
    if args.pdf:
        verify(args.pdf)
    replay()
