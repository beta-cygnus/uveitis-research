"""Chart support for an arbitrary sorted pattern of gains including a fractional gain."""
from fractions import Fraction as F
from math import lcm
from itertools import product
from functools import lru_cache
from statistics import mean

from cap import PIX,E,W,L,H,weighted,grid,paired


def chart(data,second,gammas=(0,6,20,40),radius=F("0.05"),offset=20):
    m,bars,printed=data
    gap=F(H-L,W)
    @lru_cache(None)
    def region(w,wave,j):
        key=w,wave,"AB"[j]
        sign=(1-2*j)*(1 if wave=="a" else -1)
        src=(bars if second else m)[key]
        limit=sign*grid(bars[key]["bottom" if sign>0 else "top"])+E*PIX
        return paired(src,sign),limit
    @lru_cache(None)
    def average(h):
        return F(L,W)+gap*F(sum(h),5)
    @lru_cache(None)
    def obj(w,wave,j,h,g=0):
        if wave=="a":
            weights=[(F(L,W)+gap*x)/5 for x in h]
        else:
            weights=[(x-F(sum(h),5)+F(g,100))/5 for x in h]
        den=lcm(*(x.denominator for x in weights))
        ints=tuple(sorted(int(x*den) for x in weights))
        return weighted(*region(w,wave,j),ints,den)
    def ticks(w,wave):
        z=m[w,wave,"A"]
        t,u=F(z["top_y"]),F(z["bottom_y"])
        for a,b in product((-E,E),repeat=2):
            yield t+a, F(200 if wave=="a" else 500)/(u+b-t-a)
    def chart_a(w,r,v):
        signed=average(r)-average(v)
        hi=100 if w==8 else 50
        total=obj(w,"a",0,r)+obj(w,"a",1,v)
        return min(signed*hi-s*(total-signed*t) for t,s in ticks(w,"a"))
    def chart_b(r,v):
        def upper(gr,gv):
            ar,av=F(gr,100)*gap,F(gv,100)*gap
            center=obj(8,"b",0,r,gr)+obj(8,"b",1,v,gv)
            mu,mv=printed[8]
            base=(average(r)-ar)*(mu+radius)-(average(v)-av)*(mv-radius)
            return base+max(gap*scale*center+(ar-av)*(200+scale*top) for top,scale in ticks(8,"b"))
        return min(upper(gr,gv) for gr,gv in product(gammas,repeat=2))
    @lru_cache(None)
    def costs(r,v):
        return chart_a(12,r,v)-offset*(average(r)+average(v)),chart_a(8,r,v)-chart_b(r,v)
    return costs


def unit(k):
    return (0,)*(5-k)+(1,)*k
