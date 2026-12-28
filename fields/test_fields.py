"""No source images or nonstandard libraries are required."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
import subprocess
import sys
import unittest

from fields import (CUTS, SCAR, bounds, common, counts, critical, crossing,
                    fields, masking, overlap, ratios)


class TestFields(unittest.TestCase):
    def test_mask_placements_and_inverse(self):
        # Explicitly mask every subset of each size in a tiny fixed domain.
        for n in range(1,9):
            for s in range(n+1):
                for k in range(n):
                    readings = [s-sum(i<s for i in cells)
                                for cells in combinations(range(n), k)]
                    r = ratios(F(s,n), F(k,n))
                    self.assertEqual(r["away"][1:], (F(max(readings),n), F(max(readings),n-k)))
                    self.assertEqual(r["targeted"][1:], (F(min(readings),n), F(min(readings),n-k)))
                    self.assertEqual(r["proportional"][2], F(s,n))
                    for seen in set(readings):
                        possible = [F(seen+sum(bits),n) for bits in
                                    product((0,1),repeat=k)]
                        self.assertEqual(bounds(seen,k,n), (min(possible),max(possible)))
                        self.assertLessEqual(min(possible),F(s,n))
                        self.assertGreaterEqual(max(possible),F(s,n))

    def test_inversion(self):
        a, b = counts("23,5,100"), counts("28,0,100")
        self.assertEqual(common(a,b), (F(28,100),F(28,100)))
        self.assertIsNone(common(a,counts("29,0,100")))
        self.assertEqual(bounds(0,100,100), (0,1))
        for triple in [(1,1,1), (1,0,0), (-1,5,10), (0,11,10)]:
            with self.assertRaises(ValueError):
                bounds(*triple)
        with self.assertRaises(ValueError):
            ratios(F(1,2),1)

    def test_strict_boundaries(self):
        for t in [F(x,100) for x in CUTS]:
            for p in [F(x,100) for x in SCAR]:
                limits = critical(p,t)
                for i,(name,pos) in enumerate([("targeted",1),("proportional",1),
                                                ("targeted",2),("away",2)]):
                    hs = [F(x,100) for x in range(100)]
                    if limits[i] is not None:
                        h = limits[i]
                        self.assertEqual(ratios(p,h)[name][pos], t)
                        hs += [h, (1+h)/2]
                    for h in hs:
                        q = ratios(p,h)[name][pos]
                        strict = min(q,p)<t<max(q,p)
                        self.assertEqual(strict, limits[i] is not None and h>limits[i])
                self.assertEqual(crossing(t,p,t),"boundary")
                self.assertEqual(crossing(p,t,t),"boundary")

    def test_field_construction(self):
        for i in range(11):
            scar, fs = fields(i)
            self.assertEqual(scar,set(range(24)))
            self.assertEqual([len(f) for f in fs], [22]*5)
            weight = Counter(x for f in fs for x in f)
            self.assertEqual(set(weight),set(range(100)))
            self.assertEqual(Counter(weight.values()), {1:90,2:10})
            self.assertEqual(sum(weight[x] for x in scar),24+i)
        rows = list(overlap())
        self.assertEqual(rows[4][-1],"below")
        self.assertEqual(rows[5][-1],"above")

    def test_examples(self):
        m = {(r[0],r[1],r[2]):r[3:] for r in list(masking())[1:]}
        self.assertEqual(len(m),210)
        self.assertEqual(m[28,5,"targeted"][:5], ["5","23","24.210526","rise","rise"])
        self.assertEqual(m[28,5,"proportional"][:5], ["1.4","26.6","28","same_side","same_side"])
        self.assertEqual(m[24,5,"away"][:5], ["0","24","25.263158","same_side","fall"])

    def test_command(self):
        cmd = [sys.executable,"-B",str(Path(__file__).with_name("fields.py"))]
        self.assertIn(b"PASS", subprocess.check_output(cmd))
        p = subprocess.check_output(cmd+["--compare","23,5,100","28,0,100"])
        self.assertIn(b"[28%, 28%]",p)
        for token in ("3,1,1","3,-1,10","0,0,0","31.0,0,40","2,0,1000000000000"):
            bad = subprocess.run(cmd+["--compare",token,"28,0,100"],capture_output=True)
            self.assertEqual(bad.returncode,2)
            self.assertFalse(bad.stdout)


if __name__=="__main__":
    unittest.main()
