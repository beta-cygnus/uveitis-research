"""Post hoc two-wave extension. Independent curves, one effective input ratio."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from shape import read, grid, orders, max_ratio, allowed, threshold, STEPS, SCENARIOS, PADS, save
import argparse


def series():
    pts={(r['animal'],r['visit'],r['step']):r for r in read('audit/markers.csv')
         if (r['adapt'],r['eye'])==('DA','OD')}
    assert len(pts)==144
    data=defaultdict(dict)
    for r in read('printed.csv'):
        if (r['adapt'],r['eye'])!=('DA','OD'):
            continue
        key=r['animal'],r['visit'],r['step']
        m=pts[key]
        a=int(m['ay'])-int(m['ny'])
        b=int(m['ay'])-int(m['by'])
        timing=F(r['b_ms'])<=F(r['a_ms'])
        data[key[0]][key[1],int(key[2])]=(F(r['a_uv']),F(r['b_uv']),
                          a < -2 or b < -2 or timing,a<=2 or b<=2 or timing)
    assert len(data)==12 and all(len(v)==12 for v in data.values())
    return dict(sorted(data.items()))


def flags(first,rows):
    return tuple(any(r[i] for (v,k),r in rows.items() if k>=first) for i in (2,3))


def wave(rows,idx):
    y=tuple(rows[t,k][idx]*100 for t,k in product(('base','later'),range(3,7)))
    assert all(v>0 and v.denominator==1 for v in y)
    return tuple(v.numerator for v in y)


def requirements(values,edges):
    _,same,lower,upper=edges
    return (max(1,max_ratio(values,same)),max_ratio(values,lower),max_ratio(values,upper))


def bounds(y,z,q):
    knots=orders(STEPS[2:],q)
    # For the monotone magnitude the peak must be the last merged value.
    ma,la,ua=requirements(y,knots[-1])
    for order in knots:
        mb,lb,ub=requirements(z,order)
        h=max(ma,mb)**2
        l,u=max(la,lb),max(ua,ub)
        yield {'fixed':max(h,l*l,u*u),'common':max(h,l*u),
               'separate':max(h,la*ua,lb*ub)}


def rows():
    for animal,data in series().items():
        if flags(3,data)[1]:
            continue
        a,b=wave(data,0),wave(data,1)
        candidates={q:list(bounds(a,b,q)) for q in grid(STEPS[2:],*SCENARIOS['either'])}
        for name,(low,high) in SCENARIOS.items():
            last=None
            for gain in ('fixed','common','separate'):
                square=min(z[gain] for q,options in candidates.items() if low<=q<=high
                           for z in options)
                assert last is None or square<=last
                last=square
                row=dict(animal=animal,shift=name,gain=gain,min_pct=f'{100*threshold(square):.6f}')
                row.update({'fit'+str(p):int(allowed(square,p)) for p in PADS})
                yield row


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--write',action='store_true')
    a=ap.parse_args()
    data=list(rows())
    assert len(data)==132
    save('joint.csv',data,a.write)
    print('PASS 132 two-wave comparisons in 11 right eyes with resolved markers on steps 3–6')


if __name__=='__main__':
    main()
