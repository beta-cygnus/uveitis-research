"""Conditional bounds for dark-adapted changes from reference. No eye keys inferred."""
import argparse
import csv
import io
from bisect import bisect_left
from fractions import Fraction as Q
from itertools import product
from math import lcm
from pathlib import Path

from figure import AXES, HERE, check

ROOT = HERE.parents[2]


def read(file):
    with file.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def data(root):
    old = {(r["wave"][-1],r["bar"],int(r["week"])): r
           for r in read(root/"errors/centres.csv") if r["wave"] in ("DA_a","DA_b")}
    out = {}
    for row in read(HERE/"marks.csv"):
        wave,bar,w = row["wave"],row["bar"],int(row["week"])
        key = (wave,bar,w)
        top,bot = Q(row["top_y"]),Q(row["bottom_y"])
        _,_,_,high,low = AXES[wave,w]
        slope = (high-low)/(bot-top)
        def convert(y):
            return high-slope*(y-top)
        rows = [tuple(int(src[f"y{i}"]) for i in range(1,11)) for src in (row,old[key])]
        check(all(top+8<y<bot-8 for ys in rows for y in ys),"Outside calibration")
        check(max(abs(a-b) for a,b in zip(*rows))<=2, "Readings differ")
        cap = (Q(old[key]["top"])+Q(old[key]["bottom"]))/2
        out[key] = (slope,convert(cap),*[tuple(map(convert,ys)) for ys in rows])
    check(set(out)==set(product("ab","AB",(8,10,12))), "Missing data")
    return out


def ranks(x,y,h):
    """Separate exact minima of k-th largest x-y for each k. Inputs ascending."""
    return tuple(max(a-b for a,b in zip(x,y[j:]))-h for j in range(len(x)))


def paired_sums(v):
    if not v:
        yield ()
    for i in range(1,len(v)):
        for rest in paired_sums(v[1:i]+v[i+1:]):
            yield tuple(sorted((v[0]+v[i],*rest)))


def can_dominate(xx,yy,slack):
    # Is any sorted Y-sum vector at least X minus slack in every coordinate?
    # For each coordinate precompute suffix masks of qualifying Y vectors.
    masks = []
    for j in range(len(yy[0])):
        column = sorted((y[j],i) for i,y in enumerate(yy))
        suffix = [0]*(len(yy)+1)
        for k in range(len(yy)-1,-1,-1):
            suffix[k] = suffix[k+1] | (1<<column[k][1])
        masks.append(([a for a,_ in column],suffix))
    for x in xx:
        allowed = (1<<len(yy))-1
        for a,(col,suffix) in zip(x,masks):
            allowed &= suffix[bisect_left(col,a-slack)]
            if not allowed:
                break
        if allowed:
            return True
    return False


def mouse_min(x,y,h):
    """Minimum count of positive bilateral averages of x-y over all pairings."""
    n = len(x)//2
    for m in range(n,0,-1):
        a,b = x[:2*m],y[-2*m:]
        if sum(a) > sum(b)+2*m*h:
            continue
        if can_dominate(paired_sums(a),list(paired_sums(b)),2*h):
            return n-m
    return n


def opposed(x,y,hx,hy):
    # Minimum number of strictly opposite changes. Positive and negative
    # margins can each lose an additional d per plotted change.
    best = 0
    margin = 0
    for u,v,a,b in ((x,y,hx,hy),(y,x,hy,hx)):
        best = max(best, sum(t>a for t in u)+sum(t< -b for t in v)-len(x))
        margin = max(margin,max(min(i-a,-j-b) for i,j in zip(u,v)))
    return best,margin


def scaled(data,bar,week,reading,sign):
    sx,cx,*xx = data["a",bar,week]
    sy,cy,*yy = data["b",bar,week]
    x,y = sorted(sign*z for z in xx[reading]),sorted(yy[reading])
    cap = cy-sign*cx
    scale = lcm(*(t.denominator for t in (*x,*y,sx,sy,cap)))
    return (scale,tuple(int(t*scale) for t in x),tuple(int(t*scale) for t in y),
            int(scale*sx),int(scale*sy),int(scale*cap))


def outcome(d,bar,w,reading,sign,r):
    den,x,y,sx,sy,cap = scaled(d,bar,w,reading,sign)
    hx,hy = 2*r*sx,2*r*sy
    h = hx+hy
    avg = Q(sum(y)-sum(x),len(x))
    floor = lambda n: (100*n//den)/100
    ceil = lambda n: -floor(-n)
    row = dict(bar=bar,week=w,reading=("disk","earlier")[reading],
               a_convention="magnitude" if sign==1 else "signed",pixels=r,
               mean_low=floor(avg-h), mean_high=ceil(avg+h),
               cap_mean_low=floor(cap-h),cap_mean_high=ceil(cap+h))
    for name,u,v in (("down",x,y),("up",y,x)):
        limits = ranks(u,v,h)
        row[name] = sum(t>0 for t in limits)
        for threshold in (25,50):
            row[f"{name}_{threshold}"] = sum(t>=threshold*den for t in limits)
        row[name+"_max_floor"] = floor(max(0,limits[0]))
        row[name+"_mouse"] = mouse_min(u,v,h)
    # Nominal sorted assignment. Tick translations move all differences
    # together by up to h/2, marker shifts can remove another h/2 separately.
    z = [b-a for a,b in zip(x,y)]
    lower = max(0,max(map(abs,z))-h)
    witness = max(lower,Q(max(z)-min(z)-h,2))
    row["absolute_floor"] = floor(lower)
    row["absolute_witness_ceiling"] = ceil(witness)
    row["absolute_exact"] = int(lower==witness)
    if r==2:
        check(witness==lower, "Main minimax not attained")
    count,margin = opposed(x,y,hx,hy)
    row["opposed"] = count
    row["opposed_margin_floor"] = floor(margin)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base",type=Path,default=ROOT)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    d = data(args.base)
    rows = [outcome(d,*key) for key in product("AB",(8,10,12),(0,1),(1,-1),range(5))]
    text = io.StringIO(newline="")
    writer = csv.DictWriter(text,fieldnames=list(rows[0]),lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    target = HERE/"limits.csv"
    if args.write:
        target.write_text(text.getvalue(),encoding="ascii",newline="\n")
    check(text.getvalue()==target.read_text(encoding="ascii"), "Stored results differ")
    print("PASS 120 change bounds, two readings, both signs, all 12 dark-wave bars")


if __name__=="__main__":
    main()
