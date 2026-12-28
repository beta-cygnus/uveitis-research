"""Exact side-allocation scenarios for measured b-wave pairs. No causal model."""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from math import comb
from statistics import mean
import sys
from compare import load, require, ratio, verify
from heldout import grouping, partition


@lru_cache(None)
def distribution(n, r, l, total, right):
    """Pick a uniform right subset, then a uniform disjoint left subset.

    r and l count disjoint categories. An animal can meet at most one orientation
    when both responses are positive and the threshold is strictly below 1.
    """
    require(0 <= r and 0 <= l and r + l <= n and 0 <= right <= total <= n, "Invalid counts")
    left = total - right
    counts = [0] * (total + 1)
    neither = n - r - l
    for hits in range(min(r, right) + 1):
        for inverse in range(min(l, right - hits) + 1):
            other = right - hits - inverse
            if other > neither:
                continue
            ways = comb(r, hits) * comb(l, inverse) * comb(neither, other)
            possible = l - inverse
            for extra in range(min(possible, left) + 1):
                counts[hits + extra] += ways * comb(possible, extra) * comb(n - right - possible, left - extra)
    denom = comb(n, right) * comb(n - right, left)
    require(sum(counts) == denom, "Incomplete enumeration")
    return tuple(Fraction(c, denom) for c in counts)


def by_date(rows, wave, threshold):
    days = grouping(rows, "day")
    out = {}
    for day, sample in days.items():
        # Exact inclusive comparisons on decimal inputs, no rounded ratios.
        r = l = 0
        for row in sample:
            right, left = row[wave + "_R"], row[wave + "_L"]
            require(min(right, left) > 0 and 0 < threshold < 100, "Positive values required")
            r += 100 * right <= (100-threshold) * left
            l += 100 * left <= (100-threshold) * right
        out[day] = (len(sample), r, l)
    return out


def outcome(days, size, right):
    # Combine equal types before fraction arithmetic. Dates have equal weight.
    multiplicity = Counter(days)
    require(days, "No eligible dates")
    cols = [0] * (size + 1)
    for key, repeats in multiplicity.items():
        for j, probability in enumerate(distribution(*key, size, right)):
            cols[j] += probability * repeats
    values = [v / len(days) for v in cols]
    require(sum(values) == 1, "Probability conservation")
    return values


def table(mice):
    _, data = partition(mice)
    paired = {w: [r for r in data if ratio(r, w) is not None] for w in ("dark", "light")}
    both = [r for r in paired["dark"] if ratio(r, "light") is not None]
    target = [["condition", "set", "era", "shortfall_percent", "size", "right_index",
               "dates", "mice", "at_least_half", "mean_count"] + ["exactly_" + str(i) for i in range(9)]]
    for w, sample in paired.items():
        for pool, rows in (("all", sample), ("common", both)):
            for cutoff in (10, 20, 30):
                by = by_date(rows, w, cutoff)
                for k in (4, 6, 8):
                    for era, start, end in (("all", 2019, 2026), ("through 2023", 2019, 2023),
                                            ("2024", 2024, 2024), ("2025–26", 2025, 2026)):
                        days = [v for d, v in by.items() if v[0] >= k and start <= int(d[:4]) <= end]
                        if not days:
                            continue
                        for side in (k, k//2, 0):
                            p = outcome(days, k, side)
                            result = [sum(p[k//2:]), sum(j*v for j, v in enumerate(p)), *p]
                            target.append([w, pool, era, cutoff, k, side, len(days), sum(t[0] for t in days),
                                           *(f"{float(v):.10f}" for v in result), *([""] * (8-k))])
    return target


if __name__ == "__main__":
    require(sys.argv[1:] in ([], ["--write"]), "Arguments")
    results = table(load())
    verify("scenarios.csv", results, "--write" in sys.argv)
    for row in results:
        if row[3:5] == [20, 6] and (row[2] == "all" or row[:2] == ["dark", "all"]):
            print(*row[:10])
