"""Independent small-sample checks using intersection counts and assignment bounds."""
import unittest
from itertools import permutations, product
from fractions import Fraction as Q
from collections import defaultdict
import adjacent as model


def count_bounds(n,d,a,b):
    # d decline, a prior positives, b final positives.
    return max(0,d+b-n-a),min(d,b,n-a)


def increases(px,block,limit=100):
    """Hold first visit ordered by height and permute only the second."""
    def heights(week):
        r=block[week]
        return [Q(r["y0"])-int(r[name].split(":")[1]) for name in ("dot1","dot2","dot3")]
    start=heights(5)
    finish=heights(13)
    lo=min(sum(limit*(b-px)>100*(a+px) for a,b in zip(start,perm)) for perm in permutations(finish))
    hi=max(sum(limit*(b+px)>100*(a-px) for a,b in zip(start,perm)) for perm in permutations(finish))
    return lo,hi


class TestAdjacent(unittest.TestCase):
    def test_pigeonhole(self):
        for n in range(1,5):
            for d,a,b in product(range(n+1),repeat=3):
                result=model.feasible(set(range(n)),set(range(d)),a,b)
                _,new,final=zip(*result)
                self.assertEqual((min(new),max(new)),count_bounds(n,d,a,b))
                self.assertEqual((min(final),max(final)),(max(0,d+b-n),min(d,b)))

    def test_published_rows(self):
        for r in model.bounds():
            sums=[0]*4
            for g in ("1","2"):
                d=sum(float(x["v"+str(r["day_start"])])-float(x["vLate"])>=r["min_fall"]
                      for x in model.read("grades") if x["block"]==g)
                f=next(x for x in model.read("incidence") if x["block"]==g and x["feature"]==r["feature"])
                a,b=int(f["w"+str(r["week_start"])]),int(f["w13"])
                x,y=count_bounds(3,d,a,b)
                sums=[v+w for v,w in zip(sums,(x,y,max(0,d+b-3),min(d,b)))]
            self.assertEqual(sums,[r[k] for k in ("fall_incident_min","fall_incident_max",
                                                 "fall_terminal_min","fall_terminal_max")])

    def test_three_way(self):
        # Independently combine bounds on intersections of four sets in three cases.
        index=defaultdict(dict)
        for r in model.read("points"):
            index[(r["readout"],r["block"])][int(r["week"])]=r
        for r in model.triples():
            sums=defaultdict(int)
            for g in ("1","2"):
                data=index[r["readout"],g]
                d=sum(float(x["v30"])-float(x["vLate"])>=r["min_fall"]
                      for x in model.read("grades") if x["block"]==g)
                low,high=increases(r["margin_px"],data)
                weak,_=increases(r["margin_px"],data,80)
                sums["ratio_up_min"]+=low
                sums["ratio_up_max"]+=high
                for f in model.read("incidence"):
                    if f["block"]!=g:
                        continue
                    key={"HRM":"material","photoreceptor":"photo","EZ":"layers","ONL":"onl"}[f["feature"].split("_")[0]]
                    a,b=int(f["w5"]),int(f["w13"])
                    sums[key+"_min"]+=max(0,d+b+low-6-a)
                    sums[key+"_max"]+=min(d,b,3-a,high)
                    if key=="onl":
                        sums["onl_absolute_min_if_fellow_ge_80pct"]+=max(0,d+b+weak-6-a)
            self.assertEqual(dict(sums),{k:r[k] for k in sums})

    def test_case_stress(self):
        v=[r for r in model.triples() if r["readout"]=="dark_OP"]
        self.assertEqual(len(v),6)
        for r in v:
            self.assertEqual((r["onl_min"],r["onl_max"]),(1,2))
            self.assertEqual(r["onl_absolute_min_if_fellow_ge_80pct"],int(r["margin_px"]<=2))
        # One lost intersection member removes a guaranteed count of one.
        self.assertEqual(count_bounds(3,2,0,2),(1,2))
        self.assertEqual(count_bounds(3,1,0,2),(0,1))
        # With no bound on the fellow-eye ratio, a higher ratio can mean lower response.
        self.assertGreater(Q(9,10)/Q(3,5),Q(1))
        self.assertLess(Q(9,10),Q(1))

    def test_response_signs(self):
        rows=list(model.paired())
        self.assertEqual(len(rows),8)
        left=[r for r in rows if r["eye"]=="L"]
        self.assertEqual({r["direction"] for r in left},{"opposite"})
        right=[r for r in rows if r["eye"]=="R"]
        self.assertEqual(sum(r["direction"]=="same" for r in right),3)
        for r in model.read("eyes"):
            sign=int(r["w10"])-int(r["w0"])
            self.assertGreater(abs(sign),4)
            if r["eye"]=="L":
                for k,a,b in product("fb","ab","ab"):
                    self.assertLess(sign*(Q(r[k+"10"+a])-Q(r[k+"0"+b])),0)


if __name__=="__main__":
    unittest.main()
