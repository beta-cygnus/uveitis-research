"""Same-eye vs suppressed-session linkage. Decimal scatter intervals are exact inputs."""
import argparse
import csv
from fractions import Fraction as F
from itertools import combinations_with_replacement, permutations
from pathlib import Path

HERE = Path(__file__).resolve().parent
# For linked, same and reverse rank, then minimum and maximum unrestricted.
# Rows use center, least-flag and most-flag corners, respectively.
EXPECTED = {
    'DA10_b': [(6,0,9,0,15),(4,0,9,0,13),(6,0,10,0,16)],
    'PhNR_B': [(6,1,12,1,21),(6,0,11,0,20),(7,5,13,1,21)]
}


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def fall(x,y):
    return 5*y <= 4*x


def total(x,y):
    return sum(fall(a,b) for a,b in zip(x,y))


def matching(x,y,flag):
    """Largest number of flag (or nonflag) edges in a one-to-one assignment."""
    a,b = (sorted(z,reverse=not flag) for z in (x,y))
    j = 0
    for t in a:
        if j<len(b) and fall(t,b[j])==flag:
            j += 1
    return j


def count(x,y):
    a,b = sorted(x),sorted(y)
    return (total(x,y),total(a,b),total(a,b[::-1]),
            len(x)-matching(x,y,False),matching(x,y,True))


def counterexample(x,y):
    """One fixed artificial assignment, no saved links. Tuples are (low,center,high)."""
    all_rows = set(range(len(x)))
    k = sum(fall(a[1],b[1]) for a,b in zip(x,y))
    # Choose k large baselines that definitely never flag under the true pairing.
    safe = [i for i in all_rows if not fall(x[i][2],y[i][0])]
    first = sorted(safe,key=lambda i:(x[i][0],i))[-k:]
    small = sorted(all_rows,key=lambda j:(y[j][2],j))[:k]
    check(len(first)==k and k==6, 'witness size')
    # Assign the smallest later upper endpoints in increasing order.
    check(all(fall(x[i][0],y[j][2]) for i,j in zip(first,small)), 'forced new flags')
    rest = sorted(all_rows-set(first),key=lambda i:(x[i][2],i))
    large = sorted(all_rows-set(small),key=lambda j:(y[j][0],j))
    check(len(rest)==len(large) and all(not fall(x[i][2],y[j][0]) for i,j in zip(rest,large)),
          'remaining marks must never flag')


def lost_one(x,y):
    """Same-order upper count after inserting one unknown positive pair."""
    # Taking first arbitrarily large and second arbitrarily small makes every
    # sorted comparison as favorable to a drop as possible. Sentinels suffice.
    a = sorted([r[2] for r in x])
    b = sorted([r[0] for r in y])
    big,small = 2*max(a+b), min(a+b)/2
    check(total(a,b)==0 and total(a+[big],[small]+b)==3, 'unresolved DA point')


def tiny():
    vals = list(combinations_with_replacement((1,4,5),3))
    for x in vals:
        for y in vals:
            scores = [total(x,z) for z in permutations(y)]
            check(count(x,y)[-2:]==(min(scores),max(scores)), 'matching extremes')
            # Same order never flags if any assignment has no flags.
            check((total(x,y)==0)==(min(scores)==0), 'nonflag assignment')


def main(path):
    tiny()
    with path.open(encoding='utf8',newline='') as f:
        rows = list(csv.DictReader(f))
    print('wave, n, corner, linked, same, reverse, arbitrary_min, arbitrary_max')
    for wave, expected in EXPECTED.items():
        pts = [r for r in rows if r['wave']==wave]
        n = 24 if wave=='DA10_b' else 25
        check(len(pts)==len({r['mark'] for r in pts})==n, 'wave roster')
        def boxes(s):
            b = [tuple(F(r[s+t]) for t in ('_lo','','_hi')) for r in pts]
            check(all(0<l<=m<=h for l,m,h in b),'invalid magnitude box')
            return b
        x,y = boxes('s1'),boxes('s2')
        for (corner,i,j),target in zip((('center',1,1),('low',0,2),('high',2,0)),expected):
            scores = count([a[i] for a in x],[b[j] for b in y])
            check(scores==target,(wave,corner,scores))
            print(wave,n,corner,*scores,sep=', ')
        counterexample(x,y)
        if wave=='DA10_b':
            lost_one(x,y)
    print('Both fixed counterexamples preserve six center flags with zero original overlap.')
    print('A 25th unknown DA pair can raise the same-order count to at most three.')


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pairs',type=Path,default=HERE.parent/'tang'/'pairs.csv')
    main(p.parse_args().pairs)
