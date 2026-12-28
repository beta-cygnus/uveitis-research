"""Verify anonymous-overlap witnesses without the search objective."""
from collections import Counter
from math import sqrt
from statistics import mean, stdev
import unittest
import replay as qa


class ReadoutTests(unittest.TestCase):
    def test_coverage(self):
        partitions = set()
        for pairing in qa.PAIRS:
            self.assertEqual(sorted(i for p in pairing for i in p), list(range(10)))
            partitions.add(tuple(sorted(tuple(sorted(p)) for p in pairing)))
        self.assertEqual(len(partitions), 9*7*5*3)

    def test_saved(self):
        for spec, rows in zip((qa.CHECK,qa.WITNESS),qa.calculate()):
            self.assertEqual(qa.read(spec), [list(map(str,row)) for row in rows])
        self.assertEqual([int(r[1]) for r in qa.read(qa.CHECK)], [9,9,9,10,8,9])

    def test_explicit_witnesses(self):
        y = {(b,int(i)): int(h) for b,i,_,h,_,_ in qa.read(qa.DOTS)}
        bars = {b:(float(h),float(l)) for b,_,_,h,l,_ in qa.read(qa.SCALE)}
        patterns = Counter()
        two_only = set()
        for b, extra, pairs, mid, sem, err in qa.read(qa.WITNESS):
            members = [tuple(map(int,p.split("+"))) for p in pairs.split()]
            repeats = [] if extra=="-" else list(map(int,extra.split()))
            desired = [i for name,i in y if name==b] + repeats
            self.assertEqual(sorted(desired), sorted(i for p in members for i in p))
            self.assertEqual(len(members),5)
            mouse = [(y[b,i]+y[b,j])/2 for i,j in members]
            mu, e = mean(mouse), stdev(mouse)/sqrt(5)
            u,l = bars[b]
            diff = max(abs(u-(mu-e)),abs(l-(mu+e)))
            for calc, stored in zip((mu,e,diff), (mid,sem,err)):
                self.assertAlmostEqual(calc,float(stored),delta=0.000051)
            self.assertLessEqual(diff,1.0)
            patterns[b] += 1
            if max(Counter(desired).values())<=2 and diff<=0.55:
                two_only.add(b)
        self.assertEqual(two_only,set(qa.PANELS))
        self.assertEqual([patterns[b] for b in qa.PANELS],[2,1,2,1,6,4])


if __name__=="__main__":
    unittest.main()
