"""Exact ordered-profile feasibility via a sweep over pooled strength levels."""
from fractions import Fraction as F
from itertools import groupby, product
from pathlib import Path
from random import Random
import argparse
import csv
import sys
import unittest


def number(value):
    """Read decimal inputs as displayed. Prefer exact fractions or decimal text."""
    if isinstance(value, F):
        return value
    try:
        return F(str(value))
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError("Expected a finite rational input") from exc


def data(strengths, x, y, qmin, qmax):
    if any(isinstance(v,(str,bytes)) for v in (strengths,x,y)):
        raise ValueError("Expected sequences of strengths and peaks")
    s, a, b = (tuple(map(number, values)) for values in (strengths, x, y))
    lo, hi = number(qmin), number(qmax)
    if not s or len(s) != len(a) or len(a) != len(b):
        raise ValueError("Supply three equal nonempty sequences")
    if min(s+a+b) <= 0 or any(v >= w for v,w in zip(s,s[1:])):
        raise ValueError("Use positive peaks and strictly increasing positive strengths")
    if not 0 < lo <= hi:
        raise ValueError("Invalid range of input factors")
    return s, a, b, lo, hi


def orders(s, a, b, lo, hi):
    """Include endpoint orders, every internal equality and each open gap."""
    cuts = {lo,hi}
    for i,j in product(s,repeat=2):
        ratio = i/j
        if lo < ratio < hi:
            cuts.add(ratio)
    ends = sorted(cuts)
    points = ends + [(l+r)/2 for l,r in zip(ends,ends[1:])]
    for q in points:
        pooled = [(v,0,x) for v,x in zip(s,a)] + [(q*v,1,y) for v,y in zip(s,b)]
        yield [list(group) for _,group in groupby(sorted(pooled), key=lambda t: t[0])]


def gain_interval(order, e):
    """Return the feasible gain interval for one pooled weak ordering."""
    lower, upper = F(0), None
    greatest = [F(0),F(0)]
    for group in order:
        # Both contributions at a tie must constrain both upper limits.
        for _,visit,peak in group:
            greatest[visit] = max(greatest[visit], peak/(1+e))
        for _,visit,peak in group:
            limit = peak/(1-e)
            if greatest[visit] > limit:
                return None
            if visit == 0:
                lower = max(lower, greatest[1]/limit)
            elif greatest[0]:
                cap = limit/greatest[0]
                if upper is None or cap < upper:
                    upper = cap
            if upper is not None and lower > upper:
                return None
    return lower,upper


def merge(intervals):
    result = []
    for low,high in sorted(intervals,key=lambda z:z[0]):
        if not result:
            result.append((low,high))
            continue
        start,end = result[-1]
        if end is None:
            break
        if end < low:
            result.append((low,high))
        elif high is None or high > end:
            result[-1] = start,high
    return result


def accepted(strengths, x, y, qmin, qmax, e):
    """Union of feasible gains for some q. Zero is an open limit, None is infinity."""
    args = data(strengths, x, y, qmin, qmax)
    e = number(e)
    if not 0 <= e < 1:
        raise ValueError("Relative error must lie in [0,1)")
    intervals = (gain_interval(order,e) for order in orders(*args))
    return merge(part for part in intervals if part is not None)


def optical_error(strengths, x, y, qmin, qmax, gain=1):
    """Least error at fixed gain, from worst pooled inversion in each ordering."""
    s,a,b,lo,hi = data(strengths,x,y,qmin,qmax)
    g = number(gain)
    if g <= 0:
        raise ValueError("Expected a positive gain")
    best = F(1)
    for order in orders(s,a,[v/g for v in b],lo,hi):
        high = loss = F(0)
        for group in order:
            high = max(high,max(item[2] for item in group))
            low = min(item[2] for item in group)
            loss = max(loss,(high-low)/(high+low))
        best = min(best,loss)
    return best


def contains(parts, g):
    return g > 0 and any(a <= g and (b is None or g <= b) for a,b in parts)


class TestSweep(unittest.TestCase):
    def test_ties_and_single_strength(self):
        self.assertEqual(accepted([1],[2],[6],1,1,0), [(F(3),F(3))])
        self.assertEqual(accepted([1],[2],[6],1,2,0), [(F(0),F(3))])
        self.assertEqual(accepted([1],[2],[6],".5",1,0), [(F(3),None)])
        self.assertEqual(accepted([1],[2],[6],".5",2,0), [(F(0),None)])
        self.assertEqual(accepted([1],[2],[6],1,1,".2"), [(F(2),F(9,2))])
        self.assertFalse(contains([(F(0),None)],0))

    def test_disjoint_and_endpoints(self):
        args = ([1,3],[1,4],[2,6])
        self.assertEqual(accepted(*args,".5",2,0), [(F(1,2),F(3,2)),(F(2),F(6))])
        self.assertEqual(accepted(*args,1,1,0), [])
        self.assertEqual(accepted(*args,3,3,0), [(F(1,2),F(1,2))])
        self.assertEqual(accepted(*args,F(1,3),F(1,3),0), [(F(6),F(6))])

    def test_within_visit_failure_and_exact_boundary(self):
        # A fall from 11 to 9 forces e >= .10 for every q and g.
        args = ([1,4],[11,9],[10,10],F(1,4),4)
        self.assertEqual(accepted(*args,".099999"), [])
        self.assertEqual(optical_error(*args), F(1,10))
        self.assertTrue(contains(accepted(*args,F(1,10)),1))

    def test_fixed_gain_failure_and_recovery(self):
        args = ([1,2,3],[3,5,7],[6,10,14],1,1)
        self.assertEqual(accepted(*args,0), [(F(2),F(2))])
        self.assertFalse(contains(accepted(*args,0),1))
        self.assertEqual(optical_error(*args),F(1,3))
        self.assertTrue(contains(accepted(*args,F(1,3)),1))
        self.assertEqual(accepted([1,2],[1,1],[1,1],1,1,0), [(F(1),F(1))])

    def test_direct_recovery_and_reversibility(self):
        rng = Random(1212)
        s = [F(1,10),F(3,10),F(1),F(3),F(10)]
        lo,hi = F(2,5),F(3)
        for _ in range(40):
            q,g = F(rng.randint(4,30),10),F(rng.randint(1,20),10)
            e = F(rng.randrange(5),20)
            def peak(u):
                return u/(1+u) * (1+rng.choice([-e,F(0),e]))
            a,b = [peak(i) for i in s],[g*peak(q*i) for i in s]
            parts = accepted(s,a,b,lo,hi,e)
            self.assertTrue(contains(parts,g))
            inverse = [(F(0) if r is None else 1/r,None if not l else 1/l)
                       for l,r in reversed(parts)]
            self.assertEqual(accepted(s,b,a,1/hi,1/lo,e),inverse)
            t = optical_error(s,a,b,lo,hi)
            self.assertTrue(contains(accepted(s,a,b,lo,hi,t),1))
            if t:
                self.assertFalse(contains(accepted(s,a,b,lo,hi,t*F(999,1000)),1))

    def test_invalid(self):
        for args in [([],[],[],1,1,0),([1,1],[1,2],[1,2],1,1,0),
                     ([1],[1],[0],1,1,0),([1],[1],[1],0,1,0),
                     ([1],[1],[1],2,1,0),([1],[1],[1],1,1,1),
                     ([1],[1],[1],1,1,-1),([1],[1],[float("nan")],1,1,0)]:
            with self.assertRaises(ValueError):
                accepted(*args)


def rabbits(path):
    """Both recorded sides, two adjacent block pairs, both candidate linkage keys."""
    with path.open(encoding="utf-8",newline="") as f:
        rows = list(csv.DictReader(f))
    levels = tuple(map(F,"0.0001 0.0003 0.001 0.003 0.01 0.03 0.1 0.3 1 3 10".split()))
    for key in ("rank","name_rank"):
        columns = {(int(r[key]),int(r["block"]),F(r["strength"])): r for r in rows}
        expected = set(product(range(1,6),range(1,4),levels))
        if len(rows)!=165 or set(columns)!=expected:
            raise ValueError("Check rabbit table")
        for label,earlier,side in product(range(1,6),(1,2),("R_uV_x100","L_uV_x100")):
            for grid in (levels[-5:],levels):
                def amplitudes(block):
                    return tuple(F(columns[label,block,u][side])/100 for u in grid)
                yield grid,amplitudes(earlier),amplitudes(earlier+1)


class Comparisons(unittest.TestCase):
    """Use the other implementation only as the object of comparisons."""
    def case(self, inputs, gains):
        s,x,y,lo,hi = data(*inputs)
        model = main_model.prepare(*inputs)
        within = max((a-b)/(a+b) for visit in (x,y) for i,a in enumerate(visit)
                     for b in visit[i:])
        self.assertEqual(model.order_error(),within)
        for e in (0,".05",".10",".20"):
            parts = accepted(*inputs,e)
            self.assertEqual(parts,main_model.accepted(*inputs,e))
            self.assertEqual(parts,model.intervals(e))
        for g in gains:
            exact = optical_error(*inputs,g)
            self.assertEqual(exact,main_model.minimum(*inputs,gain=g))
            loss,q = model.requirement(g)
            self.assertEqual(loss,exact)
            self.assertTrue(lo <= q <= hi)
            points = main_model.witness(s,x,y,q,g,loss)
            knots = dict(points)
            self.assertEqual([u for u,_ in points],sorted(set(s)|{q*u for u in s}))
            response = [v for _,v in points]
            self.assertEqual(response,sorted(response))
            self.assertGreater(min(response),0)
            for u,old,new in zip(s,x,y):
                self.assertLessEqual(abs(old/knots[u]-1),loss)
                self.assertLessEqual(abs(new/(g*knots[q*u])-1),loss)
            if loss:
                with self.assertRaises(ValueError):
                    main_model.witness(s,x,y,q,g,loss*F(999,1000))

    def test_synthetic_comparison(self):
        for low,high in [(1,1),(".5",2),(3,3),("1/3","1/3"),("1/7","1/7"),(7,7)]:
            self.case(([1,3],[1,4],[2,6],low,high),(F(1,2),F(1),F(2)))
        rng = Random(8017)
        for _ in range(50):
            levels = sorted(rng.sample(range(1,13),rng.randint(1,6)))
            a,b = ([rng.randint(1,12) for _ in levels] for _ in range(2))
            low,high = sorted(F(rng.randrange(1,9),4) for _ in range(2))
            self.case((levels,a,b,low,high),(F(1),))

    def test_rabbit_comparison(self):
        n = 0
        for s,a,b in rabbits(root/"repeat"/"pairs.csv"):
            for lo,hi in ((1,1),(1,2),("0.5",2)):
                self.case((s,a,b,lo,hi),(F(1),))
                n += 1
        self.assertEqual(n,240)

    def test_q_resolution(self):
        for s,a,b in rabbits(root/"repeat"/"pairs.csv"):
            self.assertEqual(min(high/low for low,high in zip(s,s[1:])),3)
            for lo,hi,narrow in [(F(1,2),2,(".999","1.001")),(1,2,(2,2))]:
                self.assertEqual(optical_error(s,a,b,lo,hi),optical_error(s,a,b,*narrow))
                self.assertEqual(accepted(s,a,b,lo,hi,".20"),accepted(s,a,b,*narrow,".20"))

    def test_one_shot_witness(self):
        rows = (iter(v) for v in ([1,2],[3,5],[6,10]))
        self.assertEqual(main_model.witness(*rows,1,2,0),[(1,3),(2,5)])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[2])
    root = cli.parse_args().root.resolve()
    sys.path.insert(0,str(root/"validation"/"profiles"))
    import profile_bounds as main_model
    unittest.main(argv=["independent"])
