"""Synthetic coupled-profile checks. No third-party dependencies."""
import argparse
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
profiles = HERE.parent
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profiles", type=Path, default=profiles)
    args, rest = parser.parse_known_args()
    profiles = args.profiles
    sys.argv[1:] = rest
sys.path[:0] = [str(HERE), str(profiles)]
from pair import analyze
import profile_bounds as pb


def example(e, lo="0.5", hi=2):
    return analyze((1, 3), (2, 4), (1, 2), (2, 4), (3, 6), lo, hi, e)


class JointTests(unittest.TestCase):
    def test_intersect_before_projecting(self):
        for y in ((1, 2), (3, 6)):
            self.assertEqual(pb.minimum((1, 3), (2, 4), y, "0.5", 2), 0)
        for e in (0, "0.1"):
            r = example(e)
            self.assertTrue(all(c.a and c.b for c in r.cells))
            self.assertTrue(r.separate)
            self.assertFalse(r.common)
            self.assertFalse(r.unit)
            self.assertEqual(r.gains, [])
            self.assertEqual(r.status, "no_shared_g")

    def test_bands_and_unity_threshold(self):
        r = example("0.11")
        self.assertEqual(r.status, "free_only")
        self.assertEqual(r.gains, [(F(89,148), F(111,178)), (F(89,74), F(111,89))])
        self.assertFalse(example("0.199999").unit)
        r = example("0.20")
        self.assertEqual(r.status, "unit")
        self.assertEqual(r.gains, [(F(1,2), F(3,4)), (F(1), F(3,2))])

    def test_disjoint_shifted_inputs(self):
        self.assertEqual(example(0, "1/3", 3).gains, [])
        self.assertEqual(example(0, "0.3", 3).gains, [(F(3), None)])
        self.assertEqual(example(0, "1/3", 4).gains, [(F(0), F(1,4))])
        self.assertEqual(example(0, "0.3", 4).gains,
                         [(F(0), F(1,4)), (F(3), None)])

    def test_true_ties_and_closed_range(self):
        r = example(0)
        self.assertEqual([(c.left,c.right,c.include_left,c.include_right) for c in r.cells],
                         [(F(1,2),1,True,False),(1,1,True,True),(1,2,False,True)])
        self.assertEqual(r.cells[1].a, (F(1,2), F(1,2)))
        for q in ("1/3", "0.8", 1, 3, 4):
            c, = example(0, q, q).cells
            self.assertTrue(c.include_left and c.include_right)
            self.assertEqual(c.example_q, F(q))

    def test_different_failures(self):
        a = (1,2,10)
        b = (1,2,2)
        s = (1,3,9)
        r = analyze(s, a, b, b, a, "0.5", 2, 0)
        self.assertEqual(r.status, "no_shared_q")
        self.assertFalse(r.separate)
        r = analyze(s, a, b, b, a, "0.5", 1, 0)
        self.assertEqual((r.status, r.single), ("single", (False, True)))
        r = analyze(s, (3,1,1), b, b, a, "0.5", 1, 0)
        self.assertEqual((r.status, r.order, r.single),
                         ("order", (True, False), (False, True)))

    def test_recover_nonidentical_curves(self):
        s = (1, 2, 4)
        q = F(3,2)
        for g in (1, F(5,2)):
            waves = []
            for curve in (lambda t: t+1, lambda t: t/(1+t)):
                waves.extend(([curve(F(t)) for t in s], [g*curve(q*t) for t in s]))
            r = analyze(s, *waves, 1, 2, 0)
            self.assertTrue(any(lo <= g and (hi is None or g <= hi) for lo,hi in r.gains))
            self.assertEqual(r.status, "unit" if g == 1 else "free_only")
            for c in r.cells:
                if c.common:
                    gain = c.common[0] or c.common[1] or 1
                    for x,y in (waves[:2], waves[2:]):
                        self.assertTrue(pb.witness(s, x, y, c.example_q, gain, 0))

    def test_bad_input(self):
        for i, bad in enumerate(((1,1), (2,0), (1,), (1,"NaN"), None, 0, "1/4", 1)):
            args = [(1,3), (2,4), (1,2), (2,4), (3,6), "0.5", 2, 0]
            args[i] = bad
            with self.assertRaises(ValueError):
                analyze(*args)


if __name__ == "__main__":
    unittest.main()
