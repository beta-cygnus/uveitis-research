"""Continuous log-input sensitivity via elimination on a finite chain.

Only the order changes at q=1 inside the stated interval for these four steps.
At shared endpoints the adjacent step length is zero, imposing exact ties.
"""
import sys
from pathlib import Path
from math import exp, log, log1p
from itertools import product
from collections import defaultdict
import argparse

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from joint import series, flags, wave
from shape import save, read

SLOPES=(0.5,1,2,4,8)
GAIN={'fixed':0.0,'ten':log(1.10),'free':None}
PCTS=(0,5,10,20)
STRENGTH=(0.1,0.3,1,3)
L=log(3)
EPS=1e-11


def terms(y,branch,peak,k):
    """Pairwise maximum directed log-rise permits any feasible interpolant.

    Coefficients of log q are just -k, 0, k. Collapse parallel lines.
    Return constraints a + b*log(q) - log(C) <= delta_visit*log(g).
    """
    order=[(i,v) for i in range(4) for v in ((1,0) if branch<0 else (0,1))]
    x=[log(STRENGTH[i]) for i,v in order]
    t=[v for i,v in order]
    r=[log(y[i+4*v]) for i,v in order]
    line={}
    for i in range(8):
        for j in range(8):
            if i==j:
                continue
            # Largest difference f_i - f_j in log space. Only portions
            # of the path with favorable slope contribute to that maximum.
            if i<j:
                a,b=min(j,max(peak,i)),j
            else:
                a,b=j,max(j,min(peak,i))
            v=t[i]-t[j]
            m=t[a]-t[b]
            h=r[i]-r[j]-k*(x[b]-x[a])
            key=v,m*k
            if key not in line or line[key]<h:
                line[key]=h
    return line


def eliminate(a,b,branch,tol,cap):
    # Each family gives bounds on z=log(g), or a condition independent of z.
    line=dict(a)
    for key,val in b.items():
        line[key]=max(line.get(key,-float('inf')),val)
    by_visit={i:[] for i in (-1,0,1)}
    for (i,m),h in line.items():
        by_visit[i].append((m,h-tol))
    if cap is not None:
        by_visit[1].append((0,-cap))
        by_visit[-1].append((0,-cap))
    constraints=by_visit[0]+[(u+w,v+z) for u,v in by_visit[1] for w,z in by_visit[-1]]
    lo,hi=(-L,0) if branch<0 else (0,L)
    for m,h in constraints:
        if not m:
            if h>EPS:
                return None
        elif m>0:
            hi=min(hi,-h/m)
        else:
            lo=max(lo,-h/m)
        if lo>hi+EPS:
            return None
    if lo>hi:
        lo=hi=(lo+hi)/2
    return lo,hi


def merge(parts):
    out=[]
    for a,b in sorted(x for x in parts if x):
        if not out or a>out[-1][1]+EPS:
            out.append((a,b))
        else:
            out[-1]=(out[-1][0],max(out[-1][1],b))
    return out


def project(inputs):
    animal,k,ya,yb=inputs
    orders=[]
    for sign in (-1,1):
        a=terms(ya,sign,7,k)
        for peak in range(8):
            orders.append((a,terms(yb,sign,peak,k),sign))
    output=[]
    for gain,pct in product(GAIN,PCTS):
        tol=log1p(pct/100)-log1p(-pct/100)
        pieces=merge(eliminate(a,b,sign,tol,GAIN[gain]) for a,b,sign in orders)
        h=dict(animal=animal,slope=k,gain=gain,pct=pct)
        if not pieces:
            output.append(dict(**h,part=0,q_low='',q_high=''))
        for idx,(lo,hi) in enumerate(pieces,1):
            output.append(dict(**h,part=idx,q_low=f'{exp(lo):.9f}',q_high=f'{exp(hi):.9f}'))
    return output


def jobs():
    return [(animal,k,wave(rows,0),wave(rows,1)) for animal,rows in series().items()
            if not flags(3,rows)[1] for k in SLOPES]


def validate(rows):
    cases=defaultdict(list)
    fits={(r['animal'],r['gain'],int(p)):int(r['fit'+str(p)])
          for r in read('joint.csv') if r['shift']=='either' for p in PCTS}
    for r in rows:
        a,k,g,p=(r[b] for b in ('animal','slope','gain','pct'))
        key=(a,k,g,p)
        parts=cases[key]
        if not r['part']:
            assert not parts and r['q_low']==r['q_high']==''
        else:
            assert fits[a,'fixed' if g=='fixed' else 'common',p]
            l,h=float(r['q_low']),float(r['q_high'])
            assert 1/3-1e-9 <= l <= h <= 3+1e-9
            assert r['part']==len(parts)+1 and (not parts or parts[-1][1]<l)
            parts.append((l,h))
    assert len(cases)==660
    for (a,k,g,p),parts in cases.items():
        for kk,gg,pp in ((8,g,p),(k,'free',p),(k,g,20)):
            relaxed=cases[a,kk,gg,pp]
            assert all(any(u<=l and h<=v for u,v in relaxed) for l,h in parts)
    return cases


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--write',action='store_true')
    args=ap.parse_args()
    rows=[r for case in jobs() for r in project(case)]
    cases=validate(rows)
    save('smooth/ranges.csv',rows,args.write)
    print('PASS 660 questions,',sum(bool(v) for v in cases.values()),'nonempty,',
          sum(len(v)>1 for v in cases.values()),'with separate intervals')


if __name__=='__main__':
    main()
