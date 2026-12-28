"""Small exhaustive checks and synthetic reader examples. No study rows or external data."""
import itertools
import unittest
from fractions import Fraction as F

import readers
import quality


class Checks(unittest.TestCase):
    def test_limits(self):
        # Enumerate all 3x3 tables of four items directly, independent of flow argument.
        n=4
        seen={}
        for items in itertools.combinations_with_replacement(range(9),n):
            rows=tuple(sum(k//3==i for k in items) for i in range(3))
            cols=tuple(sum(k%3==i for k in items) for i in range(3))
            m=sum(k//3!=k%3 for k in items)
            seen.setdefault((rows,cols,m),set()).add(items.count(0))
        margins={key[0] for key in seen}
        for r,c,m in itertools.product(margins,margins,range(n+1)):
            z=readers.feasible_hidden(r,c,m)
            self.assertEqual(set(range(z[0],z[1]+1)) if z else set(),seen.get((r,c,m),set()))

    def test_reconstructions(self):
        method,k,a,b=next(readers.inputs())
        self.assertEqual(method,'CFP')
        self.assertEqual(readers.counts(a,318),None)
        [(n,r,c)]=list(readers.margin_pairs(a,b))
        self.assertEqual((n,r,c),(337,(113,96,2,88,38),(120,97,2,86,32)))
        self.assertEqual(list(readers.candidates(r,c,k)),[(38,(98,113)),(39,(97,113)),(40,(97,113))])
        limits=readers.relaxed(a,b,k)
        self.assertLessEqual(limits['one_reader_only'][0],F(7,n))
        self.assertGreaterEqual(limits['one_reader_only'][1],F(39,n))
        self.assertEqual(readers.amd_tables(),[(7,0,2,129),(7,1,1,129),(7,2,0,129)])

    def test_same_reader_requirement(self):
        # Three total quality passes, three separate issues, no shared named issue.
        clean=(1,1,1,1,1)
        x=(clean,(1,0,1,1,1),(1,1,1,0,1),(0,1,1,1,1))
        duo,allthree=quality.linked([x])
        self.assertEqual([duo['any'],allthree['any'],allthree['any_expert_also']],[1,1,0])
        self.assertEqual([duo['contrast'],duo['field'],duo['artifacts']],[0,0,0])
        self.assertEqual(quality.voted(x[1:]),clean)
        # One reader failing both overall quality and contrast cannot be counted twice.
        y=(clean,clean,(1,0,1,1,1),(1,0,1,1,0))
        self.assertEqual(quality.voted(y[1:]),(1,0,1,1,1))
        self.assertEqual(quality.linked([y])[0]['contrast'],0)

    def test_aggregates(self):
        z=quality.stored()
        self.assertEqual(z['quality.csv'][0]['contrast_fail'],10)
        self.assertEqual(z['joint.csv'][1]['contrast'],8)
        quality.check(z)
        z['joint.csv'][1]['overall_good']-=1
        with self.assertRaises(ValueError):
            quality.check(z)


if __name__=='__main__':
    unittest.main()
