"""Independent finite checks, per-unit combinations never exported as subjects."""
from fractions import Fraction as F
from itertools import product, permutations, combinations_with_replacement
import unittest
import means
import panels

def support(n):
    # Integer eye grades or sums of two integer grades, 5 paired mice.
    # For each pair of visit totals, bit d records a possible number of decreases.
    cap=40//n
    table={(0,0):1}
    for _ in range(n):
        nxt={}
        for (x,y),mask in table.items():
            for a,b in product(range(cap+1),repeat=2):
                key=x+a,y+b
                nxt[key]=nxt.get(key,0)|(mask<<(a>b))
        table=nxt
    return table

class TestMeans(unittest.TestCase):
    def setUp(self):
        self.data=means.read_means()

    def test_integer(self):
        for n in (10,5):
            reachable=support(n)
            for (series,t),a in self.data.items():
                if t!=8:
                    continue
                b=self.data[series,12]
                for i in (0,1):
                    table=reachable[int(10*a[i]),int(10*b[i])]
                    drops,positive=means.grades(n,a[i],b[i],F(n,10))
                    self.assertEqual(table,sum(1<<k for k in range(drops[0],drops[1]+1)))
                    self.assertGreaterEqual(positive[0],1)
                    self.assertLessEqual(positive[1],n)

    def test_enclosures(self):
        output={(s,u,m,t):(l,h) for s,u,n,m,t,l,h in means.calculate(self.data)}
        self.assertEqual(len(output),122)
        for (s,u,m,t),(l,h) in output.items():
            if m=='whole_eye' and t!='oct_maximum_12':
                lo,hi=output[s,u,'bounded',t]
                self.assertTrue(lo<=l<=h<=hi)
            if '_fall_' in t:
                self.assertEqual(l,0)
        self.assertEqual(output['Reg-2.3','eye','bounded','both_positive_12'],(7,10))
        self.assertEqual(output['Reg-2.3','eye','bounded','both_positive_low_12'],(0,10))
        self.assertEqual(output['Reg-2.3','eye','whole_eye','oct_maximum_12'],(1,7))
        self.assertEqual(output['Vit_D-15','eye','whole_eye','oct_maximum_12'],(0,2))

    def test_continuous(self):
        # Independent capacity criterion for strict falls with increasing totals.
        for n in (10,5):
            for (s,t),a in self.data.items():
                if t!=8:
                    continue
                b=self.data[s,12]
                for i in (0,1):
                    drop,pos=means.grades(n,a[i],b[i],F(0))
                    increase=n*(b[i]-a[i]-F(1,10))
                    self.assertEqual(drop,(0,max(k for k in range(n) if increase<4*(n-k))))
                    self.assertEqual(pos[1],n)

    def test_joint(self):
        # Exhaust all subsets of five anonymous units, then check all three-way
        # set-intersection bounds with exact cardinalities.
        reach={}
        for a,b,c in product(range(32),repeat=3):
            k=tuple(t.bit_count() for t in (a,b,c))
            reach.setdefault(k,set()).add((a&b&c).bit_count())
        for k,possible in reach.items():
            self.assertEqual(means.joint(5,*[(t,t) for t in k]),(min(possible),max(possible)))

    def test_extreme(self):
        for s,u,k,gap,m,sem2 in means.zero_overlap(self.data):
            self.assertEqual(s,'Reg-2.3')
            self.assertEqual(gap, F('313.50') if u=='eye' else F('470.25'))
            mean=F('-94.05')
            # Equal negative values and zero remainder minimize variance.
            actual=(m*(5*mean/m-mean)**2+(5-m)*mean**2)/20
            self.assertEqual(actual,sem2)

    def test_order(self):
        for a,b in product(combinations_with_replacement(range(3),4),repeat=2):
            for allow_ties in (False,True):
                brute=max(sum(x>y or (allow_ties and x==y) for x,y in zip(perm,b))
                          for perm in permutations(a))
                self.assertEqual(panels.wins(a,b,allow_ties),brute)

    def test_figures(self):
        dots=panels.read_marks()
        self.assertEqual(len(set(dots)),120)
        self.assertLess(panels.check(dots),29.45)
        self.assertEqual(len(set(panels.bilateral(list(2**i for i in range(10))))),945)
        reg={(n,r,k):(a,b) for s,n,r,k,a,b in panels.stats(dots) if s=='Reg-2.3'}
        self.assertEqual(reg[10,2,'low8_10_12'],(7,9))
        self.assertEqual(reg[10,3,'low8_12'],(7,9))
        self.assertEqual(reg[10,3,'low8_10_12'],(5,9))
        self.assertEqual(reg[10,2,'f_fall_low8_12'],(0,3))
        self.assertEqual(reg[10,2,'f_fall_ties_low8_12'],(0,5))
        self.assertEqual(reg[10,2,'f_rise_low8_12'][0],2)
        self.assertEqual(reg[10,2,'text_f_rise_low8_12'][0],1)
        self.assertEqual(reg[10,2,'plot_f12_and_oct12_and_low12'][0],6)
        self.assertEqual(reg[10,2,'text_f12_and_oct12_and_low12'][0],5)
        self.assertEqual(reg[5,2,'low8_10_12'],(4,5))
        self.assertEqual(reg[5,2,'f_rise_low8_12'][0],1)

if __name__=='__main__':
    unittest.main()
