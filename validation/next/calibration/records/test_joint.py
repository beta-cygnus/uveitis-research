"""Exact compatibility tests, including cases where every pair can pass."""
from fractions import Fraction as Q
from itertools import permutations
from pathlib import Path
from random import Random
from unittest.mock import patch
import json
import unittest

import joint
import local
import observed

HERE = Path(__file__).resolve().parent


def fixture(name):
    return (HERE / name).read_text(encoding="ascii")


def cycle(a, b, c, scale):
    return [[(v, scale*v) for v in row] for row in ((a, b, c), (c, a, b), (b, c, a))]


class Joint(unittest.TestCase):
    def test_reversal_and_exact_boundary(self):
        first, second, third = [[(x, y), (2*x, 2*y)] for x, y in
                                ((100, 102), (100, 140), (140, 100))]
        data = fixture("fictional_joint.csv")
        self.assertEqual(local.audit(data, 20, 10)["by_result"]["gain_only"]["comparisons"], 2)
        r = joint.audit(data, 20, 10)
        self.assertTrue(r["fictional"])
        self.assertNotIn("DEMO_", json.dumps(r))
        self.assertEqual(r["by_result"]["separate_only"]["eyes"], 1)
        # The two later (B-A) signs cannot agree until error = 1/6.
        self.assertFalse(joint.feasible(first, [second, third], 20, Q(50, 3)-Q(1, 10**8)))
        self.assertTrue(joint.feasible(first, [second, third], 0, Q(50, 3)))
        for pct, n in [("16.666666", 0), ("16.666667", 1)]:
            self.assertEqual(joint.audit(data, 20, pct)["by_result"]["joint_fit"]["eyes"], n)

    def test_all_orderings(self):
        r = joint.audit(fixture("fictional_cycle.csv"), 10, 10)
        self.assertEqual(r["by_result"]["separate_only"]["eyes"], 1)
        for base, first, second in permutations(cycle(4, 9, 6, 2)):
            self.assertTrue(joint.feasible(base, [first], 10, 10))
            self.assertFalse(joint.feasible(base, [first, second], 10, 10))
            self.assertFalse(joint.feasible(base, [first, second], 999999, 10))

    def test_bounded_cycle(self):
        base, *later = cycle(64, 81, 72, 2)
        self.assertTrue(all(joint.feasible(base, [v], 0, 10) for v in later))
        self.assertFalse(joint.feasible(base, later, Q(250, 99), 10))
        self.assertFalse(joint.feasible(base, later, Q("3.787974"), 10))
        self.assertTrue(joint.feasible(base, later, Q("3.787975"), 10))
        self.assertTrue(joint.feasible(base, later, 17, 10))

    def test_exact_baseline_and_offset_edge(self):
        base = [(10, 20), (30, 20)]
        later = [[(25, 45), (55, 35)], [(6, 11), (14, 9)], [(10, 20), (30, 20)]]
        self.assertTrue(joint.feasible(base, later, 5, 0))
        self.assertFalse(joint.feasible(base, later, Q(4999999, 1000000), 0))
        self.assertTrue(joint.feasible(base, later, 5, 10))
        self.assertFalse(joint.feasible([(3, 3)], [[(1, 2)]], 100, 0))

    def test_constructed_perturbations(self):
        rng = Random(8149)
        for visits in (1, 2, 3):
            for n in (1, 3, 16):
                base = [(rng.randint(20, 60), rng.randint(35, 75)) for _ in range(n)]
                data = [base]
                for j in range(visits):
                    g = Q(j+1, 2)
                    data.append([(g*a+s, g*b+s) for (a, b), s in
                                 zip(base, (rng.randint(-5, 5) for _ in base))])
                def read(x):
                    return x*Q(rng.choice([9, 10, 11]), 10)
                first, *later = [[(read(a), read(b)) for a, b in v] for v in data]
                self.assertTrue(joint.feasible(first, later, 5, 10))

    def test_single_visit_controls(self):
        # Only arithmetic comparisons with published values, no quality judgement.
        count = 0
        for entries in observed.profiles(observed.PIG).values():
            rows = entries["printed"]
            first, last = [r[:2] for r in rows], [r[2:] for r in rows]
            for pct in (0, 5, 10, 20, 30):
                result = observed.fit(rows, pct)
                for U in (0, 20, 200):
                    self.assertEqual(joint.feasible(first, [last], U, pct),
                                     result is not None and result.minimum_uv <= U)
                    count += 1
        self.assertEqual(count, 165)

    def test_stop_conditions(self):
        text = fixture("fictional_joint.csv")
        for invalid in (text.replace("yes", "no", 1), text + text.splitlines()[-1],
                        text.replace(",1,1,", ",3,1,", 1)):
            with self.assertRaises(ValueError):
                joint.audit(invalid, 20, 10)
        many = local.HEADER + "\n" + "\n".join(f"A,L,{v},1,10,20,yes" for v in range(5))
        with self.assertRaises(ValueError):
            joint.audit(many, 20, 10)
        with patch.object(joint, "MAX_PIVOTS", 0), self.assertRaises(RuntimeError):
            joint.audit(text, 20, 10)
        # A zero inverse gain must never validate as a witness.
        with self.assertRaises(RuntimeError):
            joint.reconstruct([[(1, 2, 3, 4)]]*2, 10, [Q(0)])


if __name__ == "__main__":
    unittest.main()
