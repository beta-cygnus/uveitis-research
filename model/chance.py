"""Exact conditional distributions for a binary missed grade in each eye.

All finite probabilities in this module are chosen sensitivity settings.
Sampling tests are in simulate.py. The data contain no measured opacity.
"""
import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from math import fsum
from eyes import record, observed, marked, marks, READINGS, MICE, csvtext, check_or_write

STYLES = ('uniform', 'together', 'aligned', 'balanced')
BITS = ((0,0), (1,0), (0,1), (1,1))


def weight(x, style):
    if style == 'aligned':
        # Fourfold weight when both higher grades are on the same side.
        return 4 if (x[0]-x[1])*(x[2]-x[3])>0 else 1
    if style == 'balanced':
        return 2**(7-abs(x[0]-x[1])-abs(x[2]-x[3]))
    return 1


def ok(x, y, style):
    if style == 'uniform':
        return True
    return ((y[0]-x[0])*(y[1]-x[1])>=0 and
            (y[2]-x[2])*(y[3]-x[3])>=0)


@lru_cache(None)
def chain(z, style):
    if style not in STYLES:
        raise ValueError(style)
    verts=[tuple(observed(v,s,i==len(z)-1)) for i,(v,s) in enumerate(z)]
    # Completion weights include the current node and every future observation.
    suffix=[{} for _ in z]
    suffix[-1]={x:weight(x,style) for x in verts[-1]}
    for t in range(len(z)-2,-1,-1):
        for x in verts[t]:
            suffix[t][x]=weight(x,style)*sum(suffix[t+1][y] for y in verts[t+1] if ok(x,y,style))
    assert sum(suffix[0].values())>0
    return verts, suffix


def gate(x, cut):
    return int(x[0]>=cut)+2*int(x[1]>=cut)


def label(x,y,cut):
    # A valid mark's recorded rise vector must be its exact lost-offset vector.
    ds=(y[2]-x[2],y[3]-x[3])
    if any(d not in (0,1) or (d==1 and (x[i]<=y[i] or x[i]<cut)) for i,d in enumerate(ds)):
        return None
    return gate(x,cut),gate(y,cut),ds[0]+2*ds[1]


@lru_cache(None)
def profile(z, style, cut):
    """Path weights by event pattern and expected eye-level transition counts."""
    verts, suffix = chain(z,style)
    den = sum(suffix[0].values())
    stats=Counter()
    prefixes={x:{():weight(x,style)} for x in verts[0]}
    for x,c in suffix[0].items():
        stats['eligible']+=c*sum(j>=cut for j in x[:2])
    for t,(a,b) in enumerate(zip(z,z[1:])):
        out=defaultdict(Counter)
        for x,h in prefixes.items():
            old=sum(h.values())
            for y in verts[t+1]:
                if not ok(x,y,style) or not suffix[t+1][y]:
                    continue
                here=old*suffix[t+1][y]
                stats['eligible']+=here*sum(j>=cut for j in y[:2])
                for i in range(2):
                    down=x[i]>y[i]
                    ds=y[i+2]-x[i+2]
                    if down and ds>0:
                        stats['opposed']+=here
                    if ds==0 or (down and ds==1):
                        stats[(down,ds,x[i]>=cut,y[i]>=cut)]+=here
                sig=(label(x,y,cut),) if marked(a,b) else ()
                for hist,n in h.items():
                    out[y][hist+sig]+=n*weight(y,style)
        prefixes=out
    dist=Counter()
    for x,h in prefixes.items():
        dist.update(h)
    assert sum(dist.values())==den
    return ({k:v/den for k,v in dist.items()},{k:v/den for k,v in stats.items()})


def law(p,rho):
    """Joint weekly flags. Marginals p, Pearson correlation rho for 0 < p < 1."""
    h=(1-rho)*p*(1-p)
    return ((1-p)-h,h,h,p-h)


@lru_cache(None)
def wins(pattern):
    if pattern is None:
        return ()
    a,b,rise=pattern
    return tuple((i,j) for i,j in product(range(4),repeat=2)
                 if all(h-k==d for h,k,d in zip(BITS[a&i],BITS[b&j],BITS[rise])))


@lru_cache(None)
def emission(pattern,p,rho,alpha):
    pi=law(p,rho)
    early=[0.]*4
    end=[0.]*4
    for i,j in wins(pattern):
        cond=(1-alpha)*pi[j]+alpha*(i==j)
        early[i]+=cond
        end[j]+=pi[i]*cond
    return sum(end),early,end


def single(sig, pos, p, rho, alpha):
    if not sig:
        return (1.,),()
    q,a,b=emission(sig[0],p,rho,alpha)
    if len(sig)==1:
        return (1-q,q),(q,)
    # Only M4 and some alternative M3 readings have two marks.
    assert len(sig)==2 and pos[1]>pos[0]
    r,c,d=emission(sig[1],p,rho,alpha)
    # A repeated-flag Markov transition over g visits keeps weight alpha**g,
    # with the other component a fresh draw, independent of the first mark.
    same=alpha**(pos[1]-pos[0]-1)
    qr=same*sum(x*y for x,y in zip(b,c))+(1-same)*q*r
    return (1-q-r+qr,q+r-2*qr,qr),(q,r)


def convolve(x,y):
    z=[0.]*(len(x)+len(y)-1)
    for i,a in enumerate(x):
        for j,b in enumerate(y):
            z[i+j]+=a*b
    return z


def fixed(z, style, cut, p, rho, alpha):
    sigs,s=profile(z,style,cut)
    pos=marks(z)
    pmf=[0.]*(len(pos)+1)
    best=0.
    bestall=0.
    individual=[0.]*len(pos)
    for sig,w in sigs.items():
        values,probs=single(sig,pos,p,rho,alpha)
        best=max(best,sum(probs))
        bestall=max(bestall,values[-1])
        for j,val in enumerate(values):
            pmf[j]+=w*val
        for j,val in enumerate(probs):
            individual[j]+=w*val
    extra=Counter({'missed':s['eligible']*p, 'observed':s.get('opposed',0),
                   'eye_ties':0., 'new_eye':0., 'new_falls':0.})
    for key,v in s.items():
        if isinstance(key,str):
            continue
        down,ds,eligible0,eligible1=key
        both=eligible0*eligible1*(alpha*p+(1-alpha)*p*p)
        gone=eligible0*p-both
        incoming=eligible1*p-both
        if ds==0:
            extra['new_falls']+=v*gone
            if down:
                extra['new_eye']+=v*incoming
        elif down and ds==1:
            extra['eye_ties']+=v*gone
    return pmf,best,bestall,extra,individual


def scenario(style='together',cut=2,p=0.25,rho=0.,alpha=0.,reading=4):
    assert all(0<=v<=1 for v in (p,rho,alpha)) and reading in READINGS
    pmf=[1.]
    tally=Counter()
    best=0.
    bestall=1.
    indiv={}
    for m in MICE:
        z=record(m,reading)
        d,opt,jopt,c,pr=fixed(z,style,cut,p,rho,alpha)
        best+=opt
        bestall*=jopt
        tally.update(c)
        pmf=convolve(pmf,d)
        for i,val in zip(marks(z),pr):
            indiv[f'M{m}w{i}']=val
    mean=sum(i*w for i,w in enumerate(pmf))
    assert abs(sum(pmf)-1)<1e-9 and min(pmf)>-1e-9
    assert abs(mean-sum(indiv.values()))<1e-9 and mean<=best+1e-9 and pmf[-1]<=bestall+1e-9
    return dict(reading=reading,style=style,cut=cut,p=p,rho=rho,alpha=alpha,
                marked=len(pmf)-1,expected=mean,favorable_mean=best,p_none=pmf[0],
                p_all=pmf[-1],favorable_all=bestall,**tally,
                latent_eye=tally['observed']-tally['eye_ties']+tally['new_eye'],
                m4_week7=indiv['M4w7']),pmf,indiv


def rounded(row):
    return {k:('0' if abs(v)<1.e-18 else f'{v:.10g}') if isinstance(v,float) else v
            for k,v in row.items()}


def run():
    main,hist,tags,alternative=[],[],[],[]
    for style,cut,pi,rho,alpha in product(STYLES,range(1,5),range(21),(0.,0.8),(0.,0.8)):
        r,d,f=scenario(style,cut,pi/20.,rho,alpha)
        main.append(rounded(r))
        if pi in (0,1,2,5,10,15,20) and cut==2:
            key={k:r[k] for k in ('style','cut','p','rho','alpha')}
            hist.append(rounded(dict(**key,**{f'n{i}':v for i,v in enumerate(d)})))
            tags.append(rounded(dict(**key,**f)))
    for k,style,p in product(READINGS,STYLES,(.1,.25,.5)):
        alternative.append(rounded(scenario(style,2,p,reading=k)[0]))
    return {'chance.csv':csvtext(main),'distributions.csv':csvtext(hist),
            'intervals.csv':csvtext(tags),'alternatives.csv':csvtext(alternative)}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    check_or_write(run(),p.parse_args().write)
