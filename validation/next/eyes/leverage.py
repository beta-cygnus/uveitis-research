"""Conditional leverage of a single OCT B-scan, Gutowski et al. Table (EAU)."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import csv


def check(ok, why):
    if not ok:
        raise ValueError(why)


def triples(n):
    return [(x,y,n-x-y) for x in range(n+1) for y in range(n-x+1)]


def limits(early, late, r):
    """Smallest possible later maximum if dropping a pair can erase the contrast
    (first) or at most one later count exceeds r times its earlier count (second)."""
    p,q = r.numerator,r.denominator
    floor = max((late+2)//3, late-p*early//q)
    if late == 0:
        return 0,0
    # To permit one exception, allocating zero earlier counts to that scan
    # maximizes the available budget for the other two. With maximum M they
    # can support every integer sum from zero through the capacity below.
    def feasible(m):
        return any(m+min(m,p*i//q)+min(m,p*(early-i)//q) >= late
                   for i in range(early//2+1))
    lo,hi = floor-1,late
    while hi-lo>1:
        m = (lo+hi)//2
        if feasible(m):
            hi = m
        else:
            lo = m
    return floor,hi


def tiny():
    # Independent enumeration of every early and late allocation.
    for a,b,r in product(range(6),range(7),(F(1),F(5,4),F(2),F(5,2))):
        delete,only = [],[]
        for x,y in product(triples(a),triples(b)):
            if any(b-v <= r*(a-u) for u,v in zip(x,y)):
                delete.append(max(y))
            if sum(v>r*u for u,v in zip(x,y))<=1:
                only.append(max(y))
        check(limits(a,b,r)==(min(delete),min(only)), 'enumeration')
    check(limits(12,186,F(1))==(174,174), 'printed equal factors')
    check(limits(13,185,F(1))==(172,172), 'nearest rounding')
    check(limits(12,186,F(2))==(162,162), 'doubled cap')


def scenarios(a,b,r,nearest):
    err = (-1,0,1) if nearest else (0,)
    # Preserve each common latent total when taking a fraction.
    vals = []
    for de,dl in product(err,repeat=2):
        early,late = 3*a+de,3*b+dl
        delete,only = limits(early,late,r)
        check(delete<=only<=late, 'nested bounds')
        vals.append((F(delete,late),F(only,late)))
    return tuple(map(min,zip(*vals)))


def main():
    tiny()
    with Path(__file__).with_name('observations.csv').open(encoding='ascii') as f:
        rows = list(csv.DictReader(f))
    raw = {(r['animal'],r['side'],int(r['day'])):r['oct_vitreous'] for r in rows}
    check(len(raw)==len(rows)==8, 'eye keys')
    print('Minimum share in the largest later scan, allowing at most one local excess')
    print('eye  nearest_rounding  factor  erase_by_deletion  at_most_one_excess')
    count = 0
    for eye in ('EAU1','EAU2'):
        a,b = (int(raw[eye,'R',day]) for day in (15,21))
        check((a,b)=={'EAU1':(38,47),'EAU2':(4,62)}[eye], 'source values')
        # One changed matched scan or one different plane in a static set.
        witness = (a,a,3*b-2*a)
        check(sum(witness)==3*b and sum(y>a for y in witness)==1, 'single driver')
        for rounded in (False,True):
            for field,gain in product((F(1),F(5,4),F(2),F(4)),(F(1),F(5,4),F(2),F(4),F(8),F(16))):
                result = scenarios(a,b,field*gain,rounded)
                count += 1
                if field==1:
                    print(eye, int(rounded), gain, *result)
    print('Verified',count,'field and detection scenarios and 168 small enumerations.')


if __name__=='__main__':
    main()
