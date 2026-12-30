"""Test residual signs using fixed orderings of the five gains in each group."""
from math import lcm
from functools import lru_cache
from itertools import product
from fractions import Fraction as F
from cap import L,H,W

MASKS=tuple(range(32))
@lru_cache(None)
def comparable(a):
    return [b for b in MASKS if ((a&b)==a or (a&b)==b)]


def intersects(points):
    # Test if the convex hull has a point with both coordinates <= 0.
    # Any support with nonnegative coefficients suffices for separation.
    lower=None
    upper=None
    for a,p in points:
        if a<=0 and p<=0:return True
        if a>0 and p>0:continue
        if a<=0:
            if lower is None or -a*lower[1] > lower[0]*p:
                lower=-a,p
        if p<=0:
            if upper is None or a*upper[1] < upper[0]*(-p):
                upper=a,-p
        if lower and upper and lower[0]*upper[1]>=lower[1]*upper[0]:
            return True
    return False


def test(ch,controls,positive=True):
    base={i:pair for (name,i),pair in controls.items() if name=="Mdx"}
    scale=lcm(*(v.denominator for row in base.values() for v in row))
    starts={i:(int(a*scale),int(p*scale)) for i,(a,p) in base.items()}
    factor=5*W*scale
    cost={key:(int(a*factor//1),int(p*factor//1)) for key,(a,p) in ch.items()}
    @lru_cache(None)
    def sums(arm):
        out=[]
        for mask in MASKS:
            w=[(H if mask&(1<<k) else L)-W for k in range(5)]
            out.append(tuple(sum(weight*starts[i][z] for weight,i in zip(w,arm)) for z in (0,1)))
        return out
    def result(case):
        left,right=map(sums,case)
        dots={}
        anchors=[]
        for r,v in product(MASKS,repeat=2):
            i,j=r.bit_count(),v.bit_count()
            a=left[r][0]-right[v][0]+cost[i,j][0]
            p=right[v][1]-left[r][1]+cost[i,j][1]
            if positive:
                p=max(p,right[v][1]-left[31][1]+cost[5,j][1],
                      right[0][1]-left[r][1]+cost[i,0][1],
                      right[0][1]-left[31][1]+cost[5,0][1])
            dots[r,v]=(a,p)
            if 100*a+145*p<=0:anchors.append((r,v))
        if not anchors:return []
        if not intersects(dots.values()):return []
        return [(r,v) for r,v in anchors if intersects(dots[i,j] for i in comparable(r) for j in comparable(v))]
    return result
