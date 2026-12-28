"""Offline exact support of same-eye changes, Shome et al., doi:10.3390/biomedicines11072022.

Project transcriptions A3a and A2d, nominated paths only. D = vitreous drops,
R = structural rises, N = both on one side. Keep all weeks even for the 7->8
contrast. Both grades are integer. Use 0..4 for V, 0..3 for S, six S=3 at week 12.
"""
import argparse
import csv
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from time import perf_counter


# Number of distinct triples, D/R/N bounds, two marginal fractions, paired contrast.
EXPECTED = {
    (None,True): (712, ((24,37),(25,31),(1,9)), (F(1,33),F(9,26)),
                  (F(1,6),F(28,99)), (F(-25,99),F(243,1378))),
    (None,False): (48890, ((24,67),(25,58),(1,51)), (F(1,64),F(51,56)),
                   (F(1,91),F(11,15)), (F(-68,95),F(955,1064))),
    (7,True): (2, ((4,4),(3,4),(1,1)), (F(1,4),F(1,4)),
               (F(1,4),F(3,8)), (F(-1,8),0)),
    (7,False): (74, ((4,7),(3,7),(1,6)), (F(1,7),F(6,7)),
                (0,1), (F(-6,7),F(6,7)))
}


def read(source):
    with (source / 'readings.csv').open(encoding='utf-8-sig') as f:
        pick = {r['panel']: r['paths'].split('|') for r in csv.DictReader(f) if r['nominated']=='1'}
    assert pick['A3a'] == list('111111') and pick['A2d'] == list('112121')
    with (source / 'paths.csv').open(encoding='utf-8-sig') as f:
        table = {(r['panel'], r['mouse'], r['path']): [int(r[f'w{i}']) for i in range(1,13)]
                 for r in csv.DictReader(f)}
    return [list(zip(*(table[p, f'M{i+1}', pick[p][i]] for p in ('A3a','A2d')))) for i in range(6)]


def encode(d,r,n,base):
    return (d*base+r)*base+n


def triples(bits,base):
    # At most 22 transitions per mouse or 132 in aggregate. No radix carries.
    for i,x in enumerate(bits.to_bytes((bits.bit_length()+7)//8, 'little')):
        while x:
            pos = i*8+(x & -x).bit_length()-1
            d,rn = divmod(pos, base*base)
            yield d,*divmod(rn,base)
            x &= x-1


def support(history, restricted, week):
    # Every prefix ending in the same four grades allows the same continuations.
    assert history[0] == (0,0)
    states = {(0,0,0,0):1}
    for t,(v,s) in enumerate(history[1:],1):
        nxt = {}
        for a,b in product(range(5),range(4)):
            if not (0 <= v-a <= 4 and 0 <= s-b <= 3):
                continue
            key = a,v-a,b,s-b  # L/R V, L/R S
            mask = 0
            for old,bits in states.items():
                x,y,z,w = (i-j for i,j in zip(key,old))
                if restricted and (x*y<0 or z*w<0):
                    continue
                d,r,n = (x<0)+(y<0), (z>0)+(w>0), (x<0<z)+(y<0<w)
                mask |= bits << (encode(d,r,n,23) if week in (None,t) else 0)
            if mask:
                nxt[key] = mask
        assert nxt
        states = nxt
    out = {}
    for (_,_,left,right),bits in states.items():
        k = (left==3)+(right==3)
        out[k] = out.get(k,0) | bits
    return out


def pool(individual):
    # Convolve the per-mouse supports for each feasible set of terminal counts.
    possible = 0
    for ks in product(*individual):
        if sum(ks) != 6:
            continue
        bits = 1
        for choices in sorted((a[k] for a,k in zip(individual,ks)),key=int.bit_count,reverse=True):
            acc = 0
            for d,r,n in triples(choices,23):
                acc |= bits << encode(d,r,n,133)
            bits = acc
        possible |= bits
    assert possible
    return set(triples(possible,133))


def summarize(rows,m):
    assert all(0<d<m and 0<=n<=min(d,r) and r-n<=m-d for d,r,n in rows)
    counts = tuple((min(x),max(x)) for x in zip(*rows))
    assert all(len(set(x))==max(x)-min(x)+1 for x in zip(*rows))
    p = {F(n,d) for d,r,n in rows}
    q = {F(r-n,m-d) for d,r,n in rows}
    diff = {(d,r,n):F(m*n-d*r,d*(m-d)) for d,r,n in rows}
    lo,hi = min(diff.values()), max(diff.values())
    assert 0 in diff.values()
    short = (len(rows),counts,(min(p),max(p)),(min(q),max(q)),(lo,hi))
    print('  feasible triples',len(rows),'D,R,N',counts,'non-drops',(m-counts[0][1],m-counts[0][0]))
    print(f'  rise fractions by V drop {min(p)}..{max(p)}, other {min(q)}..{max(q)}')
    for tag,z in [('min',lo),('max',hi)]:
        d,r,n = min(row for row,value in diff.items() if value==z)
        assert F(n,d)-F(r-n,m-d)==z
        print(f'  {tag} {n}/{d} - {r-n}/{m-d} = {z} at D,R,N={(d,r,n)}')
    return short


def main():
    if not __debug__:
        raise SystemExit('Use normal Python with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,default=Path(__file__).resolve().parents[1]/'source')
    start = perf_counter()
    series = read(parser.parse_args().source)
    for week in (None,7):
        for restricted in (True,False):
            print('weeks 1-12' if week is None else 'week 7->8',
                  'no opposing changes' if restricted else 'unrestricted')
            rows = pool([support(h,restricted,week) for h in series])
            if restricted:
                subset = rows
            else:
                assert subset < rows
            result = summarize(rows,132 if week is None else 12)
            assert result == EXPECTED[week,restricted]
    print(f'All four checks passed in {perf_counter()-start:.3f} seconds')


if __name__=='__main__':
    main()
