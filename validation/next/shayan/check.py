"""Independent corner, matching and recursive pair checks for limits.csv."""
import argparse
import csv
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from math import lcm
from pathlib import Path
from figure import HERE, AXES, check


def read(path):
    with path.open(newline="",encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def forced(weights, predicate):
    # Maximum number of matches that AVOID the event, via augmenting paths.
    n = len(weights)
    owner = [-1]*n
    def place(i,visited):
        for j,w in enumerate(weights[i]):
            if j not in visited and not predicate(w):
                visited.add(j)
                if owner[j]<0 or place(owner[j],visited):
                    owner[j] = i
                    return True
        return False
    return n-sum(place(i,set()) for i in range(n))


def bottleneck(weights):
    candidates = sorted({t for row in weights for t in row})
    lo,hi = 0,len(candidates)-1
    while lo<hi:
        mid = (lo+hi)//2
        if forced(weights,lambda w: w>candidates[mid]):
            lo = mid+1
        else:
            hi = mid
    return candidates[lo]


def mice(x,y):
    # For m nonpositive mouse differences select the most favorable 2m
    # markers of each type, then explicitly try pairs via recursion.
    @lru_cache(None)
    def pack(a,b):
        if not a:
            return True
        if sum(a)>sum(b) or a[-1]+a[0]>b[-2]+b[-1]:
            return False
        for i in range(len(a)-1):
            target = a[i]+a[-1]
            aa = a[:i]+a[i+1:-1]
            for j in range(len(b)-1):
                for k in range(j+1,len(b)):
                    if b[j]+b[k]>=target:
                        if pack(aa,b[:j]+b[j+1:k]+b[k+1:]):
                            return True
                        # Any larger k would leave a weaker set for the rest.
                        break
        return False
    return next(5-m for m in range(5,-1,-1)
                if pack(tuple(sorted(x)[:2*m]),tuple(sorted(y,reverse=True)[:2*m][::-1])))


def bounds(src,axis,week,pix,sign):
    h,l = AXES[axis["wave"],week][-2:]
    vals = []
    for i in range(1,11):
        y = int(src[f"y{i}"])
        corners = []
        for da,db,dy in product((pix,-pix), repeat=3):
            a,b = Q(axis["top_y"])+da,Q(axis["bottom_y"])+db
            corners.append(sign*((b-y-dy)*h+(y+dy-a)*l)/(b-a))
        vals.append((min(corners),max(corners)))
    return vals


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base",type=Path,default=HERE.parents[2])
    args = p.parse_args()
    local = {(r["bar"],int(r["week"]),r["wave"]):r for r in read(HERE/"marks.csv")}
    old = {(r["bar"],int(r["week"]),r["wave"][-1]):r
           for r in read(args.base/"errors/centres.csv") if r["wave"].startswith("DA_")}
    rows = read(HERE/"limits.csv")
    seen = set()
    for row in rows:
        bar,w,r = row["bar"],int(row["week"]),int(row["pixels"])
        seen.add((bar,w,r,row["a_convention"],row["reading"]))
        src = local if row["reading"]=="disk" else old
        def get(wave,sign):
            key = (bar,w,wave)
            return bounds(src[key],local[key],w,r,sign)
        ax = get("a",1 if row["a_convention"]=="magnitude" else -1)
        by = get("b",1)
        scale = lcm(*(t.denominator for iv in ax+by for t in iv))
        x,y = ([(int(a*scale),int(b*scale)) for a,b in series] for series in (ax,by))
        def confirm(key,result):
            check(Q(row[key])==result, (bar,w,key,result,row[key]))
        for name,left,right in (("down",x,y),("up",y,x)):
            vals = [[a[0]-b[1] for b in right] for a in left]
            confirm(name,forced(vals, lambda v:v>0))
            for threshold in (25,50):
                confirm(name+"_"+str(threshold),forced(vals,lambda v:v>=threshold*scale))
            confirm(name+"_max_floor",Q(100*max(0,bottleneck(vals))//scale,100))
            confirm(name+"_mouse",mice([z[0] for z in left],[z[1] for z in right]))
        opp = [[max(min(a[0],-b[1]),min(-a[1],b[0])) for b in y] for a in x]
        confirm("opposed",forced(opp,lambda v:v>0))
        confirm("opposed_margin_floor",Q(100*max(0,bottleneck(opp))//scale,100))
        abs_loss = [[max(0, a[0]-b[1], b[0]-a[1]) for b in y] for a in x]
        best = bottleneck(abs_loss)
        confirm("absolute_floor",Q(100*best//scale,100))
        z = sorted(Q(a+b,2) for a,b in x)
        v = sorted(Q(a+b,2) for a,b in y)
        delta = [b-a for a,b in zip(z,v)]
        room = Q(x[0][1]-x[0][0]+y[0][1]-y[0][0],4)
        shift = max(-room,min(room,-Q(max(delta)+min(delta),2)))
        observed = max(max(0,abs(t+shift)-room) for t in delta)
        confirm("absolute_witness_ceiling",Q(-(-100*observed//scale),100))
        confirm("absolute_exact",int(best==observed))
        if (bar,w,r,row["a_convention"])==("B",10,4,"magnitude"):
            check(forced(opp,lambda v:v>Q(49,10)*scale)==2, "Opposed signs at 4.9")
            shifted_x = sorted(a[1]+5*scale for a in x)
            shifted_y = sorted(b[0]-5*scale for b in y)
            check(all(a*b>0 for a,b in zip(shifted_x,shifted_y)), "5 uV witness")
        # With no bound on absolute references, one common baseline per
        # eye can absorb every illustrative gain-plus-offset sequence.
        for a,b in zip(z,v):
            A0 = B0 = 1000*scale
            B0 += A0
            g = 1+Q(b-a,B0-A0)
            u = a-(g-1)*A0
            check(g>0 and 0<A0+a<B0+b and g*B0+u==B0+b, "Unbounded fit")
    check(len(seen)==len(rows)==120,"Incomplete grid")
    print("PASS independent corners, assignments, opposite signs and two-eye partitions")


if __name__=="__main__":
    main()
