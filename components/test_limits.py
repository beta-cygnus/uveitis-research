"""Check attainable pairs, not just independent extrema."""
import csv
import unittest
from itertools import pairwise, product
from input import HERE, Visit, load
from limits import STEP, SPECS, SCORES, pairs, solve, extrema
from independent.graph import HEADER, results


class Bounds(unittest.TestCase):
    def test_native_replay(self):
        with (HERE / "bounds.csv").open(encoding="utf8", newline="") as f:
            local = [tuple(r[x] for x in HEADER) for r in csv.DictReader(f)]
        external = [tuple(map(str, r)) for r in results(HERE / "projection.csv")]
        self.assertEqual(len(local), 24)
        self.assertEqual(local, external)

    def test_short_joint_support(self):
        # Independent exhaustive tree on two mice, including shared middle visits.
        a = [Visit("a", 1, 0, 0, 2, 1, 0), Visit("a", 2, 1, 1, 1, 1, 0),
             Visit("a", 3, 0, 0, 3, 0, 0)]
        b = [Visit("b", 1, 0, 0, 1, 1, 0), Visit("b", 2, 0, 0, 6, 0, 0)]
        for cap, k in SPECS:
            for key in SCORES:
                for how in ("declining", "all"):
                    target = 3 if cap == 3 else 0
                    possible = set()
                    for seq in product(*(pairs(v, key, cap) for v in a+b)):
                        if cap == 3 and sum(j[i] == 3 for j in (seq[2], seq[4])
                                            for i in (1, 3)) != target:
                            continue
                        d = q = 0
                        for t in (seq[:3], seq[3:]):
                            for u, v in pairwise(t):
                                if how == "declining" and u[0]+u[2]-v[0]-v[2] < k:
                                    continue
                                for offset in (0, 2):
                                    if u[offset]-v[offset] >= k:
                                        d += 1
                                        q += int(v[offset+1]-u[offset+1] >= k)
                        possible.add((d, q))
                    received = solve([a, b], key, how, cap, k, target)[0]
                    self.assertSetEqual({divmod(x, STEP) for x in received}, possible)

    def test_infeasible_and_zero(self):
        self.assertEqual(extrema([0]), dict(joint_min=0, joint_max=0))
        with self.assertRaises(ValueError):
            solve(load(), "total", "all", 3, 1, target=5)

    def test_projection_against_explicit_components(self):
        for triple in ((0, 0, 0), (1, 2, 5), (8, 7, 2), (8, 8, 8)):
            for s, v, r in ((4, 1, 5), (3, 3, 6), (6, 4, 8)):
                j = Visit("a", 1, sum(triple), sum(min(x, 4) for x in triple), s, v, r)
                def split(y, c=4):
                    return [(x, y-x) for x in range(c+1) if 0 <= y-x <= c]
                expected = {k: set() for k in SCORES}
                for A, B, C, S, V, R in product(*(split(x) for x in triple),
                                                split(s, 3), split(v), split(r)):
                    for key, xs in zip(SCORES, ((A,B,C,S,V,R), (A,B,C,V,R), (A,B,C,V), (V,))):
                        expected[key].add((sum(t[0] for t in xs), S[0],
                                           sum(t[1] for t in xs), S[1]))
                for key in SCORES:
                    self.assertEqual(expected[key], set(pairs(j, key, 3)))


if __name__ == "__main__":
    unittest.main()
