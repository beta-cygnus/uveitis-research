"""Exact same-eye comparisons from bilateral grade histories. Standard library only."""
from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
from itertools import product
import argparse
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'model'))
from eyes import MICE, READINGS, observed, record, csvtext

# Increasing one of these counts through all six mice can add at most 132.
BASE = 133
UNIT = BASE * BASE
EMPTY = (0, 0, 0, 0, 0)


def encode(d, r, a):
    return d * UNIT + r * BASE + a


def decode(k):
    return (k // UNIT, k // BASE % BASE, k % BASE)


def difference(n, d, r, a):
    """Return None for an absent comparison group, including if neither side drops."""
    if not 0 < d < n:
        return None
    return Fraction(a * n - r * d, d * (n-d))


def increments(x, y, restricted):
    dl, dr, sl, sr = (b-a for a, b in zip(x, y))
    if restricted and (dl*dr < 0 or sl*sr < 0):
        return None
    d, r = (dl < 0) + (dr < 0), (sl > 0) + (sr > 0)
    a = (dl < 0 and sl > 0) + (dr < 0 and sr > 0)
    return (d, r, a, int(d == 1 and r == 1 and a == 1),
            int(d == 1 and r == 1 and a == 0))


@lru_cache(None)
def edges(seq, restricted):
    """All adjacent state pairs. Keep terminal constraints even for early windows."""
    weeks = [tuple(observed(*p, last=i == len(seq)-1)) for i,p in enumerate(seq)]
    layers = []
    for left, right in zip(weeks, weeks[1:]):
        layer = []
        for x,y in product(left,right):
            z = increments(x,y,restricted)
            if z is not None:
                layer.append((x,y,z))
        layers.append(tuple(layer))
    return tuple(layers)


@lru_cache(None)
def feasible(seq, restricted, week, paired):
    """One week (1..11) or the full sequence (0), with no independent resplitting."""
    layers = edges(seq, restricted)
    dp = {x:{0} for x,_,_ in layers[0]}
    for i, layer in enumerate(layers, 1):
        nxt = defaultdict(set)
        for x, y, inc in layer:
            if x not in dp:
                continue
            d,r,a,s,o = inc if not week or i == week else EMPTY
            k = s * BASE + o if paired else encode(d,r,a)
            nxt[y].update(v+k for v in dp[x])
        dp = nxt
    return frozenset().union(*dp.values())


def combine(arrays):
    """A bit per reachable tuple. No count can carry to an adjacent base-133 digit."""
    bits = 1
    for options in sorted(arrays, key=len, reverse=True):
        nxt = 0
        for k in options:
            nxt |= bits << k
        bits = nxt
    return bits


def active(bits):
    """Visit set bits in linear time in the byte length plus the number of tuples."""
    for j,b in enumerate(bits.to_bytes((bits.bit_length()+7)//8,'little')):
        while b:
            low = b & -b
            yield 8*j+low.bit_length()-1
            b ^= low


def report(reading, restricted, week):
    seqs = [record(m, reading) for m in MICE]
    # Eligible readings require the minimum final grade-3 count in every mouse.
    assert reading in READINGS and 0 <= week <= 11
    n = 12 if week else 132
    options = [feasible(seq,restricted,week,False) for seq in seqs]
    table = combine(options)
    low, high = None, None
    min_d, max_d, min_r, max_r, min_a, max_a = n,0,n,0,n,0
    zero = False
    empty = 0
    for k in active(table):
        d,r,a = decode(k)
        assert 0 <= a <= min(d,r) and d + r - a <= n
        min_d, max_d = min(min_d,d), max(max_d,d)
        min_r, max_r = min(min_r,r), max(max_r,r)
        min_a, max_a = min(min_a,a), max(max_a,a)
        delta = difference(n,d,r,a)
        if delta is None:
            empty += 1
            continue
        v = (delta,d,r,a)
        low = v if low is None else min(low,v)
        high = v if high is None else max(high,v)
        zero |= delta == 0
    pairs = [feasible(seq,restricted,week,True) for seq in seqs]
    support = list(map(lambda k:divmod(k,BASE),active(combine(pairs))))
    assert set(support) == {(b,a) for a,b in support}
    sizes = [s+o for s,o in support]
    owners = [j+1 for j,p in enumerate(pairs) if 0 not in p]
    possible = [j+1 for j,p in enumerate(pairs) if max(p)>0]
    row = dict(reading=reading, rule='together' if restricted else 'free',
               start=week or 'pooled', n=n, tables=table.bit_count(), empty_group_tables=empty,
               D_min=min_d, D_max=max_d, R_min=min_r, R_max=max_r, A_min=min_a, A_max=max_a,
               exact_zero=int(zero))
    for key,value in (('min',low), ('max',high)):
        for field,x in zip(('difference','D','R','A'),value or ('',)*4):
            row[key+'_'+field] = str(x)
    row.update(informative_min=min(sizes),informative_max=max(sizes),
               maximum_one_direction=max(s for s,o in support if o==0),
               possible_splits=len(support),every_split=int(len(support)==sum(x+1 for x in range(min(sizes),max(sizes)+1))),
               always_informative='|'.join('M'+str(j) for j in owners),
               possibly_informative='|'.join('M'+str(j) for j in possible))
    return row


def all_rows():
    for reading in READINGS:
        for restricted in (True,False):
            for week in range(12):
                yield report(reading,restricted,week)


def check(name, text, write=False):
    file=HERE/name
    if write:
        file.write_text(text,encoding='utf8',newline='\n')
    elif text != file.read_text(encoding='utf8'):
        raise ValueError('Reproduction mismatch for '+name)
    print('Wrote' if write else 'Verified', name)


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write', action='store_true')
    args=p.parse_args()
    check('windows.csv', csvtext(list(all_rows())), args.write)
