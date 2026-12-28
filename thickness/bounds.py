"""One-sided bounds from the anonymous markers in Shayan Figures 2, 3 and 4.

No original image is read by default. Joint bounds are intersection bounds
for sets within each ten-eye universe, with no imputation of missing marks.
"""
from itertools import product,combinations
from fractions import Fraction as Q
from functools import lru_cache
from math import ceil,inf
import argparse
from measure import HERE,AXES,read,write_text

SOURCE=HERE.parent/'mouse'
N=10
SERIES=('Reg-2.3','Vit_D-15')
T=read(HERE/'positions.csv')
F=read(SOURCE/'marks.csv')
ERG={8:(742.5,233,500),10:(1152,248,600),12:(1482.5,248.5,400)}
FUN={8:(951,62),10:(958,56.5),12:(958,56.5)}
MEANS={(int(x['week']),x['series']):(Q(x['fundus']),Q(x['oct_score']))
       for x in read(SOURCE/'means.csv')}


def positions(series,week,panel):
    source=T if panel==3 else F
    return sorted(int(r['y']) for r in source if r['series']==series and int(r['week'])==week
                  and (panel==3 or r['figure']==str(panel)))


def interval(week,y,r):
    _,top,base,high,low=AXES[week]
    values=[]
    for a,b,c in product((-r,r),repeat=3):
        y1=Q(top)+a
        y2=Q(base)+b
        values.append(high-Q(high-low)*(y+c-y1)/(y2-y1))
    return min(values),max(values)


def magnitude(x):
    a,b=x
    return (0 if a<=0<=b else min(abs(a),abs(b)),max(abs(a),abs(b)))


@lru_cache(None)
def thickness(series,week,r):
    raw=positions(series,week,3)
    assert len(raw)<=N
    return [interval(week,y,r) for y in raw]+[(-inf,inf)]*(N-len(raw))


@lru_cache(None)
def deficits(series,week,r):
    # Lower and upper bounds on baseline minus follow-up, positive means smaller response.
    z,span,width=ERG[week]
    lim=[]
    for y in positions(series,week,4):
        a=[(Q(y)-Q(z)+s*2*r)*width/(Q(span)+v*2*r) for s,v in product((-1,1),repeat=2)]
        lim.append((min(a),max(a)))
    assert len(lim)==N
    return lim


def positive(series,week):
    z,g=FUN[week]
    pts=[(z-y)/g for y in positions(series,week,2)]
    assert len(pts)==N and all(abs(v-round(v))<.04 for v in pts)
    return sum(round(v)>0 for v in pts)


def min_positive(mean):
    # Published 0–4 scale, allowing 0.05 below printed one-decimal mean.
    return max(0,ceil(N*(mean-Q(1,20))/4))


def bound(*nums):
    return max(0,sum(nums)-(len(nums)-1)*N)


def matching(A,B,accept):
    # Maximal number of disjoint pairs with a given property.
    edges=[[j for j,b in enumerate(B) if accept(a,b)] for a in A]
    rev={}
    def extend(i,seen):
        for j in edges[i]:
            if j in seen:continue
            seen.add(j)
            if j not in rev or extend(rev[j],seen):
                rev[j]=i
                return True
        return False
    for i in range(len(A)):extend(i,set())
    return len(rev)


def changes(A,B,kind,margin=0):
    if kind!='signed':
        A=list(map(magnitude,A))
        B=list(map(magnitude,B))
    if kind=='enter':
        yes=lambda a,b:a[0]>margin and b[1]<=margin
        can=lambda a,b:a[1]>margin and b[0]<=margin
    else:
        yes=lambda a,b:a[0]>b[1]+margin
        can=lambda a,b:a[1]>b[0]+margin
    return len(A)-matching(A,B,lambda a,b:not yes(a,b)),matching(A,B,can)


def snapshots():
    out=[]
    for name,r,w in product(SERIES,range(6),(8,10,12)):
        ti=thickness(name,w,r)
        fi=deficits(name,w,r)
        ng=positive(name,w)
        earlier=sum(a>0 for a,b in deficits(name,8,r))
        text,grade=(map(min_positive,MEANS[w,name]) if w!=10 else (None,None))
        for band in (0.5,1,2,3,4,5,6,8,10,15):
            close=sum(magnitude(x)[1]<=band for x in ti)
            possible=sum(magnitude(x)[0]<=band for x in ti)
            for d in (0,10,25,50,75,100):
                de=sum(a>d for a,b in fi)
                p=bound(close,de,ng)
                out.append(dict(series=name,week=w,radius=r,band_um=band,deficit_over_uv=d,
                                thickness_disks=len(positions(name,w,3)),close_min=close,
                                close_possible=possible,deficit_min=de,fundus_plot_min=ng,
                                fundus_text_min='' if text is None else text,
                                min_close_low=bound(close,de),min_plot_triple=p,
                                min_text_triple='' if text is None else bound(close,de,text),
                                min_plot_one_error=max(0,p-1),
                                min_plot_and_low8=bound(close,de,ng,earlier) if w!=8 else '',
                                min_text_and_low8=bound(close,de,text,earlier) if w==12 else '',
                                min_plot_and_oct_pos=bound(close,de,ng,grade) if grade is not None else ''))
    return out


def frontier():
    # If k near-baseline observations are fixed, even assigning the k smallest deficits
    # to them leaves one with at least the k-th smallest lower bound.
    out=[]
    for name,r,w in product(SERIES,range(6),(8,10,12)):
        ts=sorted(magnitude(x)[1] for x in thickness(name,w,r))
        fs=sorted(x[0] for x in deficits(name,w,r))
        f=positive(name,w)
        for i,h in enumerate(ts):
            if h==inf:continue
            k=i+1
            m=bound(k,f)
            g=bound(k,min_positive(MEANS[w,name][0])) if w!=10 else 0
            out.append(dict(series=name,week=w,radius=r,k=k,
                 thickness_abs_at_most_um=f'{ceil(h*1000)/1000:.3f}',
                 minimum_largest_deficit_uv=f'{int(fs[i]*1000//1)/1000:.3f}',
                 plot_positive_subset_uv='' if not m else f'{int(fs[m-1]*1000//1)/1000:.3f}',
                 text_positive_subset_uv='' if not g else f'{int(fs[g-1]*1000//1)/1000:.3f}'))
    return out


def transitions():
    out=[]
    for name,r,(w0,w1) in product(SERIES,range(6),combinations((8,10,12),2)):
        a,b=thickness(name,w0,r),thickness(name,w1,r)
        up=sum(x>0 for x,y in deficits(name,w0,r))
        down=sum(x>0 for x,y in deficits(name,w1,r))
        pos=positive(name,w1)
        for kind in ('signed','closer','enter'):
            for h in ((1,2,3,4,5,6,8) if kind=='enter' else (0,.5,1,2,3,5)):
                lo,hi=changes(a,b,kind,h)
                out.append(dict(series=name,start=w0,end=w1,radius=r,metric=kind,
                          margin_um=h,min=lo,max=hi,min_plot_and_low_end=bound(lo,pos,down),
                          min_plot_and_low_both=bound(lo,pos,up,down),
                          min_text_and_low_end=bound(lo,min_positive(MEANS[w1,name][0]),down)
                          if w1==12 else ''))
    return out


def run():
    return {f'{f.__name__}.csv':write_text(f()) for f in (snapshots,frontier,transitions)}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    w=p.parse_args().write
    for n,body in run().items():
        f=HERE/n
        if w:f.write_text(body,encoding='utf8',newline='\n')
        elif f.read_text(encoding='utf8')!=body:raise ValueError(n)
        print('Wrote' if w else 'Verified',n)
