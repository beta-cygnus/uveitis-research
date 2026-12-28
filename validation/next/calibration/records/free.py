"""Common fitted baseline across visits, no limit on shared offsets. Exact arithmetic."""
from fractions import Fraction as F


def _require(ok, reason):
    if not ok:
        raise ValueError(reason)


def free_fit(base, later, pct):
    """Return a bool for one eye. Input visits have ordered pairs (A, B) by step."""
    visit = (tuple(base), *(tuple(row) for row in later))
    n = len(visit[0])
    _require(1 <= n <= 16 and len(visit) > 1, "Need 1-16 steps and a later visit.")
    _require(all(len(row) == n for row in visit), "Inconsistent step count.")
    e = F(pct)/100
    _require(0 <= e <= F(1, 2), "Use 0 to 50 percent.")

    def interval(pair):
        a, b = map(F, pair)
        _require(a > 0 and b > 0, "Expected two positive magnitudes per step.")
        # The common positive divisor 1-e**2 is suppressed.
        d, radius = b-a, e*(a+b)
        return d-radius, d+radius

    raw = [[interval(pair) for pair in row] for row in visit]
    columns = []
    for values in zip(*raw):
        if all(lo <= 0 <= hi for lo, hi in values):
            continue  # Set this baseline difference to zero.
        if any(hi < 0 for _, hi in values):
            values = [(-hi, -lo) for lo, hi in values]
        if any(hi <= 0 for _, hi in values):
            return False  # Some visit cannot realize the forced strict sign.
        columns.append(values)
    if not columns:
        return True

    # Eliminate each visit gain. An edge k -> i bounds s_i <= weight * s_k
    # for the positive magnitudes s_i of the nonzero baseline differences.
    k = len(columns)
    edges = []
    for j, left in enumerate(columns):
        for i, right in enumerate(columns):
            if i == j:
                continue
            cap = min((hi/lo for (lo, _), (_, hi) in zip(left, right) if lo > 0),
                      default=None)
            if cap is not None:
                edges.append((j, i, cap))
    s = [F(1)]*k
    for _ in range(k):
        candidate = s.copy()
        for j, i, limit in edges:
            candidate[i] = min(candidate[i], s[j]*limit)
        if candidate == s:
            break
        s = candidate
    else:
        return False  # An improving k-edge walk contains a cycle of product < 1.

    # Recheck a positive gain exists for each visit, including the baseline.
    # Absorb the baseline gain into all s_i and divide later gains by it.
    for row in zip(*columns):
        lower = max(lo/x for (lo, _), x in zip(row, s))
        upper = min(hi/x for (_, hi), x in zip(row, s))
        if not (upper > 0 and lower <= upper):
            raise ArithmeticError("Gain reconstruction failed.")
    return True


def _checks(local):
    from itertools import combinations
    from random import Random

    def require(ok):
        if not ok:
            raise AssertionError("Common baseline check failed")

    def pair_audit(visits, bound):
        for pair in combinations(visits, 2):
            rows = [local.HEADER]
            for j, visit in enumerate(pair):
                for i, (a, b) in enumerate(visit, 1):
                    rows.append(f"DEMO_CYCLE,L,{j},{i},{a},{b},yes")
            result = local.audit("\n".join(rows), bound, "10")
            require(result["fictional"])
            require(result["by_result"]["gain_only"]["comparisons"] == 1)

    # Both profiles pass every pairwise gain-only check.
    order = ((64, 81, 72), (72, 64, 81), (81, 72, 64))
    for multiple in (2, 16):
        visits = [[(x, multiple*x) for x in row] for row in order]
        pair_audit(visits, 0)
        for a, b in combinations(visits, 2):
            require(free_fit(a, [b], 10))
        require(free_fit(visits[0], visits[1:], 10) == (multiple == 2))
        if multiple == 16:
            require((150+17)*64 < (150-17)*81)
        else:
            high, low = F(1620, 11), F(1280, 9)
            lo, hi = F("3.787974"), F("3.787975")
            require(((high-lo)/(low+lo))**2 > low/high > ((high-hi)/(low+hi))**2)
            # Construct a fit at the rational upper endpoint without using
            # any finite-offset solver. B3 lies between two bounds.
            g1, g2 = (low+hi)/high, (high-hi)/low
            b3 = ((high-hi)/g1 + (low+hi)/g2)/2
            gain = (F(1), g1, g2)
            shifts = ((0, 0, 0), (0, -hi, hi), (hi, 0, -hi))
            for row, g, offsets in zip(visits, gain, shifts):
                for reported, b, u in zip(row, (low, high, b3), offsets):
                    for m, z in zip(reported, (g*b/2+u, g*b+u)):
                        require(z > 0 and 10*abs(z-m) <= z)
            for row in order:
                for x, x0 in zip(row, order[0]):
                    # Fitted A=x, B=x+72. Gain one and offset x-x0.
                    require(10*abs(2*x-(x+72)) <= x+72 and abs(x-x0) <= 17)
    require(not free_fit([(100, 102)], [[(100, 140)], [(140, 100)]], 10))
    require(free_fit([(9, 11)], [[(11, 9)], [(4, 4)]], 10))
    require(not free_fit([(9, 11)], [[(11, 9)], [(4, 4)]], F("9.999999")))
    require(free_fit([(5, 2)]*16, [[(7, 1)]*16]*2, 0))
    require(not free_fit([(5, 2), (5, 5)], [[(7, 1), (5, 6)]], 0))
    for base, later, pct in [([], [], 0), ([(2, 2)], [[]], 0),
                             ([(1, 1)]*17, [[(1, 1)]*17], 0),
                             ([(1, 0)], [[(2, 2)]], 0), ([(1, 1)], [[(1, 1)]], 51)]:
        try:
            free_fit(base, later, pct)
        except ValueError:
            continue
        raise AssertionError("Invalid input accepted")

    # Single follow-up must agree with the independently implemented two-date solver.
    rng = Random(219)
    for _ in range(300):
        pct = rng.choice((0, 1, 5, 10, 20, 50))
        rows = [tuple(F(rng.randint(1, 15)) for _ in range(4))
                for _ in range(rng.randint(1, 5))]
        base = [r[:2] for r in rows]
        later = [r[2:] for r in rows]
        require(free_fit(base, [later], pct) == (local.fit(rows, pct) is not None))


if __name__ == "__main__":
    from argparse import ArgumentParser
    from pathlib import Path
    import sys
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--local", type=Path, default=Path(__file__).resolve().parent)
    sys.path.insert(0, str(parser.parse_args().local.resolve()))
    import local
    _checks(local)
    print("PASS two three-visit cycles, signs, ties, validation, 300 two-visit checks")
