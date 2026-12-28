"""Exact stress test of a fixed vertical-scale explanation on invented curves."""
import argparse
from fractions import Fraction as F
from itertools import product
from math import isqrt
from pathlib import Path
import sys

S = (F(1,10), F(1), F(10))
LOSS = F(3,4)
CUT = F(4,5)
ERRORS = tuple(map(F, ("0", ".025", ".05", ".06", ".061", ".062", ".075", ".10")))


def check(ok, label):
    if not ok:
        raise ValueError(label)


def ratio(e):
    e = F(str(e))
    check(0 <= e < 1, "Require 0 <= e < 1")
    return (1+e)/(1-e)


def signals(q,g=LOSS):
    q,g = F(str(q)),F(str(g))
    check(1 <= q <= 2 and g in (LOSS,1), "Outside the synthetic comparison")
    return (tuple(z/(1+z) for z in S), tuple(g*q*z/(1+q*z) for z in S))


def inversion(q,either=True,high_only=False,g=LOSS):
    """Worst conflicting peak ratio in the best null ordering, before errors."""
    a,b = signals(q,g)
    up = max(F(1),a[-1]/b[-1])
    down = max(F(1),b[-1]/a[-1] if high_only else b[0]/a[0])
    return min(up,down) if either else up


def rejects(q,e,either=True,high_only=False,g=LOSS):
    """True only when every possible reading rejects g'=1 at the same tolerance."""
    return inversion(q,either,high_only,g) > ratio(e)**2


def reference(q,e,g=LOSS):
    """Worst and best observed later/earlier ratio at the middle strength."""
    a,b = signals(q,g)
    h = ratio(e)
    return b[1]/a[1]/h, b[1]/a[1]*h


def window(e,either=True):
    """True q values giving robust rejection AND a missed 20% flag for every reading.

    Intersect the open interval returned here with [1,2]. None denotes +infinity
    in the upper endpoint and an empty set if returned instead of the tuple.
    """
    h = ratio(e)
    d = h*h
    if 15-8*h <= 0 or (either and 33-4*d <= 0):
        return None
    lo = 8*h/(15-8*h)  # middle ratio strictly above 4/5 even after adverse error
    if either:
        lo = max(lo,40*d/(33-4*d))
    hi = 4/(33*d-40) if 33*d > 40 else None
    if lo >= 2 or (hi is not None and hi <= max(lo,1)):
        return None
    return lo,hi


def critical_bracket(r):
    """Rational enclosure of the exclusive boundary (sqrt(r)-1)/(sqrt(r)+1)."""
    scale = 10**13
    i = isqrt(r.numerator * scale**2 // r.denominator)
    lo,hi = F(i,scale),F(i+1,scale)
    check(lo**2 <= r < hi**2, "Root bound")
    return (lo-1)/(lo+1),(hi-1)/(hi+1)


def best_both_directions():
    """Increasing and decreasing obstruction ratios meet at a quadratic root."""
    lo,hi = F(1),F(2)
    for _ in range(60):
        q = (lo+hi)/2
        if 929*q*q-1616*q-160 < 0:
            lo = q
        else:
            hi = q
    # L increases with q. Bracket both q* and the corresponding error supremum.
    lower = critical_bracket(33*lo/(4*(10+lo)))[0]
    upper = critical_bracket(33*hi/(4*(10+hi)))[1]
    check(F("1.833441")<lo<hi<F("1.833443"),"Maximum location")
    check(F(".06129273")<lower<upper<F(".06129275"),"Maximum tolerance")
    return lo,hi,lower,upper


def constructed(s,a,b,p,e):
    """An explicit common reading if the K=1 alternative curve at p is feasible."""
    h = ratio(e)
    u = s + tuple(p*t for t in s)
    true = a+b
    alt = [max(t/h*min(F(1),v/z) for t,z in zip(true,u)) for v in u]
    common = [max(t,r)*(1-e) for t,r in zip(true,alt)]
    for obs,t,r in zip(common,true,alt):
        check(abs(obs/t-1)<=e and abs(obs/r-1)<=e, "Admissible shared reading")
    for (x,m),(y,n) in product(zip(u,alt),repeat=2):
        if x<=y:
            check(m<=n and n*x<=m*y,"Alternative order and log-slope")
    return common


def compare(root):
    sys.path.insert(0,str(root/"validation"/"profiles"))
    import profile_bounds as model
    import slope
    # Grid plus special cases, including the exact 5% crossing.
    points = {F(j,20) for j in range(20,41)} | {F(8,7),F(40,29),F(5880,3383)}
    cases = 0
    for q,g,either in product(sorted(points),(LOSS,F(1)),(False,True)):
        a,b = signals(q,g)
        lo = F(1,2) if either else F(1)
        for indices in ((0,1,2),(0,2),(2,)):
            s,x,y = (tuple(v[i] for i in indices) for v in (S,a,b))
            single = len(s)==1
            r = inversion(q,either,single,g)
            exact = model.minimum(s,x,y,lo,2)
            check(ratio(exact)==r, "Order-only requirement")
            l,u = critical_bracket(r)
            check(ratio(l)**2 <= r < ratio(u)**2, "Cutoff")
            for e in ERRORS:
                should_fail = rejects(q,e,either,single,g)
                # Applying uncertainty to both generating and fitted values.
                effective = 2*e/(1+e*e)
                check((exact>effective)==should_fail, "Error composition")
                span = slope.accepted(s,x,y,lo,2,effective,1)
                check((span is None)==should_fail, "K=1 equivalence")
                if span is not None:
                    # Construct, rather than merely count, a jointly compatible reading.
                    p = q if a[-1]/b[-1] <= ratio(e)**2 else F(2,3)
                    check(span[0]<=p<=span[1], "Explicit null factor")
                    common = constructed(s,x,y,p,e)
                    check(model.minimum(s,common[:len(s)],common[len(s):],p,p)<=e,
                          "Alternative compatibility")
                if g==LOSS and not single:
                    w = window(e,either)
                    inside = w is not None and w[0]<q and (w[1] is None or q<w[1])
                    check(inside==(should_fail and reference(q,e)[0]>CUT), "Window")
                if g==1:
                    check(not should_fail, "Unchanged-scale control")
                cases += 1
    check(inversion(2)==F(14,11) and reference(2,0)==(1,1), "Hidden-loss case")
    check(not rejects(F(5880,3383),".05") and rejects(F(7,4),".05"),"Strict edge")
    check(not rejects(F(5,4),0) and rejects(F(5,4),0,False), "Directional ambiguity")
    a,b = signals(F(5,4))
    check(slope.accepted(S,a,b,".5",2,0,1)==(F(1,2),F(55,72)), "Counterexample")
    check(rejects(2,".06") and not rejects(2,".061"),"Readings vs perfect peaks")
    print("PASS",cases,"synthetic checks on triples, endpoint pairs and high peaks.")


def render(w):
    if w is None:
        return "empty"
    l,r = w
    return f"({l}, {r})" if r is not None and r<=2 else f"({l}, 2]"


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[3])
    opt = cli.parse_args()
    compare(opt.root)
    ql,qr,el,er = best_both_directions()
    print(f"Both directions: peak at q ~ {float((ql+qr)/2):.6f}, e < approximately {float(50*(el+er)):.6f}%.")
    print("Synthetic gain 3/4. Robust rejection and reference always misses a 20% flag.")
    print("e | nondecreasing input | either direction")
    for e in ERRORS:
        print(e,render(window(e,False)),render(window(e)),sep=" | ")
    print("q | middle ratio | exclusive e boundary (%) rounded for display")
    for q in (F(j,20) for j in range(20,41)):
        out = []
        for either in (False,True):
            l,r = critical_bracket(inversion(q,either))
            out.append(f"{float(50*(l+r)):.5f}" if l>0 else "none")
        print(q,reference(q,0)[0],*out,sep=" | ")
