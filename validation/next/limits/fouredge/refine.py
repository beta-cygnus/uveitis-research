"""Subdivide candidate edges of the reciprocal-gain polytope."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from cap import H,L,W
from nested import comparable,intersects


def mix(a,b,t):
    return tuple((1-t)*((a>>k)&1)+t*((b>>k)&1) for k in range(5))


def shape(ch,controls,arms,positive=True):
    r,v=arms
    gap=F(H-L,W)
    @lru_cache(None)
    def money(h,base,w):
        return sum((F(L-W,W)+gap*t)*controls["Mdx",rank][w] for rank,t in zip(base,h))/5
    def bounds(rh,vh):
        def cost(x,y):return ch(tuple(sorted(x)),tuple(sorted(y)))
        a=money(rh,r,0)-money(vh,v,0)+cost(rh,vh)[0]
        def peak(x,y):
            return money(y,v,1)-money(x,r,1)+cost(x,y)[1]
        if not positive:
            return a,peak(rh,vh)
        return a,max(peak(tuple(max(t,rc) for t in rh),tuple(min(t,vc) for t in vh))
                     for rc,vc in product(set(rh)|{1},set(vh)|{0}))
    return bounds


def check_case(ch,c,arms,anchor,positive=True,t=F(1,4)):
    fun=shape(ch,c,arms,positive)
    key=tuple(anchor)
    def point(other,fraction):
        return fun(*(mix(k,j,fraction) for k,j in zip(key,other)))
    base=point(key,0)
    others={i:point(i,1) for i in product(*(comparable(x) for x in key)) if i!=key}
    problem=[i for i,v in others.items() if intersects([base,v])]
    if not problem:
        return intersects([base,*others.values()]),0,[]
    fresh=[point(i,t) for i in problem]
    # Iteratively cutting fractions t of every possible edge to the given anchor.
    # All branches without the anchor use a subset of the old points and new points.
    # The remaining branch uses the anchor and none of the removed endpoints.
    surrogate=[v for i,v in others.items() if i not in problem]
    outside=intersects(list(others.values())+fresh)
    inside=intersects(surrogate+fresh+[base])
    return outside or inside,len(problem),(base,[(i,others[i],q) for i,q in zip(problem,fresh)],outside,inside)
