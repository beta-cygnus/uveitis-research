"""Check coherent three-date scaling. Add --book PATH for the original S4 data."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path
from trajectory import LEVELS, WINDOWS, need, parse

ONE = (F(1),) * 3
FIRST = (F(1), F(".98"), F(".96"))
SECOND = (F(1), F(1), F("1.054"))
ALTERNATE = (F(1), F(".996"), F(".996"))
LIMIT = SECOND[2]
WIDE = F("1.10")


def ratios(path):
    return tuple(path[j] / path[i] for i, j in WINDOWS)


def arithmetic():
    for path in (ONE, FIRST, SECOND, ALTERNATE):
        x, y, z = ratios(path)
        need(x*y == z and max(path)/min(path) <= LIMIT, "Incompatible dates")
    need(3 + 2 + 22 == 27 and 3 + 2 + 19 == 24, "Animal totals")
    print("Verified scale ratios. Testing wave directions requires --book.")


def signals(data, i, j):
    return [(a[i], a[j]) for a in data]


def signs(rows, h):
    for (b, p), (d, q) in rows:
        yield (h*d-b) * (h*q-p)


def strict(data, path):
    return all(v > 0 for (i, j), h in zip(WINDOWS, ratios(path))
               for v in signs(signals(data, i, j), h))


def possible(rows):
    """Can a single interval avoid all opposite signs, allowing ties?"""
    points = {1/WIDE, WIDE}
    for earlier, later in rows:
        for u, v in zip(earlier, later):
            if v and 1/WIDE < u/v < WIDE:
                points.add(u/v)
    knots = sorted(points)
    points.update((x+y)/2 for x, y in zip(knots, knots[1:]))
    return any(all(value >= 0 for value in signs(rows, h)) for h in points)


def grouped(rows, key):
    groups = defaultdict(list)
    for (eye, strength), data in rows.items():
        groups[key(eye, strength)].append(data)
    return groups


def obstruction(rows, partition):
    # A failure on just one window precludes any three-date solution.
    groups = grouped(rows, partition)
    return tuple(any(not possible(signals(v, i, j)) for v in groups.values())
                 for i, j in WINDOWS)


def exact_limit(rows):
    # Identify the unique late DA10 case with b up and P down. It binds even
    # if this single comparison can choose its scale independently of all others.
    cases = [(b, p, d, q) for (_, level), (_, (b, p), (d, q)) in rows.items()
             if level == 1 and b < d and p > q]
    need(len(cases) == 1, "Late DA10 direction")
    b, p, d, q = cases[0]
    need(q > 0 and b/d < 1/WIDE and 1 < p/q < LIMIT, "One-sided lower bound")
    need(round(p/q * 10**12) == 1053032234566, "Boundary changed")
    return p/q


def verify_patterns(rows, n_flexible):
    lower = exact_limit(rows)
    animals = grouped(rows, lambda eye, l: eye[:2])
    bins = Counter()
    ties = 0
    for data in animals.values():
        first, second = strict(data, FIRST), strict(data, SECOND)
        bins[first, second] += 1
        if first:
            continue
        # For every mouse needing the second path, each difference is affine
        # in its last multiplier. Its sign stays strict above the limiting tie.
        need(second, "Neither sequence works")
        for series in data:
            for i, j in WINDOWS:
                lo = lower if j == 2 else F(1)
                hi = LIMIT if j == 2 else F(1)
                for before, after in zip(series[i], series[j]):
                    start, end = lo*after-before, hi*after-before
                    need(end and start*end >= 0, "Interior sign change")
                    ties += start == 0
    need(bins == {(True, False): 3, (False, True): 2, (True, True): n_flexible},
         "Pattern counts")
    need(ties == 1, "Boundary tie")
    print(len(animals), "mice. Only first 3, only second 2, either", n_flexible,
          "threshold rounded to 12 decimals", f"{float(lower):.12f}")


def source(book):
    dates = parse(book)
    common = {k for k in set.intersection(*map(set, dates))
              if all(min(day[k][l]) > 0 for l in LEVELS for day in dates)}
    rows = {(k, l): tuple((b, b-a) for day in dates for a, b in [day[k][l]])
            for k in common for l in LEVELS}
    need(len(rows) == 98, "Joint roster")
    for label, key, expected in (
        ("one", lambda k, l: 0, (True, True, False)),
        ("strength", lambda k, l: l, (True, False, False)),
        ("cohort", lambda k, l: k[0], (False, True, False)),
        ("side", lambda k, l: k[2], (True, True, False)),
        ("cohort and side", lambda k, l: (k[0], k[2]), (False, True, False)),
    ):
        result = obstruction(rows, key)
        need(result == expected, label + " interval check")
        print(label, "impossible at 1.10 for 1–3, 3–6, 1–6", result)
    by_strength = grouped(rows, lambda k, l: (k[0], l))
    paths = {(0, LEVELS[0]): ONE, (0, LEVELS[1]): ALTERNATE,
             (1, LEVELS[0]): SECOND, (1, LEVELS[1]): FIRST}
    need(by_strength.keys() == paths.keys() and
         all(strict(data, paths[k]) for k, data in by_strength.items()), "Cohort and strength")
    verify_patterns(rows, 22)
    positive = {k for k in common if all(p > 0 for l in LEVELS for b, p in rows[k, l])}
    need(len(positive) == 43, "Positive peaks")
    verify_patterns({key: val for key, val in rows.items() if key[0] in positive}, 19)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--book", type=Path)
    args = parser.parse_args()
    arithmetic()
    if args.book:
        source(args.book)
