"""Offline regressions using invented records. No source-data or quality claims."""
from argparse import ArgumentParser
from fractions import Fraction as F
from pathlib import Path
import sys


def require(ok):
    if not ok:
        raise ValueError("Guardrail check failed")


def run(local):
    def file(visits):
        rows = [local.HEADER]
        for visit, steps in enumerate(visits):
            for step, (a, b) in enumerate(steps, 1):
                rows.append(f"DEMO_CASE,L,{visit},{step},{a},{b},yes")
        return "\n".join(rows) + "\n"

    def expect(data, e, label, n=1):
        report = local.audit(data, 0, e)
        require(report["fictional"] and report["total"]["comparisons"] == n)
        require(report["by_result"][label]["comparisons"] == n)

    def rejected(data):
        try:
            local.audit(data, 0, 0)
        except ValueError:
            return
        raise ValueError("Invalid fixture accepted")

    visits = [(100, 102), (100, 140), (140, 100)]
    linked = file([[(a, b), (2*a, 2*b)] for a, b in visits])
    expect(linked, "10", "gain_only", 2)
    # Gain-only equivalence at one step requires overlapping B/A intervals.
    # Doubling every value at the next step preserves the same gain.
    ratios = [(F(9*b, 11*a), F(11*b, 9*a)) for a, b in visits]
    require(all(max(lo, ratios[0][0]) <= min(hi, ratios[0][1])
                for lo, hi in ratios[1:]))
    require(ratios[1][0] > 1 > ratios[2][1])

    base = [(1, 2), (2, 4)]
    later = [("1.33", "2.67"), ("2.67", "5.33")]
    rounded = file([base, later])
    expect(rounded, 0, "incompatible")
    expect(rounded, "0.25", "gain_only")
    for past, recorded in zip(base, later):
        for x, y in zip(past, recorded):
            actual = F(4*x, 3)
            require(abs(F(y)-actual) < F(1, 200))
            require(abs(F(y)-actual) <= actual/400)

    original = file([base, base])
    expect(original, 0, "gain_only")
    expect(file([base, base[::-1]]), 0, "incompatible")
    rejected(file([base, base[:1]]))
    rejected(original.replace(",yes", ",unknown", 1))
    rejected(original.replace(",yes", ",no", 1))
    expect(file([base[:1], base[:1]]), 0, "gain_only")


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--local", type=Path, default=Path(__file__).resolve().parent)
    sys.path.insert(0, str(cli.parse_args().local.resolve()))
    import local
    run(local)
    print("PASS fictional baseline, rounding, step labels, completeness and acceptance")
