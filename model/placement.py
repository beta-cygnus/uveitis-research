"""Distribution with an exact, common budget of missed one-grade observations.

For each full split, draw a uniform subset of K eligible eye-visits without
replacement. Its denominator depends on that split. Integrate after, rather
than before, dividing by the appropriate binomial coefficient.
"""
import argparse
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import product
from math import comb,fsum
from eyes import record,marks,MICE,check_or_write,csvtext
from chance import STYLES,weight,ok,chain,BITS

POLICIES=('any','high','fall','cross')
KMAX=12


def eligible(x,y,policy):
    if policy=='any':return 3
    if policy=='high':return (x[0]>=2)+2*(x[1]>=2)
    if y is None:return 0
    if policy=='fall':return (x[0]>=2 and x[0]>y[0])+2*(x[1]>=2 and x[1]>y[1])
    if policy=='cross':return (x[0]>=2>y[0])+2*(x[1]>=2>y[1])
    raise ValueError(policy)


def prepare(x,y,a):
    ds=(y[2]-x[2],y[3]-x[3])
    if any(d not in (0,1) or (d==1 and (x[i]<=y[i] or BITS[a][i]==0)) for i,d in enumerate(ds)):
        return None
    return (a,ds)


@lru_cache(None)
def local(first,b):
    # Coefficient j counts successful assignments using j of the local slots.
    if first is None:return ()
    a,ds=first
    r=a.bit_count()+b.bit_count()
    opts=[0]*(r+1)
    for i,j in product(range(4),repeat=2):
        if i & ~a or j & ~b:continue
        if all(q-v==h for q,v,h in zip(BITS[i],BITS[j],ds)):
            opts[i.bit_count()+j.bit_count()]+=1
    return tuple(opts) if any(opts) else ()


@lru_cache(None)
def placements(z,style,policy):
    """Total number of eligible slots D and event-window coefficients per path."""
    ids=marks(z)
    assert all(b-a>1 for a,b in zip(ids,ids[1:]))
    verts,suffix=chain(z,style)
    dp={x:{(0,(),None):weight(x,style)} for x in verts[0] if suffix[0][x]}
    for t in range(1,len(z)+1):
        out=defaultdict(Counter)
        for x,hist in dp.items():
            for y in (verts[t] if t<len(z) else (None,)):
                if y and (not ok(x,y,style) or not suffix[t][y]):continue
                a=eligible(x,y,policy)
                d=a.bit_count()
                inc=weight(y,style) if y else 1
                pend=prepare(x,y,a) if t in ids else None
                for (n,done,prev),v in hist.items():
                    new=done+(local(prev,a),) if t-1 in ids else done
                    out[y][n+d,new,pend]+=inc*v
        dp=out
    ans={(n,done):w for (n,done,last),w in dp[None].items()}
    assert sum(ans.values())==sum(suffix[0].values()) and all(len(win)==len(ids) for n,win in ans)
    return ans


def multiply(a,b,max_k):
    result=Counter()
    for (n,j,t),v in a.items():
        for (d,k,s),u in b.items():
            if j+k<=max_k:result[n+d,j+k,t+s]+=v*u
    return result


@lru_cache(None)
def selections(d,patterns,kmax):
    """Marked windows have disjoint slots. Remaining slots are exchangeable."""
    unused=d
    counts={(0,0,0):1}
    for pattern in patterns:
        if not pattern:continue
        size=len(pattern)-1
        unused-=size
        ex={}
        for j,h in enumerate(pattern):
            if h:ex[size,j,1]=h
            if h<comb(size,j):ex[size,j,0]=comb(size,j)-h
        counts=multiply(counts,ex,kmax)
    assert unused>=0
    rest={(unused,j,0):comb(unused,j) for j in range(min(kmax,unused)+1)}
    return multiply(counts,rest,kmax)


def table(style,policy,kmax=KMAX):
    total={(0,0,0):1}
    for m in MICE:
        bins=Counter()
        for (d,patterns),w in placements(record(m),style,policy).items():
            for key,n in selections(d,patterns,kmax).items():
                bins[key]+=w*n
        total=multiply(total,bins,kmax)
    path_count={d:v for (d,k,n),v in total.items() if k==0 and n==0}
    norm=sum(path_count.values())
    assert norm>0
    out=[]
    for k in range(kmax+1):
        valid=sum(v for d,v in path_count.items() if d>=k)
        if not valid:continue
        terms=defaultdict(list)
        for d,w in path_count.items():
            if d<k:continue
            a=[total.get((d,k,n),0) for n in range(8)]
            assert sum(a)==w*comb(d,k)
            for n,t in enumerate(a):
                terms[n].append(t/(comb(d,k)*valid))
        pmf=[fsum(terms[n]) for n in range(8)]
        assert abs(sum(pmf)-1)<1e-12
        out.append(dict(style=style,placement=policy,misses=k,eligible_min=min(path_count),
                        eligible_max=max(path_count),eligible_mean=sum(d*v for d,v in path_count.items())/norm,
                        valid_weight=valid/norm,mean=sum(j*w for j,w in enumerate(pmf)),
                        **{f'prob_{i}':pmf[i] for i in range(8)}))
    return out


def run():
    records=[]
    for style,policy in product(STYLES,POLICIES):
        for row in table(style,policy):
            records.append({k:f'{v:.10g}' if isinstance(v,float) else v for k,v in row.items()})
    return {'placement.csv':csvtext(records)}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    check_or_write(run(),p.parse_args().write)
