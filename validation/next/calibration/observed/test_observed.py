"""Independent gain cuts, error-envelope breakpoints and explicit witnesses."""
from argparse import ArgumentParser
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import unittest

from observed import fit, PIG, profiles, PCTS

PIG_ROOT = PIG


def limits(row, pct):
    # Measurement m in [(1-e) z, (1+e) z] bounds fitted z.
    return [(F(m)*100/(100+pct), F(m)*100/(100-pct)) for m in row]


def search(steps, pct):
    """Independent exact enumeration, no grid or optimizer."""
    cuts = {F(1)}
    differences = []
    lines = {(F(0), F(0))}
    for row in steps:
        a, b, c, d = limits(row, pct)
        before = b[0]-a[1], b[1]-a[0]
        after = d[0]-c[1], d[1]-c[0]
        differences.append((before, after))
        cuts.update(y/x for x in before for y in after if x and y/x > 0)
        for x, y in ((a, c), (b, d)):
            lines.update({(-x[1], y[0]), (x[0], -y[1])})

    def feasible(g):
        return all(g*x[0] <= y[1] and y[0] <= g*x[1] for x, y in differences)

    # A boundary of the gain interval must be a ratio of difference endpoints.
    tiny, huge = min(cuts)/2, max(cuts)*2
    candidates = {g for g in cuts if feasible(g)}
    if not candidates:
        return None
    lo = F(0) if feasible(tiny) else min(candidates)
    hi = None if feasible(huge) else max(candidates)

    # The continuous convex envelope is linear between successive crossings.
    for (s, a), (t, b) in combinations(lines, 2):
        if s != t:
            g = (a-b)/(t-s)
            if g > 0 and feasible(g):
                candidates.add(g)
    values = {g: max(s*g+c for s, c in lines) for g in candidates}
    m = min(values.values())
    gains = [g for g, loss in values.items() if loss == m]
    return lo, hi, m, min(gains), max(gains)


class Comparison(unittest.TestCase):
    def check_fit(self, steps, pct):
        solution = fit(steps, pct)
        self.assertEqual(solution, search(steps, pct))
        if solution is None:
            return
        _, _, m, left, right = solution
        for g in {left, (left+right)/2, right}:
            self.assertGreater(g, 0)
            used = []
            for row in steps:
                a, b, c, d = limits(row, pct)
                u = max(-m, c[0]-g*a[1], d[0]-g*b[1])
                self.assertLessEqual(u, m)
                used.append(abs(u))
                for j, (x, y) in enumerate(((a, c), (b, d))):
                    old = max(x[0], (y[0]-u)/g)
                    new = g*old+u
                    for z, reported in [(old, row[j]), (new, row[j+2])]:
                        self.assertGreater(z, 0)
                        self.assertLessEqual(100*abs(z-F(reported)), pct*z)
            self.assertEqual(max(used), m)

    def test_exact_examples(self):
        self.assertEqual(fit([(10, 20, 13, 23), (10, 30, 8, 28)], 0), (1, 1, 3, 1, 1))
        self.assertEqual(fit([(20, 10, 35, 15)], 0), (2, 2, 5, 2, 2))
        self.assertEqual(fit([(10, 10, 8, 8), (10, 10, 12, 12)], 0), (0, None, 2, 1, 1))
        self.assertEqual(fit([(9, 9, 11, 11), (11, 11, 9, 9)], 10), (0, None, 0, 1, 1))
        for bad in [[(5, 5, 5, 6)], [(5, 6, 5, 5)], [(5, 6, 6, 5)],
                    [(5, 6, 5, 6), (5, 6, 5, 7)]]:
            self.assertIsNone(fit(bad, 0))
            self.check_fit(bad, 0)

    def test_invalid(self):
        for steps, pct in [([], 0), ([(1, 0, 4, 5)], 20), ([(1, 2, 4, 5)], 100),
                           ([(1, 2, 4, 5)], -1), ([(1, 2, 3)], 5)]:
            with self.assertRaises(ValueError):
                fit(steps, pct)

    def test_all_observed(self):
        cases = 0
        for animal, profiles_by_kind in profiles(PIG_ROOT).items():
            for kind, steps in profiles_by_kind.items():
                for pct in PCTS if kind == "printed" else (10,):
                    with self.subTest(animal=animal, kind=kind, pct=pct):
                        self.check_fit(steps, pct)
                        for step in steps:
                            self.check_fit([step], pct)
                        cases += 1
        self.assertEqual(cases, 77)


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--pig", type=Path, default=PIG)
    PIG_ROOT = parser.parse_args().pig
    unittest.main(argv=[__file__])
