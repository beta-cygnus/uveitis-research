"""Joint check using the independent envelope inequalities in check.py."""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from pathlib import Path

from check import GRID, REGIONS, PCTS, STRENGTH, check, combine, fits, pct_min, restrictions

S = STRENGTH[2:]
GAINS = ('fixed','common','separate')


def mode(curves,q):
    """curves = [(earlier a, later a), (earlier b, later b)] in ascending strength."""
    ra,rb = [restrictions([(s*(q if v else 1),v,h)
                           for v,z in enumerate(pair) for s,h in zip(S,z)],
                          monotone=(j==0)) for j,pair in enumerate(curves)]
    both = combine(ra,rb)
    a,b = combine(ra),combine(rb)
    separate = max(a['free'],b['free'])
    check(both['fixed'] >= both['free'] >= separate >= both['within'], 'model nesting')
    return dict(fixed=both['fixed'], common=both['free'], separate=separate,
                a=a['free'], b=b['free'], within=both['within'])


def example(curves):
    """B426. The two wave-specific gains 2 and 1 work at 10%, but no common gain can."""
    (a0,a1),(b0,b1) = curves
    k2 = a1[2]*min(b0[2:])/(a0[3]*max(b1[2:]))
    check(mode(curves,2)['common']==k2 and not fits(k2,10), 'B426 sharp bound')
    separate = ((a0,[x/2 for x in a1]), (b0,b1))
    check(fits(mode(separate,2)['fixed'],10), 'B426 gain witness')
    print(f'B426 shared-gain lower bound attained at q=2: {pct_min(k2):.6f}%')


def profiles(pig):
    key = ('animal','visit','step')
    def select(path):
        rows = {}
        with path.open(encoding='utf8',newline='') as f:
            for r in csv.DictReader(f):
                if r['adapt']=='DA' and r['eye']=='OD' and int(r['step'])>=3:
                    k = tuple(r[h] for h in key)
                    check(k not in rows, 'duplicate measurement')
                    rows[k] = r
        return rows
    m = select(pig/'audit'/'markers.csv')
    p = select(pig/'printed.csv')
    animals = sorted({a for a,v,i in p})
    visits = ('base','later')
    check(len(animals)==12 and m.keys()==p.keys()=={(a,v,i) for a in animals
          for v in visits for i in '3456'}, 'missing step/marker')
    for a in animals:
        ks = [(a,v,i) for v in visits for i in '3456']
        if not all(int(m[k]['ay'])-max(int(m[k]['ny']),int(m[k]['by']))>2
                   and int(m[k]['bx'])>int(m[k]['ax'])
                   and F(p[k]['b_ms'])>F(p[k]['a_ms']) for k in ks):
            continue
        curves = [[[F(p[a,v,i][field]) for i in '3456'] for v in visits]
                  for field in ('a_uv','b_uv')]
        check(all(x>0 for pair in curves for visit in pair for x in visit),'positive magnitudes')
        yield a,curves


def calculate(pig):
    out,counts = {},Counter()
    for animal,profiles_ab in profiles(pig):
        if animal=='B426':
            example(profiles_ab)
        scores = {q:mode(profiles_ab,q) for q in GRID}
        for region,qs in REGIONS.items():
            # Choose the better joint result, never a different q for a and b.
            best = {k:min(scores[q][k] for q in qs) for k in scores[1]}
            for gain in GAINS:
                out[animal,region,gain] = best[gain]
            if region=='either':
                for pct in PCTS:
                    for model in ('within','a','b','separate','common','fixed'):
                        counts[model,pct] += fits(best[model],pct)
                    counts['split q',pct] += fits(max(best['a'],best['b']),pct)
    check(len(out)==132 and all(k[0]!='B422' for k in out), 'resolution subset')
    print('Either direction, 11 paired right eyes')
    print('Error %    ', *(f'{p:4}' for p in PCTS))
    for model in ('within','a','b','split q','separate','common','fixed'):
        print(f'{model:11}', *(f'{counts[model,p]:4}' for p in PCTS))
    return out


def compare(out,path):
    with path.open(encoding='utf8',newline='') as f:
        for r in csv.DictReader(f):
            k = tuple(r[h] for h in ('animal','shift','gain'))
            check(k in out, ('unexpected fit',k))
            k2 = out.pop(k)
            check(abs(float(r['min_pct'])-pct_min(k2)) <= 0.000000501, ('joint minimum',k))
            for pct in PCTS:
                check(r[f'fit{pct}'] == str(int(fits(k2,pct))), ('joint decision',k,pct))
    check(not out, 'missing joint result')
    print('132 minima and 660 exact threshold decisions match joint.csv.')


def tests():
    # Proportional within both waves. Their scale factors 1 and 4 are incompatible.
    a,b = ([1,2,3,4],[1,2,3,4]), ([1,2,4,1],[4,8,16,4])
    m = mode((a,b),1)
    check((m['separate'],m['common'],m['fixed'])==(1,4,16),'different gains')
    # A trailing decline is acceptable in b but incompatible with monotone a.
    check(mode((b,a),1)['within']==16 and m['within']==1, 'wave roles')
    # Ordered interleaving beats forcing exact ties.
    z = ([1,3,5,7],[2,4,6,8])
    check(mode((z,z),2)['fixed']==1 and mode((z,z),1)['separate']>1, 'ties')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pig',type=Path,default=Path(__file__).resolve().parent)
    p.add_argument('--summary-only',action='store_true',help='Do not read joint.csv')
    args = p.parse_args()
    tests()
    results = calculate(args.pig)
    if not args.summary_only:
        compare(results,args.pig/'joint.csv')
