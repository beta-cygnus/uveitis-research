"""Does the same positive recording scale work at each Shayan visit?"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations,product
from pathlib import Path
import argparse
import sys

HERE=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument("--limits",type=Path,default=HERE.parent)
parser.add_argument("--write",action="store_true")
opt=parser.parse_args()
sys.path.insert(0,str(opt.limits.resolve()))
from contrast import WEEKS, points, need, save

CAPS=tuple(F(i,100) for i in (110,115,120))
VISITS=((8,12),WEEKS)


def fmt(v):
    return f"{float(v):.7f}"


def roots(lines):
    """Breakpoints of the minimum envelope, x between 0 and 1."""
    slopes={}
    for m,b in lines:
        slopes[m]=min(b,slopes.get(m,b))
    env=[]
    for m,b in sorted(slopes.items(),reverse=True):
        while env:
            a,d,start=env[-1]
            x=(b-d)/(a-m)
            if start is None or x>start:
                break
            env.pop()
        env.append((m,b,x if env else None))
    return [x for a,d,x in env[1:] if 0<x<1]


def lines(w,j,px,anchor):
    # x=q/(1+q), and each ordinate is (v−q*r)/(1+q).
    return tuple({(-(r+v),v) for r,v in points(w,j,px,anchor)})


def val(line,x):
    return line[0]*x+line[1]


@lru_cache(None)
def pieces(ws,j,px,anchor):
    blocks=[lines(w,j,px,anchor) for w in ws]
    cuts={F(0),F(1),F(1,2)}
    for group in blocks:
        cuts.update(roots(group))
        cuts.update(roots([(-a,-b) for a,b in group]))
    # Include switches between the controlling weeks and all zeros of the gap.
    ordered=sorted(cuts)
    for lo,hi in zip(ordered,ordered[1:]):
        mid=(lo+hi)/2
        bounds=[op(group,key=lambda p:val(p,mid)) for op in (min,max) for group in blocks]
        for (m,b),(n,d) in combinations(bounds,2):
            if m!=n and lo<(d-b)/(m-n)<hi:
                cuts.add((d-b)/(m-n))
    return blocks,tuple(sorted(cuts))


@lru_cache(None)
def interval(w,j,px,anchor,x):
    vals=[(1-x)*v-x*r for r,v in points(w,j,px,anchor)]
    return min(vals),max(vals)


def condition(ws,j,px,anchor,g):
    _,cuts=pieces(ws,j,px,anchor)
    low=1/(1+g*g)
    high=1-low
    nodes=sorted({low,high,*[x for x in cuts if low<=x<=high]})
    def bounds(x):
        l,u=zip(*(interval(w,j,px,anchor,x) for w in ws))
        return max(l),min(u)
    def gap(x):
        l,u=bounds(x)
        return l-u
    def width(x):
        return g*min(x,1-x)-max(x,1-x)/g
    # Independent midpoint checks on all affine pieces.
    gaps=[gap(x) for x in nodes]
    for a,b,ga,gb in zip(nodes,nodes[1:],gaps,gaps[1:]):
        need(ga*gb>=0 and 2*gap((a+b)/2)==ga+gb,"Missing breakpoint")
    fitting=[x for x,y in zip(nodes,gaps) if y<=0]
    qrange=("none","none")
    if fitting:
        need(all(y<=0 for x,y in zip(nodes,gaps) if fitting[0]<=x<=fitting[-1]),"Disjoint intervals")
        qrange=tuple(fmt(x/(1-x)) for x in (fitting[0],fitting[-1]))
    min_e=max(F(0),min(gaps)/2)
    d=min(max(F(0),y)/width(x) for x,y in zip(nodes,gaps) if width(x)>0)
    if fitting:
        d=F(0)
    lo,hi=bounds(F(1,2))
    need(lo>0,"Expected positive contrast")
    return ("yes" if lo<=hi else "no",*qrange,fmt(min_e),fmt(d),fmt(2*lo/(g-1)))


def uncapped():
    # Independent check using the week 8 / week 12 cross-products only.
    # r12 − r8 > 0 throughout, hence a ratio of differences attains
    # its maximum on the chart corners, one coordinate at a time.
    for j,expected in ((1,F(186061,466646)),(2,F(15253,37633))):
        (ra,va),(rb,vb)=[points(w,j,0,True)[0] for w in (8,12)]
        need(ra<rb and va>vb,"Nominal direction")
        a,b=[points(w,j,2,True) for w in (8,12)]
        need(max(r for r,v in a)<min(r for r,v in b),"Uncertain denominator")
        need(all(r<0<v for r,v in a),"Positive projection")
        q=max((vb-va)/(rb-ra) for (ra,va),(rb,vb) in product(a,b))
        need(q==expected,"Ratio limit")
        x=q/(1+q)
        lo,hi=zip(*(interval(w,j,2,True,x) for w in WEEKS))
        need(max(lo)==min(hi)>0,"Week 10 compatibility")
        print("Reading",j,"maximum q",q,"minimum strict G threshold",fmt(1/q))


def checks():
    rows=[("weeks","b_source","reading","pixels","G","fixed_common_possible",
           "overlap_q_low","overlap_q_high","net_error_floor_uv",
           "stable_ratio_imbalance_floor_uv","common_by_visit_imbalance_floor_uv")]
    for ws,anchor,j,px,g in product(VISITS,(True,False),(1,2),(0,2,4),CAPS):
        status=condition(ws,j,px,anchor,g)
        rows.append(("-".join(map(str,ws)),"paper" if anchor else "chart",j,px,fmt(g),*status))
        if anchor:
            need((status[1]!="none")== (px==4),"Printed stress")
            need((status[0]=="yes")== (px==4),"Common stress")
    save(HERE/"ratios.csv",rows,opt.write)
    print("PASS",len(rows)-1,"timing scenarios")


def changing_ratio_example(j,g=F("1.2")):
    # Fixed ratio q=G with both gains changing by visit.
    p={w:points(w,j,0,True)[0] for w in WEEKS}
    k={w:v-g*r for w,(r,v) in p.items()}
    xr,xv=min(k.values())/(g-1),max(k.values())/(g-1)
    out=[]
    for w,(r,v) in p.items():
        gv=1+(k[w]-(g-1)*xr)/(xv-xr)
        gr=gv/g
        need(1/g<=gr<=g and 1/g<=gv<=g,"Gain")
        need(min(xr,xv,xr+r,xv+v)>0,"Positive peaks")
        c=(xv+v)/gv-xv
        need(c==(xr+r)/gr-xr,"Common corrected change")
        out.append((j,w,*map(fmt,(xr,xv,r,v,gr,gv,c))))
    return out


if __name__=="__main__":
    uncapped()
    checks()
    ex=[("reading","week","reg_start","vit_start","r","v","reg_gain","vit_gain","common_change")]
    for j in (1,2):
        ex.extend(changing_ratio_example(j))
    save(HERE/"moving.csv",ex,opt.write)
    print("PASS six changing-gain witnesses")
