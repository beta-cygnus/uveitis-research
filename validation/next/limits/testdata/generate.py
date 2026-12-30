"""Generate standalone exact dual endpoint fixtures. No calculator dependencies."""
import itertools
import json
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve().parent
ZERO,ONE = Q(0),Q(1)


def require(test, why):
    if not test:
        raise ValueError(why)


def plus(a,b,k=ONE):
    return tuple(i+k*j for i,j in zip(a,b))


def val(form,x,y):
    return form[0]*x+form[1]*y+form[2]


def meet(a,b):
    # Zero sets of affine forms in the two reciprocal gains.
    p,q,r = a
    d,e,f = b
    det = p*e-q*d
    if det:
        return (q*f-r*e)/det,(r*d-p*f)/det
    return None


def possible(forms):
    """Eliminate both variables from affine inequalities >=0 (strict if tagged)."""
    for _ in range(2):
        low = [(r,s) for r,s in forms if r[0]>0]
        high = [(r,s) for r,s in forms if r[0]<0]
        forms = [(r[1:],s) for r,s in forms if r[0]==0]
        for (p,strict_p),(q,strict_q) in itertools.product(low,high):
            r = tuple(p[i]/p[0]-q[i]/q[0] for i in range(1,len(p)))
            forms.append((r,strict_p or strict_q))
    return all(r[0]>0 if s else r[0]>=0 for r,s in forms)


def find(R,V,G,shared,physical):
    a,b,c,d = R
    e,f,g,h = V
    require(min(*R,*V)>0 and G>=1,"positive data and valid cap")
    # x = 1/gR, y = 1/gV. Each affine form is (x coefficient,y coefficient,constant).
    box = [(ONE,ZERO,-1/G),(-ONE,ZERO,G),(ZERO,ONE,-1/G),(ZERO,-ONE,G)]
    line = [(c-d,h-g,b-a-f+e)]
    if shared:
        line.append((ONE,-ONE,ZERO))
    gap = (-d,h,b-f)
    s = (ONE,ONE,ZERO)
    Cr,Cv = min(c,d),min(g,h)
    # Minimize a single linear fraction on each cell, including limits along edges.
    walls = box+line+[gap]
    if physical:
        walls += [plus(gap,s,-Cv),plus(gap,s,Cr)]
    best = None
    for l,r in itertools.combinations(walls,2):
        point = meet(l,r)
        if point is None:
            continue
        x,y = point
        if not all(val(w,x,y)>=0 for w in box) or any(val(w,x,y) for w in line):
            continue
        m = val(gap,x,y)
        U = abs(m)/(x+y)
        if physical:
            U = max(U,(m-y*Cv)/x,(-m-x*Cr)/y)
        if m>=0:
            uv = min(U,Cv) if physical else U
            ur = (y*uv-m)/x
        else:
            ur = min(U,Cr) if physical else U
            uv = (m+x*ur)/y
        require(max(abs(uv),abs(ur))==U,"offset")
        require(not physical or (uv<=Cv and ur<=Cr),"nonnegative")
        require(x*(c-ur)-a==y*(g-uv)-e and x*(d-ur)-b==y*(h-uv)-f,"change")
        candidate = (U,x,y,ur,uv)
        if best is None or candidate<best:
            best = candidate
    # Exact global certificate independent of candidate enumeration.
    # For U>0 a smaller bound exists iff all required offset inequalities
    # can be strict at this U, with the same closed gain and peak constraints.
    fixed = [(p,False) for p in box+line+[tuple(-i for i in w) for w in line]]
    require((best is not None)==possible(fixed),"feasibility")
    if best and best[0]>0:
        U = best[0]
        margins = [plus((U,U,ZERO),gap,i) for i in (-1,1)]
        if physical:
            margins += [plus((U,Cv,ZERO),gap,-1),plus((Cr,U,ZERO),gap)]
        require(not possible(fixed+[(row,True) for row in margins]),"not minimal")
    return best


def solve(R,V,G,shared):
    row = tuple(map(Q,R)),tuple(map(Q,V)),Q(G),shared
    return tuple(find(*row,k) for k in (False,True))


def cases():
    # A case creates one record for each mode.
    examples = [
        ("flat", "2 7 2 7", "2 7 2 7", "1"),
        ("fixed-common", "2 5 3 6", "8 12 9 13", "1"),
        ("fixed-miss", "2 5 3 6", "8 12 9 14", "1"),
        ("fixed-offset", "4 11 3 10", "5 13 8 16", "1"),
        ("signed-opposite", "13 10 12 8", "8 12 9 15", "1.5"),
        ("signed-both-negative", "11 3 10 4", "10 4 11 5","1.25"),
        ("signed-zero-sum", "12 10 12 10", "10 13 10 12", "1.25"),
        ("signed-opposite-cannot", "10 10 8 10", "12 12 15 13", "2"),
        ("final-R-flat", "7 10 8 8", "5 12 9 14", "1.25"),
        ("final-V-flat", "5 12 9 14","7 10 8 8","1.25"),
        ("both-final-flat", "6 11 9 9", "12 17 16 16", "1.2"),
        ("both-final-flat-impossible", "6 12 9 9", "12 17 16 16", "1.2"),
        ("all-peak-zero", "4 4 4 4", "4 4 6 6", "1.5"),
        ("pivot", "12 20 11 21", "15 23 15 25", "1.5"),
        ("pivot-clipped", "12 20 11 21", "15 23 15 25", "1.25"),
        ("touching", "4 5 4 5", "4 5 1 5", "2"),
        ("touching-outside", "4 5 4 5", "4 5 1 5", "1.999"),
        ("signed-corner", "12 10 12 10", "10 13 10 12", "1.249"),
        ("flat-offset-saturation", "100 110 5 15", "1 11 1 11", "1"),
        ("negative-b-saturation", "11 1 11 1", "110 100 15 5","1"),
        ("zero-after-correction", "3 13 1 11", "1 11 1 11", "1"),
        ("mobile-saturation", "17 6 20 5", "18 18 4 6", "1.6"),
        ("reversed-saturation", "18 18 4 6", "17 6 20 5", "1.6"),
        ("signed-weak-final", "10 18 2 10", "6 7 4 2", "1.6"),
        ("reversed-weak-final", "6 7 4 2", "10 18 2 10", "1.6"),
        ("large-baseline", "464 1414 434.7 1312.7", "464 1414 453.6 1420.7","1.1"),
        ("low-baseline", "132 276 102.7 174.7", "132 276 121.6 282.7", "1.2"),
        ("split-baseline", "363.17 700.15 328.57 606.05","328.49 630.18 290.75 607.88","1.15")
    ]
    for name,rs,vs,cap in examples:
        for shared in (False,True):
            R,V = rs.split(),vs.split()
            u,w = solve(R,V,cap,shared)
            require((u is None)==(w is None),"possible equality")
            item = dict(name=name+("-shared" if shared else "-distinct"),R=R,V=V,
                        G=cap,shared=shared,U=str(u[0]) if u else None)
            if w and w[0]!=u[0]:
                require(w[0]>u[0],"clipping")
                item["U_nonnegative"]=str(w[0])
            yield item


def main():
    rows = list(cases())
    require(len(rows)==len({d["name"] for d in rows}),"nonunique names")
    require(rows==json.loads((HERE/"cases.json").read_text(encoding="ascii")),"fixture mismatch")
    print("PASS",len(rows),"rows verified by rational witnesses and inequality elimination")


if __name__=="__main__":
    main()
