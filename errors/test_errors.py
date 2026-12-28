from itertools import combinations, product
from math import sqrt
from statistics import stdev
import unittest

import errors


class Check(unittest.TestCase):
    def test_matchings(self):
        layouts = list(errors.pairings(tuple(range(10))))
        self.assertEqual(len(layouts),945)
        self.assertEqual(len({frozenset(frozenset(p) for p in x) for x in layouts}),945)
        for pairs in layouts:
            self.assertEqual(sorted(i for p in pairs for i in p),list(range(10)))

    def test_sem_and_perturbation(self):
        # Independent direct formula and all corner perturbations of a five-vector.
        for y in ((20,25,12,4,32),(0,0,0,0,0),(1,1,1,2,2)):
            self.assertAlmostEqual(errors.sem(y),stdev(y)/sqrt(5))
            for step in product((-2,2),repeat=5):
                changed = tuple(a+b for a,b in zip(y,step))
                self.assertLessEqual(abs(errors.sem(y)-errors.sem(changed)),1+1e-12)

    def test_extrema(self):
        labels = set(range(5))
        choices = [[set(x) for x in combinations(labels,i)] for i in range(6)]
        for sizes in product(range(6),repeat=3):
            common = [len(a&b&c) for a,b,c in product(*(choices[i] for i in sizes))]
            self.assertEqual(errors.joint([(n,n) for n in sizes]),(min(common),max(common)))

    def test_anonymous_bar(self):
        # Week 10, DA b, second bar. For two bilateral negatives, pair within sign.
        # Minimum sum of squares pairs smallest with largest in each sign block.
        row = next(r for r in errors.read() if (r["wave"],r["bar"],r["week"])==("DA_b","B","10"))
        y = errors.get_y(row)
        self.assertEqual(sum(t>float(row["zero"]) for t in y),4)
        v = [(u+w)/2 for block in (y[:6],y[6:])
             for u,w in zip(block[:len(block)//2],reversed(block))]
        minimum = stdev(v)/sqrt(5)
        self.assertGreater(minimum,19)
        labels,bounds = errors.compute(row)
        self.assertAlmostEqual(minimum,float(labels["min_sem_at_max_both_px"]),4)
        self.assertEqual(bounds["wide"],(0,1))

    def test_archive(self):
        out = errors.tables()
        self.assertEqual(len(out["panels"]),18)
        for row in out["panels"]:
            self.assertLessEqual(float(row["dot_cap_resid_px"]),1.0)
            self.assertGreater(int(row["nominal1_fits"]),0)
        for row in out["persistence"]:
            self.assertEqual(row["nominal2"],row["wide"])


if __name__=="__main__":
    unittest.main()
