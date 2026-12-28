"""Independent checks by projecting from response scales back to possible inputs.

Only the final parity check imports the implementation being audited.
"""
from argparse import ArgumentParser
from collections import Counter
from csv import DictReader
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
from pathlib import Path
from random import Random
import sys

HERE = Path(__file__).resolve().parent
HALF = F(1, 2)
EXAMPLE = ((1,4), (40,80), (72,144), (80,160), (50,100), HALF, 2)


def rules(s, x, y, h):
    # Earlier/later observations too different to be equal impose strict
    # order constraints on q, once a common vertical scale is proposed.
    if any(u[i]>h*u[j] for u in (x,y) for j in range(len(s)) for i in range(j)):
        return None
    return [(t/u, b/a/h, b/a*h) for t,a in zip(s,x) for u,b in zip(s,y)]


def span(constraints, gain, end):
    # Both returned limits on q are open. The caller's limits are closed.
    lower,upper = 0,end+1
    for q,lo,hi in constraints:
        if gain<lo:
            lower=max(q,lower)
        elif gain>hi:
            upper=min(q,upper)
    return lower,upper


def possible(start, end, *spans):
    low = max(s[0] for s in spans)
    high = min(s[1] for s in spans)
    return low<high and low<end and start<high


def project(constraints, start, end):
    if constraints is None:
        return [],set()
    cuts = sorted({k for _,lo,hi in constraints for k in (lo,hi)})
    regions = []
    supports = set()

    def add(g, a, b):
        q = span(constraints,g,end)
        if possible(start,end,q):
            # At a finite endpoint strict order requirements can only relax.
            if regions and regions[-1][1]==a:
                regions[-1]=(regions[-1][0],b)
            else:
                regions.append((a,b))
            supports.add(q)

    prev = 0
    for k in cuts:
        add((prev+k)/2,prev,k)
        add(k,k,k)
        prev=k
    add(prev*2,prev,None)
    return regions,supports


def reference(case):
    s,x,y,u,v,lo,hi,e = case
    s,x,y,u,v = (tuple(F(str(t)) for t in seq) for seq in (s,x,y,u,v))
    lo,hi,e = map(lambda t:F(str(t)),(lo,hi,e))
    h = (1+e)/(1-e)
    a,b = rules(s,x,y,h), rules(s,u,v,h)
    order = (a is None,b is None)
    both = None if any(order) else a+b
    ga,qa = project(a,lo,hi)
    gb,qb = project(b,lo,hi)
    single = (not ga and not order[0],not gb and not order[1])
    separate = any(possible(lo,hi,i,j) for i in qa for j in qb)
    gains,_ = project(both,lo,hi)
    unit = any(l<=1 and (r is None or 1<=r) for l,r in gains)
    status = ("order" if any(order) else "single" if any(single) else
              "no_shared_q" if not separate else "no_shared_g" if not gains else
              "free_only" if not unit else "unit")
    assert len(s)>2 or status!="no_shared_q"
    return dict(status=status,order=order,single=single,separate=separate,
                common=bool(gains),unit=unit,gains=gains), (a,b,both)


def two_strengths():
    # Verify the explicit one-wave construction over examples with ties,
    # exact input crossings, wide shifts and shifts between the strengths.
    levels=list(combinations_with_replacement(range(1,4),2))
    for (a,b),(c,d),q in product(levels,levels,(F(1,8),F(1,4),HALF,2,4,8)):
        g=F(c,b) if q>1 else F(d,a)
        knots=[(1,a),(4,b),(q,c/g),(4*q,d/g)]
        assert all(y<=z for i,y in knots for j,z in knots if i<=j)


def special():
    for e in (0, F(1,11)-F(1,10**9), F(1,11), F(1,11)+F(1,10**9),
              F(3,13)-F(1,10**9),F(3,13), F(1,2)):
        case = EXAMPLE+(e,)
        result,(a,b,_) = reference(case)
        assert all(possible(HALF,2,span(z,1,2)) for z in (a,b))
        assert result["separate"] and result["common"]==(e>=F(1,11))
        assert result["unit"]==(e>=F(3,13))
        if e==F(1,11):
            assert result['gains']==[(F(3,4),F(3,4)),(F(3,2),F(3,2))]
        yield case
    # Duplicate waves add no new constraints. Two disconnected intervals remain.
    case=((1,3),(1,4),(2,6),(1,4),(2,6),HALF,2,0)
    assert reference(case)[0]["gains"]==[(HALF,F(3,2)),(2,6)]
    yield case
    s,x,y = (1,4,16),(1,2,3),(1,2,9)
    case=(s,x,y,y,x,HALF,2,0)
    assert reference(case)[0]["status"]=="no_shared_q"
    yield case
    yield (s,x,y,x,x,1,1,0)
    yield (s,y,x,x,(5,1,2),HALF,2,0)
    yield ((1,),(2,),(1,),(1,),(1,),1,2,F(1,20))
    yield ((1,),(1,),(1,),(1,),(3,),HALF,1,0)
    yield ((1,4),(1,4),(2,8),(3,4),(6,8),1,1,0)
    yield ((1,4),(1,4),(2,8),(3,4),(6,8),F(1,4),4,0)


def cases():
    yield from special()
    rng=Random(28015)
    for i in range(72):
        n = 2+i%3
        s=tuple(sorted(rng.sample(range(1,10),n)))
        values=[sorted(rng.choices(range(1,15),k=n)) for _ in range(4)]
        if i%6==0:
            values[i%4].reverse()
        a,b=sorted(rng.choices([F(1,8),F(2,3),1,F(5,4),2,4,12],k=2))
        yield (s,*values,a,b,rng.choice((0,F(1,20),F(1,10),F(3,5))))


def compare(solver, cases_to_review):
    labels = Counter()
    for num,case in enumerate(cases_to_review):
        expected,(a,b,joint) = reference(case)
        actual = solver(*case)
        for k,v in expected.items():
            assert getattr(actual,k)==v,(num,case,k,v,getattr(actual,k))
        labels[actual.status]+=1
        s,lo,hi=case[0],case[5],case[6]
        limits=sorted({lo,hi} | {F(i)/F(j) for i in s for j in s if lo<=F(i)/F(j)<=hi})
        probes=limits+[F(u+v)/2 for u,v in zip(limits,limits[1:])]
        def covers(cell,q):
            return ((q>cell.left or q==cell.left and cell.include_left) and
                    (q<cell.right or q==cell.right and cell.include_right))
        for q in probes:
            owners=[cell for cell in actual.cells if covers(cell,q)]
            assert len(owners)==1,(num,q,owners)
            cell=owners[0]
            if num>=15 or any(actual.order):
                continue
            for name,ineq in zip(("a","b","common"),(a,b,joint)):
                gg,_=project(ineq,q,q)
                assert len(gg)<=1 and (gg[0] if gg else None)==getattr(cell,name),(num,case,cell,name,gg)
    return labels


def invalid(solver):
    bad = [(0,()),(0,(2,1)),(0,(1,1)),(0,(0,1)),(0,"12"),
           (1,(1,)),(2,(0,1)),(3,("NaN",1)),(4,(-1,4)),(5,3),(5,0),(6,0),
           (7,F(-1,100)),(7,1),(7,"inf")]
    for index,value in bad:
        args = list(EXAMPLE+(0,))
        args[index] = value
        try:
            solver(*args)
        except ValueError:
            continue
        raise AssertionError((index,value))
    return len(bad)


def rabbit(solver,profiles,extra):
    # The two waves retain the same side, study rank, block and strength.
    # Both sources use hundredths of a microvolt. No trace is regraded.
    peaks={}
    for path,label,column in ((profiles/"direction/n1.csv","a","_N1_uV_x100"),
                              (extra,"a","_N1_uV_x100"),
                              (profiles.parents[1]/"repeat/pairs.csv","b","_uV_x100")):
        with path.open(encoding="utf-8-sig",newline="") as stream:
            for r in DictReader(stream):
                for side in "RL":
                    key=label,int(r["rank"]),side,int(r["block"]),F(r["strength"])
                    assert key not in peaks
                    peaks[key]=int(r[side+column])
    s=tuple(map(F,("0.1","0.3","1","3","10")))
    queries=[]
    for rank in range(1,6):
        for side in "RL":
            waves=[tuple(peaks[w,rank,side,i,t] for t in s) for w in "ab" for i in (1,2)]
            assert all(z>0 for wave in waves for z in wave)
            queries.append((s,*waves,HALF,2,F(1,10)))
    counts=compare(solver,queries)
    assert counts=={"order":6,"no_shared_g":3,"free_only":1}
    assert reference(queries[6])[0]["gains"]==[
        (F(59751,62359),F(6281,6368)),(F(26001,25124),F(9361,7164))]
    assert [reference(q)[0]["status"] for q in queries]==[
        "order"]*6+["free_only"]+["no_shared_g"]*3
    print("PASS primary rabbit profiles by independent projection",dict(counts))


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--profiles",type=Path,default=HERE.parent)
    parser.add_argument("--coupled",type=Path,default=HERE)
    parser.add_argument("--rabbit",action="store_true",help="also compare ten primary profiles")
    parser.add_argument("--n1-extra",type=Path,default=HERE/"n1_10.csv")
    args=parser.parse_args()
    two_strengths()
    fixtures=list(cases())
    sys.path[:0]=[str(args.coupled.resolve()),str(args.profiles.resolve())]
    from pair import analyze
    labels=compare(analyze,fixtures)
    assert set(labels)=={"unit","free_only","no_shared_q","no_shared_g","single","order"}
    print("PASS reverse projection",dict(labels),"invalid inputs",invalid(analyze))
    if args.rabbit:
        rabbit(analyze,args.profiles.resolve(),args.n1_extra)


if __name__=="__main__":
    main()
