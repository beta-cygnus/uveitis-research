"""Upper supports on five mouse means using only the relevant one-sided SEM cap."""
from fractions import Fraction as F
from math import isqrt
from functools import lru_cache

PIX=20
STEP=10**5
PREC=10**5
L=400
H=529
W=460
E=4


def pairs(values):
    if not values:
        yield ()
    else:
        for j in range(1,len(values)):
            v=values[0]+values[j]
            if v%2:raise ArithmeticError("Pixel precision")
            for tail in pairs(values[1:j]+values[j+1:]):
                yield (v//2,)+tail


def grid(value):
    scaled=F(value)*PIX
    if scaled.denominator!=1:raise ArithmeticError("Pixel precision")
    return int(scaled)


def paired(raw,sign):
    values=sorted(sign*grid(raw["y"+str(i)]) for i in range(1,11))
    return sorted(set(tuple(sorted(x)) for x in pairs(values)))


def dot(a,b):
    return sum(x*y for x,y in zip(a,b))


def support(points, cap, k, low, high, unit, loops=20):
    """Maximize a sorted weighted sum over a relaxed set, rounding upward."""
    weights=(low,)*(5-k)+(high,)*k
    return weighted(points,cap,weights,unit,loops)


def weighted(points,cap,weights,unit,loops=20):
    init=tuple(E*PIX if w>=0 else -E*PIX for w in weights)
    sign=tuple(1 if w>=0 else -1 for w in weights)
    loss=tuple(abs(w) for w in weights)
    budget=2*E*PIX
    scale=unit*PIX
    base=dot(init,weights)
    top=None
    def key(row):return dot(row,weights)+base
    for values in sorted(points,key=key,reverse=True):
        start=key(values)
        bound=-((-start*PREC)//scale)
        if top is not None and bound<=top:break
        pref=tuple(x+y for x,y in zip(values,init))
        v=tuple(x*STEP for x in pref)
        possible=True
        for _ in range(loops):
            total=sum(v)
            delta=tuple(5*x-total for x in v)
            # A rational tangent underestimates the SEM at every point.
            d=isqrt(20*dot(delta,delta))+1
            gradient=tuple(d+5*x for x in delta)
            over=dot(pref,gradient)-5*d*cap
            if over<=0:break
            dirs=[(i,s*q) for i,(s,q) in enumerate(zip(sign,gradient)) if s*q>0]
            # Compare the exact ratios of objective loss to cap reduction.
            for n in range(1,len(dirs)):
                j=n
                while j:
                    i,a=dirs[j-1]
                    l,b=dirs[j]
                    if loss[i]*b<=loss[l]*a:break
                    dirs[j-1],dirs[j]=dirs[j],dirs[j-1]
                    j-=1
            step=[x*STEP for x in pref]
            score=start
            for i,slope in dirs:
                if over<=budget*slope:
                    num=score*slope-loss[i]*over
                    bound=min(bound,-((-num*PREC)//(scale*slope)))
                    step[i]-=sign[i]*((over*STEP)//slope)
                    over=0
                    break
                over-=budget*slope
                step[i]-=sign[i]*budget*STEP
                score-=loss[i]*budget
            if over>0:
                possible=False
                break
            if top is not None and bound<=top:break
            v=tuple((a+b)//2 for a,b in zip(v,step))
        if possible and (top is None or bound>top):
            top=bound
    if top is None:raise ArithmeticError("No upper support")
    return F(top,PREC)


def envelope(data,second,w,wave,j):
    marks,bars,_=data
    key=w,wave,"AB"[j]
    sign=(1-2*j)*(1 if wave=="a" else -1)
    raw=(bars if second else marks)[key]
    cap=sign*grid(bars[key]["bottom" if sign>0 else "top"])+E*PIX
    points=paired(raw,sign)
    @lru_cache(None)
    def upper(k,gamma=0):
        if wave=="a":
            return support(points,cap,k,L,H,5*W)
        # gamma represents ten times the multiplier on the raw mean.
        return support(points,cap,k,gamma-2*k,gamma+10-2*k,50)
    return upper
