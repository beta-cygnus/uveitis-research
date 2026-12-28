"""Offline checks. Run with python -B test_compare.py beside compare.py."""
import unittest
from fractions import Fraction
from itertools import product

import compare as c


def enumerate_tiny(seq, restricted):
    """List complete trajectories, counting sides directly without packed bins."""
    all_states = []
    for v,s in seq:
        all_states.append([(a,b,p,q) for a,b in product(range(5), repeat=2)
                           for p,q in product(range(4), repeat=2) if a+b==v and p+q==s])
    # Each mouse must attain its minimum terminal number of S=3 scores.
    last = min(x[2:].count(3) for x in all_states[-1])
    out = [set() for _ in seq]
    for history in product(*all_states):
        if history[-1][2:].count(3) != last:
            continue
        changes = []
        for before,after in zip(history,history[1:]):
            diff = [y-x for x,y in zip(before,after)]
            if restricted and any(min(pair)<0<max(pair) for pair in (diff[:2], diff[2:])):
                break
            down = {i for i in (0,1) if diff[i]<0}
            up = {i for i in (0,1) if diff[i+2]>0}
            one = len(down)==len(up)==1
            changes.append((len(down),len(up),len(down & up),int(one and down==up),int(one and down!=up)))
        else:
            out[0].add(tuple(map(sum,zip(*changes))))
            for t,row in enumerate(changes,1):
                out[t].add(row)
    return out


class Comparisons(unittest.TestCase):
    def test_complete_tiny_histories(self):
        for seq,rule in product((((3,1),(1,3),(3,1)), ((7,4),(5,5),(4,3)),
                                 ((4,1),(2,1),(2,2),(3,3))), (True,False)):
            for t,bins in enumerate(enumerate_tiny(seq,rule)):
                with self.subTest(history=seq,restricted=rule,t=t):
                    triples = {c.decode(k) for k in c.feasible(seq,rule,t,False)}
                    pairs = {divmod(k,c.BASE) for k in c.feasible(seq,rule,t,True)}
                    self.assertEqual(triples,{z[:3] for z in bins})
                    self.assertEqual(pairs,{z[3:] for z in bins})

    def test_middle_visit_cannot_be_resplit(self):
        seq = ((3,1),(1,3),(3,1))
        a,b,together = (c.feasible(seq,False,t,False) for t in (1,2,0))
        impossible = c.encode(3,3,3)
        self.assertIn(impossible,{x+y for x,y in product(a,b)})
        self.assertNotIn(impossible,together)

    def test_offsets_in_either_component(self):
        initial = (1,2,2,1)
        for final in ((2,1,2,1),(1,2,1,2),(3,1,2,2),(2,1,1,2)):
            self.assertIsNone(c.increments(initial,final,True))
            self.assertIsNotNone(c.increments(initial,final,False))
        self.assertEqual(c.increments(initial,initial,True),(0,0,0,0,0))
        self.assertEqual(c.increments(initial,(0,2,3,1),True),(1,1,1,1,0))
        self.assertEqual(c.increments(initial,(0,2,2,2),True),(1,1,0,0,1))

    def test_packed_sums(self):
        options = ((22,22,22),(22,0,0),(0,22,0))
        packed = c.combine([[c.encode(*x) for x in options]]*6)
        self.assertEqual({c.decode(k) for k in c.active(packed)},
                         {tuple(map(sum,zip(*p))) for p in product(options,repeat=6)})

    def test_sign_and_empty_groups(self):
        self.assertIsNone(c.difference(12,0,2,0))
        self.assertIsNone(c.difference(12,12,2,2))
        self.assertEqual(c.difference(12,4,3,1),0)
        self.assertEqual(c.difference(12,4,4,1),Fraction(-1,8))
        self.assertEqual(c.difference(12,4,4,3),Fraction(5,8))

    def test_empty_window(self):
        for rule in (True,False):
            x = c.report(4,rule,1)
            self.assertEqual((x['tables'],x['empty_group_tables'],x['exact_zero']),(1,1,0))
            for edge,field in product(('min','max'),('difference','D','R','A')):
                self.assertEqual(x[edge+'_'+field],'')

    def window(self,t,rule,expected,matched):
        row = c.report(4,rule,t)
        self.assertEqual(row['n'],12 if t else 132)
        self.assertEqual((row['empty_group_tables'],row['exact_zero']),(0,1))
        keys = 'tables D_min D_max R_min R_max A_min A_max min_difference max_difference'
        self.assertEqual(tuple(row[k] for k in keys.split()),expected)
        for edge in ('min_','max_'):
            d,r,a = (int(row[edge+k]) for k in 'DRA')
            self.assertEqual(Fraction(a,d)-Fraction(r-a,row['n']-d),Fraction(row[edge+'difference']))
        keys = 'informative_min informative_max possible_splits always_informative possibly_informative'
        self.assertEqual(tuple(row[k] for k in keys.split()),matched)
        self.assertEqual((row['every_split'],row['maximum_one_direction']),(1,matched[1]))

    def test_nominated_week_7_to_8(self):
        self.window(7,True,(2,4,4,3,4,1,1,'-1/8','0'),(0,0,1,'',''))
        self.window(7,False,(74,4,7,3,7,1,6,'-6/7','6/7'),(0,5,21,'','M1|M2|M3|M5|M6'))

    def test_nominated_week_11_to_12(self):
        self.window(11,True,(8,3,5,3,3,0,2,'-3/8','5/9'),(1,2,5,'M1','M1|M3'))
        self.window(11,False,(77,3,8,3,5,0,5,'-1','5/6'),(1,5,20,'M1','M1|M2|M3|M5|M6'))

    def test_nominated_pooled(self):
        all_mice = 'M1|M2|M3|M4|M5|M6'
        self.window(0,True,(712,24,37,25,31,1,9,'-25/99','243/1378'),(2,6,25,'M1|M5',all_mice))
        self.window(0,False,(48890,24,67,25,58,1,51,'-68/95','955/1064'),(2,49,1272,'M1|M5',all_mice))

    def test_alternate_week_7_strictly_negative(self):
        self.assertEqual(tuple(c.READINGS),(1,2,3,4,7,8))
        x = c.report(1,True,7)
        self.assertEqual((x['tables'],x['exact_zero'],x['min_difference'],x['max_difference']),
                         (2,0,'-1/4','-1/8'))

    def test_alternate_mixed_empty_and_defined(self):
        x = c.report(8,False,8)
        self.assertEqual((x['tables'],x['empty_group_tables'],x['exact_zero']),(154,6,1))
        self.assertEqual((x['min_difference'],x['max_difference']),('-1','1'))
        y = c.report(8,True,8)
        self.assertEqual((y['tables'],y['empty_group_tables'],y['exact_zero']),(3,3,0))


if __name__ == '__main__':
    unittest.main()
