"""Independent arithmetic checks on aggregate totals only."""
import unittest
from fractions import Fraction as F

import overlap


class TestLimits(unittest.TestCase):
    def test_upper_by_convexity(self):
        # For fixed k positives and total s, put extra units into the fewest
        # possible categories up to the maximum 5. This maximizes sum of squares.
        for s in (16,17,18):
            required = 27*F(135,100)**2+F(s*s,28)
            for k in range(9,s+1):
                full,r = divmod(s-k,4)
                max_q = k+24*full+((r+1)**2-1)
                self.assertLess(max_q,required)

    def test_lower_by_convexity(self):
        # With an observed maximum of 5, spread the remaining units evenly
        # over at most three more positives to minimize sum of squares.
        for s in (16,17,18):
            allowed = 27*F(145,100)**2+F(s*s,28)
            a,r = divmod(s-5,3)
            min_q = 25+(3-r)*a*a+r*(a+1)**2
            self.assertGreater(min_q,allowed)

    def test_joint_compatibility(self):
        for support in [overlap.possible(overlap.SUBNORMAL),overlap.pooled()]:
            self.assertEqual({s for s,q,k in support},{16,17,18})
            self.assertEqual({k for s,q,k in support},{5,6,7,8})
        # Count the unknown and known-negative cells in a two-by-two table.
        for n in [28,27,26,25]:
            for k in (5,8):
                for d in (9,12):
                    feasible = [j for j in range(d+1) if j<=n-k and d-j<=28-n+k]
                    self.assertEqual(overlap.limits(n,k,k,d),(min(feasible),max(feasible)))

    def test_relaxations(self):
        result = {r["assumption"]:r for r in overlap.rows()}
        self.assertEqual(result["sample_sd"]["atrophy_zero_min"],1)
        self.assertEqual(result["sample_sd"]["fibrosis_zero_min"],4)
        self.assertEqual(result["missing_1"]["atrophy_zero_min"],0)
        self.assertEqual(result["ignore_sd"]["fibrosis_zero_min"],0)


if __name__=="__main__":
    unittest.main()
