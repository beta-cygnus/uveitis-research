"""Offline regression and finite checks for the control-series calculations."""
from fractions import Fraction as F
from itertools import combinations, product
import math
import unittest

import limits as a


class Checks(unittest.TestCase):
    def test_positive_pairs(self):
        # Exact inequality check on all triples of small nonnegative endpoints.
        def moments(x):
            m = F(sum(x), len(x))
            v = sum((z-m)**2 for z in x)/len(x)
            s = F(math.isqrt(int(v*10**6)), 1000)
            return m, s if s*s == v else s+F(1,1000)

        table = {x: moments(x) for x in product(range(4),repeat=3)}
        for x,(m,s) in table.items():
            for y,(r,t) in table.items():
                for f in [1,F(4,5)]:
                    bound = a.positive(3,f*m-r,f*s+t)
                    self.assertLessEqual(bound,sum(f*u>v for u,v in zip(x,y)))
        self.assertEqual(a.positive(2,1,1),1)
        self.assertEqual(a.positive(2,0,0),0)

    def test_missing_overlap(self):
        for n in range(1,6):
            for k,l,lost in product(range(n+1),repeat=3):
                x = set(range(k))
                least = min(len((x-set(bad)) & set(y))
                            for y in combinations(range(n),l)
                            for bad in combinations(range(n),lost))
                self.assertEqual(a.lower_overlap(k,l,n,lost),least)

    def test_oct_integer(self):
        self.assertEqual(a.oct_counts(2),(9,11,{(12,11,3),(12,10,3),(12,10,4)}))

    def test_shared_axis(self):
        self.assertEqual(a.oct_counts(2,True)[2],{(12,10,3)})
        # Grade 0 at y=339 and 4 at y=105 (one pixel up) work for either SD.
        mean = F(37,12)
        ss = 2*4 + 7*9 + 3*16 - 12*mean**2
        y = 339 - F(234,4)*mean
        self.assertLessEqual(abs(y-158),2)
        for d in (11,12):
            self.assertLessEqual(abs(y-234/4*math.sqrt(ss/d)-120),2)
            self.assertTrue(a.common_axis(mean,ss/d,2))
        self.assertFalse(a.common_axis(F(1),F(1),2))
        self.assertGreater(len(a.oct_counts(3,True)[2]),1)

    def test_upper(self):
        for e in (1,2,3,5):
            _,m,_,s = a.read(a.ONL,e)
            for k in range(1,17):
                b = float(m) + float(s)*math.sqrt((16-k)/k)
                self.assertLessEqual(b,float(a.onl_upper(k,e)))
                self.assertLess(float(a.onl_upper(k,e))-b,.1)

    def test_main_scenarios(self):
        rows = list(a.rows())
        self.assertEqual(len(rows),12)
        keys = ('erg_units','B1','joint_sd','joint_mean','joint_lost2',
                'joint_unblocked_integer','joint_over20','joint_over20_integer','ONL_upper_um')
        self.assertEqual([tuple(r[k] for k in keys) for r in rows if r['px']==2],
                         [(16,9,4,2,2,1,0,1,'29.2'),(12,7,2,0,0,0,0,0,'33.1'),
                          (6,4,0,0,0,0,0,0,'')])
        for n in (6,12,16):
            for panel in a.ERG:
                v = [a.falling(panel,n,e) for e in range(6)]
                self.assertEqual(v,sorted(v,reverse=True))


if __name__ == "__main__":
    unittest.main()
