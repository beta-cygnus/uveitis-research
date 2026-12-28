"""Drop each matched step in both reports. Post hoc, same eleven pig right eyes."""
from fractions import Fraction as Q
from itertools import combinations
from observed import fit, profiles, PIG, PCTS

STEPS = (3, 4, 5, 6)


def check(ok, why):
    if not ok:
        raise ValueError(why)


def feasible(rows, pct, free_shift):
    """Intersect gain intervals directly, eliminating u by differencing if free."""
    lo, hi = Q(0), None
    for row in rows:
        a, b, c, d = [(v*100/(100+pct), v*100/(100-pct)) for v in row]
        if free_shift:
            pairs = [((b[0]-a[1], b[1]-a[0]), (d[0]-c[1], d[1]-c[0]))]
        else:
            pairs = [(a, c), (b, d)]
        for x, y in pairs:
            # g*X must touch Y, including when either interval crosses zero.
            for p, q in [(x[0], y[1]), (-x[1], -y[0])]:
                if p > 0:
                    hi = q/p if hi is None else min(hi, q/p)
                elif p < 0:
                    lo = max(lo, q/p)
                elif q < 0:
                    return False
    return hi is None or (hi > 0 and lo <= hi)


def main():
    eyes = {m: dict(zip(STEPS, v["printed"])) for m, v in profiles(PIG).items()}
    check(len(eyes) == 11, "eligibility changed")
    print("Step omitted | no shift / unrestricted shifts, out of 11 eyes")
    print("Percent        ", *PCTS)
    for omitted, expected in [
        (None, [(0, 0), (0, 5), (6, 10), (9, 10)]),
        (3,    [(0, 0), (2, 9), (8, 10), (9, 11)]),
        (4,    [(0, 0), (0, 6), (6, 10), (9, 10)]),
        (5,    [(0, 0), (0, 5), (6, 10), (9, 11)]),
        (6,    [(0, 0), (0, 6), (7, 10), (9, 10)]),
    ]:
        summary = []
        for pct in PCTS:
            plain, shifted = 0, 0
            for m, panel in eyes.items():
                rows = [v for i, v in panel.items() if i != omitted]
                f = fit(rows, pct)
                no_u = f is not None and f.minimum_uv == 0
                check(no_u == feasible(rows, pct, False), "zero-shift mismatch")
                check(bool(f) == feasible(rows, pct, True), "free-shift mismatch")
                plain += no_u
                shifted += bool(f)
                if m == "B435" and pct in (10, 20):
                    values = {3: Q(7511169, 2918320), 5: Q(26913087, 70480)}
                    target = values.get(omitted) if pct == 20 else None
                    check((f.minimum_uv if f else None) == target, "B435 threshold differs")
            summary.append((plain, shifted))
        check(summary == expected, "omission counts differ")
        print(f"{omitted or 'none'!s:<15}", *(f"{a}/{b}" for a, b in summary))

    for pct in (10, 20):
        conflicts = []
        for pair in combinations(STEPS, 2):
            rows = [eyes["B435"][i] for i in pair]
            result = fit(rows, pct)
            check(bool(result) == feasible(rows, pct, True), "two-step mismatch")
            if result is None:
                conflicts.append(pair)
        expected = [(3, 4), (3, 5), (4, 5)] if pct == 10 else [(3, 5)]
        check(conflicts == expected, "changed pair exclusions")
        print(f"B435 incompatible pairs at {pct}%:", conflicts)
    print("PASS 220 eye profiles and 12 two-step comparisons")


if __name__ == "__main__":
    main()
