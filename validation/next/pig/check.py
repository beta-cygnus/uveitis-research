"""Independent envelope proof for the paired dark-adapted b-wave results.

For an error e let K=(1+e)/(1-e). Scale the later data by z=1/g. At each
distinct strength, f*(1+e) must lie between the largest adjusted measurement
and K times the smallest. The least unimodal majorant is the smaller of the
prefix and suffix maxima. Any unimodal fit dominates both sides' minimum,
and that minimum itself rises then falls. This removes the peak variable.

For a baseline target h with side maxima (a,b) on the left, (c,d) on the
right (first and second visit separately, including the target strength),
the envelope is min(max(a,b*z),max(c,d*z)). Expand by distributivity.
The term min(a,c) must be <= K*h. The term z*min(b,d) gives z <= K/r
for r=min(b,d)/h. The term min(a,d*z) gives z <= K/r with r=d/h ONLY if
K<a/h. Similarly for min(c,b*z). For a second-visit target swap visits
and use 1/z instead of z, obtaining lower bounds z >= r/K.

An upper and a lower bound conflict iff K is below both activation cutoffs
and K*K < r_upper*r_lower. Thus the exact minimum K*K is the largest of
the pairwise minima and the unconditional requirements. For z=1 check each
bound separately against 1. Equality is permitted throughout. No search
over amplitude scale and no peak enumeration.
"""
import argparse
import csv
from collections import Counter, defaultdict
from fractions import Fraction as F
from math import sqrt
from pathlib import Path

STRENGTH = (1, 3, 10, 30, 100, 300)  # common factor 100
# Adjacent ratios are 3 or 10/3. No interior crossing except 1.
GRID = (F(1,3), F(1,2), F(1), F(2), F(3))
REGIONS = dict(fixed=GRID[2:3], brighter=GRID[2:], dimmer=GRID[:3], either=GRID)
PCTS = (0, 5, 10, 20, 30)


def check(cond, why):
    if not cond:
        raise ValueError(why)


def restrictions(rows, monotone=False):
    """Input triples (effective strength, visit 0/1, positive amplitude)."""
    direct = F(1)
    sides = ([], [])
    for x, v, h in rows:
        def maxima(sign):
            return [max((y for t,w,y in rows if w == k and sign*(x-t) >= 0), default=0)
                    for k in (v,1-v)]
        a,b = maxima(1)
        if monotone:  # The prefix maximum is the least nondecreasing majorant.
            same, terms = a, ((b,None),)
        else:
            c,d = maxima(-1)
            same, terms = min(a,c), ((min(b,d),None), (d,a), (b,c))
        direct = max(direct, F(same,h))
        for r, cutoff in terms:
            if r and (cutoff is None or cutoff > h):
                sides[v].append((F(r,h), F(cutoff,h)**2 if cutoff is not None else None))
    return direct, sides


def combine(*rules):
    """All constraints use the same gain, incl. bounds from different waves."""
    direct = max(pair[0] for pair in rules)
    sides = [[bound for _,terms in rules for bound in terms[k]] for k in (0,1)]
    fixed = free = direct**2
    for side in sides:
        for r, cap in side:
            fixed = max(fixed, min(r*r, cap) if cap is not None else r*r)
    for u, cu in sides[0]:
        for l, cl in sides[1]:
            conflict = u*l
            if cu is not None:
                conflict = min(conflict, cu)
            if cl is not None:
                conflict = min(conflict, cl)
            free = max(free, conflict)
    check(free <= fixed, 'gain nesting')
    return dict(fixed=fixed, free=free, within=direct**2)


def envelope(rows):
    return combine(restrictions(rows))


def paired(a,b):
    x = STRENGTH[-len(a):]
    check(0 < len(a)==len(b)==len(x) and min(*a,*b)>0, 'positive paired profiles required')
    rows = [(s,0,h) for s,h in zip(x,a)]
    results = {q:envelope(rows+[(s*q,1,h) for s,h in zip(x,b)]) for q in GRID}
    return {(shift,gain):min(results[q][gain] for q in qs)
            for shift,qs in REGIONS.items() for gain in ('fixed','free','within')}


def fits(k2, pct):
    return k2 <= F(100+pct, 100-pct)**2


def pct_min(k2):
    k = sqrt(k2)
    return 100*(k-1)/(k+1)


def example(a,b):
    """B435, steps 2–6. Two necessary no-valley inequalities give a sharp bound."""
    # In order B2,A3,A5 we need min(z*B2,A5) <= K*A3 for all allowed q.
    # Either B5 (q>=1) or B6 (q<=1) lies between A5 and A6, inclusive.
    # Thus min(A5,A6) <= K*z*max(B5,B6), with z=1/g.
    k2 = min(a[3:])*b[0]/(a[1]*max(b[3:]))
    check(k2 < (a[3]/a[1])**2, 'unconditional first branch')
    rows = [(s,0,t) for s,t in zip(STRENGTH[1:],a)]
    rows.extend((2*s,1,t) for s,t in zip(STRENGTH[1:],b))
    check(envelope(rows)['free'] == k2, 'attainment at q=2')
    print(f'B435 steps 2–6 two-triple lower bound attained at q=2: {pct_min(k2):.6f}%')


def calculate(path):
    data = defaultdict(dict)
    with path.open(encoding='utf8',newline='') as f:
        for r in csv.DictReader(f):
            if r['eye'] != 'OD' or r['adapt'] != 'DA':
                continue
            series = data[r['animal']]
            key = r['visit'],int(r['step'])
            check(key not in series, 'repeated step')
            series[key] = F(r['b_uv'])
    check(len(data) == 12 and all(len(s)==12 for s in data.values()), 'incomplete pairs')
    out, within = {}, Counter()
    for animal,series in data.items():
        for first in (1,2,3):
            a,b = [[series[v,j] for j in range(first,7)] for v in ('base','later')]
            if animal == 'B435' and first == 2:
                example(a,b)
            res = paired(a,b)
            single = [envelope([(i,0,h) for i,h in enumerate(y)])['within'] for y in (a,b)]
            check(max(single) == res['fixed','within'], 'within-visit mismatch')
            for pct in PCTS:
                for name,k in zip(('base','later','both'), (*single,max(single))):
                    within[first,pct,name] += int(fits(k,pct))
            for (shift,gain),k2 in res.items():
                if gain != 'within':
                    out[animal,str(first),shift,gain] = k2
    for first in (1,2,3):
        print(f'From step {first} (of 12)     '+' '.join(f'{p:>4}%' for p in PCTS))
        for name in ('base','later','both'):
            print(f'  within {name:<11}', *(f'{within[first,p,name]:5}' for p in PCTS))
        for gain in ('fixed','free'):
            sub = [v for k,v in out.items() if k[1:]==(str(first),'either',gain)]
            print(f'  either q, {gain:<8}', *(f'{sum(fits(k,p) for k in sub):5}' for p in PCTS))
    return out


def compare(out,path):
    with path.open(encoding='utf8',newline='') as f:
        for r in csv.DictReader(f):
            key = tuple(r[c] for c in ('animal','first_step','shift','gain'))
            check(key in out, ('unexpected fit',key))
            k2 = out.pop(key)
            check(abs(float(r['min_pct'])-pct_min(k2)) <= 0.000000501,
                  ('minimum error',key,pct_min(k2)))
            for pct in PCTS:
                check(r['fit'+str(pct)] == str(int(fits(k2,pct))), ('status',key,pct))
    check(not out, 'missing rows')
    print('288 minima and 1,440 exact threshold decisions match fits.csv.')


def tests():
    # At tied strengths the scale ratios 1 and 4 require K>=2 with free gain.
    res = paired([1,1],[1,4])
    check(res['fixed','fixed']==16 and res['fixed','free']==4, 'gain compromise')
    check(paired([3,1,2],[3,1,2])['either','free']==4, 'internal valley')
    check(paired([1,2,1],[2,4,2])['fixed','free']==1, 'proportional')
    check(paired([1,2],[2,3])['brighter','fixed']==1, 'ordered interleave')
    check(fits(F(121,81),10) and not fits(F(121,81)+F(1,10**20),10), 'closed threshold')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Check b-wave fits via the least unimodal majorant.')
    parser.add_argument('--pig',type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument('--summary-only',action='store_true',help='Need only printed.csv')
    args = parser.parse_args()
    tests()
    vals = calculate(args.pig/'printed.csv')
    if not args.summary_only:
        compare(vals,args.pig/'fits.csv')
