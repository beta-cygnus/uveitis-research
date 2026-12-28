"""Independent one-component path enumeration of weekly eligibility; no downloads."""
import argparse
from itertools import product
from pathlib import Path
import unittest
import fellow

ROOT=Path(__file__).resolve().parents[1]


def possibilities(series,cap,fall,restricted,tied):
    # States use just the left score. The other is given by subtraction.
    choices=[range(max(0,v-cap),min(cap,v)+1) for v in series]
    if not fall:
        n=min((i==3)+(series[-1]-i==3) for i in choices[-1])
        choices[-1]=[i for i in choices[-1] if (i==3)+(series[-1]-i==3)==n]
    def step(t,x,y):
        if not restricted:
            return True
        change=series[t+1]-series[t]
        return min(change,0)<=y-x<=max(change,0)
    forward=[set(choices[0])]
    for t in range(11):
        forward.append({y for y in choices[t+1] if any(step(t,x,y) for x in forward[-1])})
    suffix=set(choices[-1])
    answers=[]
    for t in range(10,-1,-1):
        tails=set()
        states=set()
        for x,y in product(forward[t],suffix):
            if not step(t,x,y):
                continue
            tails.add(x)
            left,right=y-x,series[t+1]-series[t]+x-y
            favorable = (left<0)!=(right<0) if fall else (left>0)!=(right>0)
            states.add(favorable and (not tied or 2*x==series[t]))
        answers.append(states)
        suffix=tails
    return answers[::-1]


class Fellow(unittest.TestCase):
    def setUp(self):
        self.z=fellow.data(ROOT)

    def test_separate_components(self):
        for restrict,tied in product((True,False),repeat=2):
            for z in self.z:
                v,s=zip(*z)
                pv=possibilities(v,4,True,restrict,tied)
                ps=possibilities(s,3,False,restrict,tied)
                for i,(a,b) in enumerate(zip(pv,ps),1):
                    expected={x and y for x,y in product(a,b)}
                    pairs=fellow.paths(z,restrict,i,tied)
                    k=min(u for u,_,_ in pairs)
                    self.assertEqual(expected,{bool(j+m) for u,j,m in pairs if u==k})

    def test_joint_extrema(self):
        for restrict,tied,lo,hi,nmin,nmax in ((True,False,2,6,2,6),(False,False,2,49,2,6),
                                               (True,True,0,1,0,1),(False,True,0,6,0,4)):
            _,p=fellow.support(self.z,restrict,0,tied)
            self.assertEqual({(a,b) for a,b,_ in p},
                             {(i,n-i) for n in range(lo,hi+1) for i in range(n+1)})
            self.assertEqual({n for _,_,n in p},set(range(nmin,nmax+1)))

    def test_anchors(self):
        for restrict in (True,False):
            for mouse,week in ((5,9),(1,11)):
                per,_=fellow.support(self.z,restrict,week)
                self.assertEqual(per[mouse-1],{(1,0),(0,1)})
            per,_=fellow.support(self.z,restrict,7)
            self.assertEqual(per[3],{(0,0)})


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--root",type=Path,default=ROOT)
    ROOT=parser.parse_args().root
    unittest.main(argv=["test_fellow"])
