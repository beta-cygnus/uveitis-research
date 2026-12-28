"""Zhao 2016, control series. Offline conservative count bounds, no inferred links."""
import csv
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations_with_replacement, product
from math import ceil, isqrt
from pathlib import Path


# Original embedded images. Each pair (value, y) defines a tick. Mean and upper
# cap y use the original JPEG pixel rows from the top starting at zero.
EARLY = ((0,257),(2,84),130,108)
LATE = ((0,624),(F(3,2),447),496,480)
OCT = ((0,339),(4,106),158,120)
ONL = ((0,893),(50,722),822,812)
# B1, B2 and B4 show the same control series on different scales. D1 is separate.
ERG = {
    "B1": ((10,1011),(40,798),914,886,990,960),
    "B2": ((10,1011),(40,798),915,887,991,962),
    "B4": ((10,1011),(30,789),859,815,979,933),
    "D1": ((30,2074),(80,1801),1966,1927,2053,2016),
}


def ends(x, e):
    return x-e,x+e


@lru_cache(None)
def read(panel, e):
    """Conservative marginal intervals by varying each anchor independently."""
    (a,y),(b,z),m,c = panel
    centers, spreads = [], []
    for i,j,h,t in product(*(ends(x,e) for x in (y,z,m,c))):
        unit = F(b-a,i-j)
        centers.append(a + (i-h)*unit)
        spreads.append(max(F(0),(h-t)*unit))
    return min(centers),max(centers),min(spreads),max(spreads)


def positive(n, mean, sd):
    """Given lower mean and upper population SD, bound number of positive values."""
    return 0 if mean<=0 else ceil(F(n*mean**2,mean**2+sd**2))


def falling(which, n, e, factor=F(1)):
    """Count factor*A10 > A40. Use common affine axis, cancel positive slope."""
    (a,y),(b,z),m,c,r,k = ERG[which]
    def gap(i,j):
        origin = i + F(a*(i-j),b-a)
        return factor*(origin-m-e) - (origin-r+e)
    low = min(gap(i,j) for i,j in product(ends(y,e),ends(z,e)))
    high_sd = factor*(m-c+2*e) + (r-k+2*e)
    return positive(n,low,high_sd)


def anterior(e):
    lo,_,_,s = read(EARLY,e)
    _,hi,_,t = read(LATE,e)
    return positive(16,lo-hi,s+t)


def common_axis(mean,variance,e):
    """Can mean and upper cap share a single calibration with the ticks?

    Each score x at row y requires y-e+b*x <= intercept <= y+e+b*x
    for one positive pixels-per-point slope b. Eliminate the intercept by
    comparing every lower endpoint to every upper. Enclose irrational SDs.
    """
    scale = 10**8
    r = isqrt(int(variance*scale**2))
    sl = F(r,scale)
    sh = sl if sl*sl == variance else F(r+1,scale)
    (a,y),(b,z),m,c = OCT
    anchors = ((a,a,y),(b,b,z),(mean,mean,m),(mean+sl,mean+sh,c))
    def feasible(inner):
        low,high = F(0),F(y-z+2*e,b-a)
        for (xl,xh,i),(wl,wh,j) in product(anchors,repeat=2):
            d = xh-wl if inner else xl-wh
            gap = j-i+2*e
            if d>0:
                high = min(high,F(gap,d))
            elif d<0:
                low = max(low,F(gap,d))
            elif gap<0:
                return False
        return high>0 and low<=high
    outer = feasible(False)
    if outer != feasible(True):
        raise ArithmeticError("Refine SD enclosure before classifying")
    return outer


@lru_cache(None)
def oct_counts(e, shared=False):
    """Bounds on scores >1. For integers, enumerate compatible counts >=2,3,4."""
    lo,hi,s,t = read(OCT,e)
    from_mean = max(0,ceil(12*(lo-1)/3))
    from_sd = max(from_mean,positive(12,lo-1,t))
    possible = set()
    for scores in combinations_with_replacement(range(5),12):
        mean = F(sum(scores),12)
        if not lo<=mean<=hi:
            continue
        ss = sum(x*x for x in scores)-12*mean*mean
        if any(s*s <= ss/d <= t*t and (not shared or common_axis(mean,ss/d,e))
               for d in (11,12)):
            possible.add(tuple(sum(x>=g for x in scores) for g in (2,3,4)))
    assert all(u>=from_sd for u,_,_ in possible)
    return from_mean,from_sd,possible


def lower_overlap(k,l,universe=16,lost=0):
    """At most lost first-set members may be unusable, e.g. unverified pairs."""
    return max(0,k+l-universe-lost)


def onl_upper(k,e):
    """Round upper bound upward to one decimal, with exact rational comparisons."""
    if k==0:
        return ""
    _,m,_,s = read(ONL,e)
    v = s*s*F(16-k,k)
    # k is a lower bound on the size of the subset of 16.
    x = int(10*m)+isqrt(int(100*v))
    while F(x,10)<m or (F(x,10)-m)**2<v:
        x+=1
    return f"{x//10}.{x%10}"


def rows():
    for e in (1,2,3,5):
        mean,quality,h = oct_counts(e)
        _,_,coherent = oct_counts(e,shared=True)
        assert coherent and coherent <= h
        nonblocked = min(u-w for u,_,w in coherent)
        for n in (16,12,6):
            drops = falling("B1",n,e)
            joint = lower_overlap(drops,quality)
            low = min(u for u,_,_ in h)
            unblocked = min(u-w for u,_,w in h)
            over20 = falling("B1",n,e,F(4,5))
            yield dict(px=e,erg_units=n,B1=drops,B2=falling("B2",n,e),B4=falling("B4",n,e),
                       D1=falling("D1",n,e),B1_over20=over20,
                       low_mean=mean,low_sd=quality,
                       low_integer=low,very_low_integer=min(v for _,v,_ in h),
                       blocked_min=min(w for _,_,w in h),blocked_max=max(w for _,_,w in h),
                       joint_mean=lower_overlap(drops,mean),joint_sd=joint,
                       joint_lost1=lower_overlap(drops,quality,lost=1),
                       joint_lost2=lower_overlap(drops,quality,lost=2),
                       joint_integer=lower_overlap(drops,low),
                       joint_unblocked_integer=lower_overlap(drops,unblocked),
                       unblocked_shared=nonblocked,
                       joint_unblocked_shared=lower_overlap(drops,nonblocked),
                       joint_over20=lower_overlap(over20,quality),
                       joint_over20_integer=lower_overlap(over20,low),
                       ONL_upper_um=onl_upper(joint,e),early_late=anterior(e),
                       early_late_B1=lower_overlap(drops,anterior(e)))


def main():
    fname=Path(__file__).with_name("limits.csv")
    expected=[{k:str(v) for k,v in row.items()} for row in rows()]
    with fname.open(encoding="utf8",newline="") as f:
        if list(csv.DictReader(f)) != expected:
            raise ValueError("Check limits.csv against the reported reading")
    print("Checked",len(expected),"conditional rows")


if __name__ == "__main__":
    main()
