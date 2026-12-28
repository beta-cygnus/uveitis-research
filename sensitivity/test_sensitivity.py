"""Direct enumeration and algebraic checks independent of the transfer recurrence."""
from fractions import Fraction as Q
from itertools import product
import unittest

import sensitivity as s


def brute(path,style):
    # p = 1/4, rho = alpha = 4/5, redraw probabilities in units of 1/80.
    pi = {(0,0):57, (0,1):3, (1,0):3, (1,1):17}
    layers = []
    for j,(v,r) in enumerate(path):
        opts = []
        for a,b,f in product(range(5),range(4),pi):
            if not (0<=v-a<=4 and 0<=r-b<=3):
                continue
            if j==len(path)-1 and (int(b==3)+int(r-b==3))!=max(0,r-4):
                continue
            opts.append(((a,b,f[0]),(v-a,r-b,f[1])))
        layers.append(opts)
    marked = [i for i in range(len(path)-1)
              if path[i][0]>path[i+1][0] and path[i][1]<path[i+1][1]]
    tally = [[0]*(1<<len(marked)) for _ in range(3)]
    burden = [0]*3
    for trace in product(*layers):
        flags = [tuple(side[2] for side in pair) for pair in trace]
        n = pi[flags[0]]
        for old,new in zip(flags,flags[1:]):
            n *= 320*(old==new)+pi[new]
        for (a,b,_),(c,d,_) in trace:
            if style=="balanced":
                n *= 128//(2**(abs(a-c)+abs(b-d)))
            if style=="aligned" and ((a>c and b>d) or (a<c and b<d)):
                n *= 4
        applied = [[[v,r,r+f*(v>=2)] for v,r,f in pair] for pair in trace]
        missed = sum(t-r for pair in applied for v,r,t in pair)
        opposed = added = decline = False
        good = set(marked)
        for i,(old,new) in enumerate(zip(applied,applied[1:])):
            left,right = [[b-a for a,b in zip(x,y)] for x,y in zip(old,new)]
            if any(min(pair)<0<max(pair) for pair in zip(left[:2],right[:2])):
                opposed = True
            for v,r,t in (left,right):
                if t<0:
                    decline = True
                    if r>=0:
                        added = True
                if t!=0 or r<0 or (r>0 and v>=0):
                    good.discard(i)
        if opposed and style!="uniform":
            continue
        mask = sum(1<<marked.index(i) for i in good)
        for k,retain in enumerate([True,not added,not decline]):
            if retain:
                tally[k][mask] += n
                burden[k] += missed*n
    return tally,burden


class Check(unittest.TestCase):
    def test_exhaustive(self):
        law = s.integer_law(Q(1,4),Q(4,5),Q(4,5))
        for z in [((3,0),(2,1),(0,2)), ((1,2),(1,1)), ((4,3),(1,4)),
                  ((3,0),(2,0),(2,1))]:
            for style in s.STYLES:
                rows,missed = brute(z,style)
                for rule in range(3):
                    marks,poly,m = s.local(z,style,2,law,rule)
                    # Initial transfer weight uses 400 units rather than 80.
                    self.assertEqual(poly,[5*x for x in rows[rule]])
                    self.assertEqual(m,5*missed[rule])

    def test_forced_and_together(self):
        # Start V=(2,4),(4,2) or (3,3), end V=(1,0) or (0,1).
        # One S rise, no possible U at the later visit.
        z = ((6,3),(1,4))
        for p,r,a in product(s.PROBS,(Q(0),Q(4,5)),(Q(0),Q(4,5))):
            n,values = s.group([z],"together",2,p,r,a,0)
            self.assertEqual(values["n1"], p*(1-p)*(1-r))
            self.assertEqual(values["missed"],2*p)

    def test_impossible(self):
        z = ((1,1),(0,0))
        for rule in (0,1):
            self.assertGreater(s.group([z],"together",2,Q(1,4),0,0,rule)[0],0)
        self.assertEqual(s.group([z],"together",2,Q(1,4),0,0,2),(0,{}))

    def test_independent_mice(self):
        z = ((6,3),(1,4))
        q = Q(3,16)
        n,values = s.group([z,z],"together",2,Q(1,4),0,0,0)
        self.assertEqual(values["n2"],q*q)
        self.assertEqual(values["n1"],2*q*(1-q))
        self.assertEqual(values["missed"],1)


if __name__=="__main__":
    unittest.main()
