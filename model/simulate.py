"""Seeded forward checks for conditional scenarios. No fitted miss probabilities.

Sample split trajectories backward, using forward probabilities for the
recorded observations. Then run two binary concealment flags FORWARD in time.
This calculation never uses the compressed event signatures in chance.py.
"""
import argparse
from bisect import bisect_right
from math import sqrt
from random import Random
from itertools import accumulate
from eyes import MICE, record, observed, marks, csvtext, check_or_write
from chance import scenario

CASES=(
    ('together',2,.10,0.,0.,4),
    ('together',2,.25,0.,0.,4),
    ('together',2,.25,.8,.8,4),
    ('uniform',2,.25,0.,0.,4),
    ('aligned',2,.50,.8,0.,1),
    ('balanced',3,.25,0.,.8,7),
    ('uniform',2,0.,0.,0.,4),
    ('together',2,1.,0.,0.,4),
)
N=10000
METRICS=('expected','missed','eye_ties','new_falls','new_eye','observed','latent_eye','m4_week7','p_none')


def cdf(bag):
    values=tuple(bag)
    cum=tuple(accumulate(bag.values()))
    return values,cum


def backwards(z,style):
    allowed=[list(observed(v,s,k==11)) for k,(v,s) in enumerate(z)]
    def node(x):
        if style=='balanced':return 1 << (7-abs(x[0]-x[1])-abs(x[2]-x[3]))
        if style=='aligned' and ((x[0]>x[1] and x[2]>x[3]) or (x[0]<x[1] and x[2]<x[3])):
            return 4
        return 1
    def allow(a,b):
        return style=='uniform' or all(abs(a[h]+a[h+1]-b[h]-b[h+1])==
                   abs(a[h]-b[h])+abs(a[h+1]-b[h+1]) for h in (0,2))
    count={x:node(x) for x in allowed[0]}
    tables=[]
    for vs in allowed[1:]:
        next_n={}
        prev={}
        for y in vs:
            choices={x:w for x,w in count.items() if allow(x,y)}
            if choices:
                prev[y]=cdf(choices)
                next_n[y]=node(y)*sum(choices.values())
        tables.append(prev)
        count=next_n
    return [{None:cdf(count)}]+tables[::-1]


def simulate(case,n,seed):
    style,cut,p,rho,alpha,k=case
    rng=Random(seed)
    rand= rng.random
    idx=rng.randrange
    tables=[(backwards(record(m,k),style),set(marks(record(m,k)))) for m in MICE]
    sums=[0]*len(METRICS)
    sumsq=[0]*len(METRICS)
    hist=[0]*9
    for _ in range(n):
        strict=miss=tie=nf=new=obs=latent=m4=0
        for m,(maps,mark) in enumerate(tables,1):
            rev=[]
            x=None
            for mp in maps:
                states,c=mp[x]
                x=states[bisect_right(c,idx(c[-1]))]
                rev.append(x)
            for t,y in enumerate(reversed(rev)):
                if not t or rand()>=alpha:
                    f0=rand()<p
                    f1=f0 if rand()<rho else rand()<p
                curr=(y[2]+(y[0]>=cut and f0),y[3]+(y[1]>=cut and f1))
                miss+=curr[0]-y[2]+curr[1]-y[3]
                if t:
                    yes=t in mark and curr==old
                    for i in (0,1):
                        fall=y[i]<last[i]
                        rise=y[i+2]>last[i+2]
                        if y[i+2]<last[i+2] or (rise and not fall):yes=False
                        if fall and rise:
                            obs+=1
                            tie+=(curr[i]==old[i])
                        if fall and curr[i]>old[i]:
                            latent+=1
                            new+=not rise
                        nf+=curr[i]<old[i] and y[i+2]>=last[i+2]
                    if yes:
                        strict+=1
                        if m==4 and t==7:m4=1
                last=y
                old=curr
        assert latent==obs-tie+new
        hist[strict]+=1
        for j,num in enumerate((strict,miss,tie,nf,new,obs,latent,m4,int(strict==0))):
            sums[j]+=num
            sumsq[j]+=num*num
    result=scenario(*case)[0]
    out=[]
    for i,name in enumerate(METRICS):
        exact=result[name]
        mean=sums[i]/n
        se=sqrt(max(0.,(sumsq[i]/n-mean**2)/(n-1)))
        if abs(mean-exact)>5*se+5/n:
            raise AssertionError((case,name,mean,exact,se))
        out.append(dict(style=style,cut=cut,p=p,rho=rho,alpha=alpha,reading=k,
                        worlds=n,seed=seed,metric=name,mean=f'{mean:.6f}',
                        mc_se=f'{se:.7f}',exact=f'{exact:.9g}'))
    return out


def run(i):
    return simulate(CASES[i],N,982401+37*i)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    p.add_argument('--case',type=int,choices=range(len(CASES)))
    args=p.parse_args()
    if args.case is not None:
        if args.write:p.error('write all cases together')
        import csv,io
        from eyes import BASE
        rows=list(csv.DictReader(io.StringIO((BASE/'mc.csv').read_text(encoding='utf8'))))
        off=args.case*len(METRICS)
        if csvtext(rows[off:off+len(METRICS)])!=csvtext(run(args.case)):
            raise ValueError('Monte Carlo mismatch')
        print('Verified scenario',args.case)
    else:
        check_or_write({'mc.csv':csvtext([r for i in range(len(CASES)) for r in run(i)])},args.write)


if __name__=='__main__':main()
