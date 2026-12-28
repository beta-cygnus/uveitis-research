"""Tiny direct history enumeration, explicit impossibilities and hand-derived bounds."""
from itertools import product
from pathlib import Path
from argparse import ArgumentParser
import unittest

import proof

SOURCE = Path(__file__).resolve().parents[1]/"source"


def brute(path, cap, cut, case, terminal):
    # Generate individual-eye values directly, then enumerate entire toy histories.
    eye = [(v,s,s+u) for v,s,u in product(range(5),range(4),range(cap+1))
           if s+u<=4 and (not u or v>=cut)]
    both = [(a,b) for a,b in product(eye,repeat=2)]
    layers = [[p for p in both if tuple(map(sum,zip(*p)))[:2]==z] for z in path]
    costs = {}
    for trail in product(*layers):
        if sum(s==3 for v,s,t in trail[-1])!=terminal:
            continue
        score = 0
        for start,stop in zip(trail,trail[1:]):
            dv,ds,dt = [[y-x for x,y in zip(m,n)] for m,n in zip(zip(*start),zip(*stop))]
            if "a" in case and any(y>=0 and z<0 for y,z in zip(ds,dt)):
                break
            if "b" in case and min(dt)<0:
                break
            if "c" in case and any(min(d)<0<max(d) for d in (dv,ds)):
                break
            if sum(dv)<0<sum(ds) and min(ds)>=0 and not any(dt):
                score += all(v<0 for v,s in zip(dv,ds) if s)
        else:
            cost = sum(t>s for pair in trail for v,s,t in pair)
            costs[score] = min(cost,costs.get(score,cost))
    if costs:
        return min(costs), max(costs), costs[max(costs)]


class TestProof(unittest.TestCase):
    def test_small(self):
        examples = [(((2,0),(0,1),(0,1)),1,1,0),
                    (((1,1),(1,0),(0,1)),1,1,0),
                    (((2,0),(0,2)),2,2,0),
                    (((6,3),(1,4)),1,2,1),
                    (((2,0),(0,2)),1,2,0),
                    (((0,6),(0,5)),1,1,1)]
        for case,(seq,lim,cut,last) in product(proof.CASES,examples):
            self.assertEqual(proof.local(seq,lim,cut,case,last),brute(seq,lim,cut,case,last))

    def test_strict(self):
        # Net S up, one side falls even though T is flat and V reciprocates.
        start = (3,1,0,1,2,1)
        stop = (0,2,2,0,2,1)
        self.assertFalse(proof.signs(start,stop)[-1])
        # V falls in the other eye, so a tie in both T is not enough.
        self.assertFalse(proof.signs((2,2,0,0,1,0),(2,0,1,0,1,0))[-1])
        # No new declines (a) still permits a T fall if S itself falls.
        opposite, extra, drop, strict = proof.signs((0,0,1,0,1,0),(0,0,0,0,0,0))
        self.assertEqual((opposite,extra,drop,strict),(False,False,True,False))

    def test_archive(self):
        archive = proof.load(SOURCE)
        for key,case,cap,cut in product(archive,proof.CASES,(1,2),range(1,5)):
            n = {1:8,2:8,3:7,4:7,5:7,6:7,7:6,8:6}[key]
            actual = proof.solve(archive[key],cap,cut,case)
            if key in (5,6) or ("b" in case and cut>2):
                self.assertIsNone(actual)
                continue
            upper = n - 2*(cap==1 and cut>2) - (cut==4)
            fee = upper + 2*(cap==1 and cut<=2) + 3*("b" in case)
            self.assertEqual(actual,(0,upper,fee))


if __name__=="__main__":
    p=ArgumentParser()
    p.add_argument("--source",type=Path,default=SOURCE)
    SOURCE=p.parse_args().source
    unittest.main(argv=["test_proof"])
