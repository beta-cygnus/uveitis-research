"""Independent exact checks. Use the standard library with no data downloads."""
import argparse
from fractions import Fraction as F
from itertools import combinations
from math import comb, perm
from pathlib import Path
import sys
import unittest

import transfer as t

OUTSIDE = t.HERE.parent / "outside"


def factorial_moments(r, l, n, m, k):
    """Invert expectations of C(hits,j) on preassigned distinct slots."""
    moments = []
    for j in range(m + 1):
        num = sum(comb(k, a) * comb(m - k, j - a) * perm(r, a) * perm(l, j - a)
                  for a in range(j + 1))
        moments.append(F(num, perm(n, j)))
    return tuple(sum((-1) ** (j - h) * comb(j, h) * moments[j]
                     for j in range(h, m + 1)) for h in range(m + 1))


class TestExact(unittest.TestCase):
    def test_boundary(self):
        for q, expected in [(F(4, 5), "R"), (F(5, 4), "L"), (F(6, 5), "N"),
                            (F(4, 5) + F(1, 10**12), "N")]:
            self.assertEqual(t.classify(q, 20), expected)
        with self.assertRaises(ValueError):
            t.classify(0, 20)

    def test_all_designs(self):
        data = t.load(OUTSIDE)
        current = [x for x in data if x[0] in t.PANELS]
        for sample in [data, current] + [[x for x in current if x[0] == p] for p in t.PANELS]:
            n = len(sample)
            for index in (1, 2):
                for pct in (10, 20, 30):
                    # Independent threshold comparisons, using the reciprocal for left.
                    r = sum(100 * (1 - row[index]) >= pct for row in sample)
                    l = sum(100 * (1 - 1 / row[index]) >= pct for row in sample)
                    self.assertEqual(t.categories(sample, index, pct), (r, l, n - r - l))
                    for m in (4, 6, 8):
                        dist = t.exact(r, l, n - r - l, m)
                        for k, pmf in zip((m, m // 2, 0), dist[:3]):
                            self.assertEqual(pmf, factorial_moments(r, l, n, m, k))
                        both = F(comb(r, m // 2) * comb(l, m // 2), comb(n, m))
                        self.assertEqual(dist[3][3], both)

    def test_balanced_assignments(self):
        members = "RRRLLNNN"
        m = 6
        counts = [0] * (m + 1)
        for draw in combinations(range(len(members)), m):
            for slots in combinations(draw, m // 2):
                hits = sum(members[i] == ("R" if i in slots else "L") for i in draw)
                counts[hits] += 1
        self.assertEqual(t.exact(3, 2, 3, m)[1], tuple(F(c, sum(counts)) for c in counts))

    def test_joint_missing(self):
        fixture = [("Mdx", F(x, 4), F(y, 4)) for x, y in
                   [(3, 5), (4, 4), (5, 5), (5, 3), (4, 3), (3, 3), (3, 4), (3, 5), (4, 4)]]
        results = t.joint_omission(fixture, 3)
        for k in range(4):
            v = []
            for kept in combinations(fixture, len(fixture) - k):
                d = [t.rates(t.categories(kept, i, 20))[-1] for i in (1, 2)]
                v.append(d[1] - d[0])
            self.assertEqual(results[k], (min(v), max(v)))
        ranges = t.joint_omission(t.load(OUTSIDE))
        self.assertEqual(next(i for i, pair in enumerate(ranges) if pair[0] <= 0), 4)
        self.assertEqual([round(float(v), 6) for v in ranges[-1]], [-2.831705, 11.253105])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--outside", type=Path, default=OUTSIDE)
    args, rest = parser.parse_known_args()
    OUTSIDE = args.outside
    unittest.main(argv=[sys.argv[0], *rest])
