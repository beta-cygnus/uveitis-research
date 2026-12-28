"""Optical-only test with a hypothetical finite upper log-slope K."""
import argparse
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from random import Random
import sys


def number(value):
    try:
        return value if isinstance(value,F) else F(str(value))
    except (ZeroDivisionError,ValueError) as exc:
        raise ValueError("Expected a finite rational number") from exc


def boxes(strengths, x, y, e, k):
    if type(k) is not int or k < 1:
        raise ValueError("K must be a positive integer")
    e = number(e)
    if not 0 <= e < 1:
        raise ValueError("Error must be in [0,1)")
    if any(isinstance(v,(str,bytes)) for v in (strengths,x,y)):
        raise ValueError("Supply three numeric sequences")
    s,a,b = (tuple(map(number,v)) for v in (strengths,x,y))
    if not s or len(s)!=len(a) or len(s)!=len(b) or min(s+a+b)<=0:
        raise ValueError("Supply positive strengths and peaks of matching length")
    if any(i>=j for i,j in zip(s,s[1:])):
        raise ValueError("Strengths must increase strictly")
    # Store powered input, lower response, upper response.
    return tuple([(u**k,z/(1+e),z/(1-e)) for u,z in zip(s,row)] for row in (a,b))


def fits(row):
    """Test every ordered pair of intervals on one visit's fixed input grid."""
    return all(lo <= hi or u*hi >= v*lo
               for (u,lo,_),(v,_,hi) in product(row,repeat=2))


def within(strengths,x,y,e,k):
    """Can each visit separately follow its own monotone curve with this slope cap?"""
    return all(map(fits,boxes(strengths,x,y,e,k)))


def accepted(strengths,x,y,qmin,qmax,e,k):
    """Inclusive bounds on q**k, or None. No vertical gain change is allowed."""
    left,right = number(qmin),number(qmax)
    if not 0 < left <= right:
        raise ValueError("Invalid range for q")
    a,b = boxes(strengths,x,y,e,k)
    if not fits(a) or not fits(b):
        return None
    low,high = left**k,right**k
    for (u,lx,hx),(v,ly,hy) in product(a,b):
        if ly > hx:
            low = max(low, u*ly/(v*hx))
        if lx > hy:
            high = min(high, u*hy/(v*lx))
        if low > high:
            return None
    return low,high


def check(condition, label):
    if not condition:
        raise ValueError(label)


def realize(a,b,power):
    """Evaluate the lowest admissible envelope at every powered input."""
    pooled = a + [(u*power,lo,hi) for u,lo,hi in b]
    for v,_,upper in pooled:
        value = max(lo*min(1,v/u) for u,lo,_ in pooled)
        if value > upper:
            return False
    return True


def tests():
    # A twofold increase requires q**K >= 2 at the same nominal strength.
    check(accepted([1],[1],[2],1,2,0,1)==(2,2), "Doubling")
    check(accepted([1],[1],[2],1,2,0,2)==(2,4), "Root boundary")
    check(accepted([1],[1],[2],"1.5","1.5",0,2)==(F(9,4),F(9,4)), "Feasible shift")
    check(accepted([1],[2],[1],".5",2,0,1)==(F(1,2),F(1,2)), "Halving")
    check(accepted([1],[1],[2],1,"1.4",0,2) is None, "Range too narrow")
    check(not within([1,2],[1,3],[2,2],0,1), "Too steep")
    check(not within([1,2],[3,2],[2,2],0,4), "Decreasing")
    check(accepted([1,2],[1,2],[2,4],2,2,0,1)==(2,2), "Pooled tie")
    check(accepted([1,2],[1,2],[2,4],1,3,0,1)==(2,3), "Plateau permitted")
    check(accepted([1,2],[1,2],[3,4],2,2,0,4) is None, "Conflicting tie")
    check(accepted([1],[9],[11],1,1,"0.1",1)==(1,1), "Touching boxes")
    check(accepted([1],[9],[11],1,1,"0.09999",1) is None, "Missed tie")
    for q,e,k in ((0,0,1),(2,0,1),(1,1,1),(1,0,0),(1,0,1.5)):
        try:
            accepted([1],[1],[1],q,1,e,k)
        except ValueError:
            continue
        raise ValueError("Invalid range, error or K accepted")
    rng = Random(23)
    for _ in range(60):
        s = sorted(rng.sample(range(1,10),3))
        x,y = (sorted(rng.choices(range(1,9),k=3)) for _ in range(2))
        k,e = rng.choice((1,2,4)),rng.choice((0,"0.1","0.2"))
        a,b = boxes(s,x,y,e,k)
        part = accepted(s,x,y,".5",2,e,k)
        sweep = {F(1,2)**k,F(4,5)**k,F(1),F(3,2)**k,F(2)**k}
        if part:
            lo,hi = part
            sweep.update((lo,hi,(lo+hi)/2,(lo+F(1,2)**k)/2,(hi+F(2)**k)/2))
        for power in sweep:
            check(realize(a,b,power)==(part is not None and lo<=power<=hi), "Envelope")
        inverse = accepted(s,y,x,".5",2,e,k)
        check(inverse == (None if part is None else (1/hi,1/lo)), "Reversal")


def rabbit(root):
    sys.path.insert(0,str(root/"validation"/"profiles"))
    import control
    s = control.LEVELS[-5:]
    data = control.dataset()
    rows = [(animal,side,x[-5:],y[-5:]) for animal,side,x,y in control.records(data,"key",1)]
    retained = {animal for animal,_,_,_ in control.records(data,"stable",1)}
    check(len(rows)==10 and len({r[0] for r in rows})==5 and len(retained)==3, "Check key")
    expected = {
        # K = 1,2,4 in order. Within / fixed / increase allowed / either / animals /
        # narrow / narrow animals / narrow after omitting unresolved identifiers.
        5: [(3,0,0,1,1,0,0,0),(3,0,0,1,1,1,1,1),(3,0,0,1,1,1,1,1)],
        10: [(4,0,0,3,2,1,1,0),(4,0,0,3,2,2,2,1),(4,0,0,3,2,3,2,1)],
        20: [(7,2,2,4,2,2,2,1),(8,2,2,4,2,4,2,2),(8,2,2,4,2,4,2,2)],
    }
    print("error_percent K within fixed q_ge_1 either animals near_one animals near_one_stable")
    for pct,k in product((5,10,20),(1,2,4)):
        e = F(pct,100)
        count = sum(within(s,x,y,e,k) for _,_,x,y in rows)
        fits_by_range = []
        for left,right in ((1,1),(1,2),(".5",2),(".9","1.1")):
            fitting = [animal for animal,_,x,y in rows if accepted(s,x,y,left,right,e,k)]
            fits_by_range.append(fitting)
        fixed,clear,either,narrow = fits_by_range
        result = (count,len(fixed),len(clear),len(either),len(set(either)),
                  len(narrow),len(set(narrow)),sum(i in retained for i in narrow))
        check(result==expected[pct][(1,2,4).index(k)], "Profile summary")
        print(pct,k,*result)

    _,_,x,y = next(row for row in rows if row[:2]==("5","R"))
    cap = (y[0]/x[0])*F(11,9)
    check(cap==F(178090,198603) and cap<F(".9") and cap>F(".9")**2, "Worked example")
    for k in (1,2,4):
        check(accepted(s,x,y,".5",2,".10",k)==(F(1,2)**k,cap), "Example envelope")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[2])
    args = cli.parse_args()
    tests()
    rabbit(args.root.resolve())
    print("PASS finite log-slope bounds and rabbit control.")
