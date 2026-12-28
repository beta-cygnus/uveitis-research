"""Can two printed b-wave series share an arbitrary single-peaked response?

All feasibility decisions are rational, including the boundaries.
No interpolation, treatment effect, or trace acceptance assumed.
"""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from math import sqrt
import argparse
import csv
import io
from pathlib import Path

HERE=Path(__file__).resolve().parent
STEPS=(1,3,10,30,100,300)  # common scaling of conditional nominal strengths
SCENARIOS={'fixed':(F(1),F(1)), 'brighter':(F(1),F(3)),
           'dimmer':(F(1,3),F(1)), 'either':(F(1,3),F(3))}
PADS=(0,5,10,20,30)


def read(name):
    with (HERE/name).open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))


def records():
    result=defaultdict(dict)
    for row in read('printed.csv'):
        if (row['eye'],row['adapt'])!=('OD','DA'):
            continue
        key=(row['visit'],int(row['step']))
        assert key not in result[row['animal']]
        b=F(row['b_uv'])*100
        assert b>0 and b.denominator==1
        result[row['animal']][key]=b.numerator
    assert len(result)==12 and all(len(r)==12 for r in result.values())
    return {a:tuple(v[t,k] for t in ('base','later') for k in range(1,7))
            for a,v in sorted(result.items())}


@lru_cache(None)
def grid(inputs,low,high):
    cuts=sorted({low, high}|{F(x,y) for x in inputs for y in inputs
                             if low<=F(x,y)<=high})
    return tuple(sorted(cuts+[(a+b)/2 for a,b in zip(cuts,cuts[1:])]))


@lru_cache(None)
def orders(inputs,q):
    """Per candidate peak, all pairs constrained to have f(x_i) ≤ f(x_j).

    A peak between observed inputs may be moved to the larger adjacent
    observation. Ties in input impose BOTH inequalities even at the peak.
    """
    x=inputs+tuple(v*q for v in inputs)
    n=len(inputs)
    shapes=[]
    for peak in sorted(set(x)):
        same,lo,hi=[],[],[]
        for i,a in enumerate(x):
            for j,b in enumerate(x):
                if i==j or not (a<=b<=peak or a>=b>=peak):
                    continue
                group=same if (i<n)==(j<n) else (lo if i>=n else hi)
                group.append((i,j))
        shapes.append((peak,tuple(same),tuple(lo),tuple(hi)))
    return tuple(shapes)


def max_ratio(y,edges):
    a,b=0,1
    for i,j in edges:
        if y[i]*b>a*y[j]:
            a,b=y[i],y[j]
    return F(a,b)


def local(y,inputs,q):
    # c=(1+e)/(1-e). Constrained pairs impose M<=c, L/c<=g<=c/U.
    # The fixed-gain case g=1 also requires L<=c and U<=c.
    for peak,same,lo,hi in orders(tuple(inputs),q):
        M=max(1,max_ratio(y,same))
        L=max_ratio(y,lo)
        U=max_ratio(y,hi)
        yield (max(M,L,U)**2, max(M*M,L*U), peak, L,U)


def evaluate(series,step):
    inputs=STEPS[step-1:]
    y=series[step-1:6]+series[6+step-1:]
    all_q=grid(inputs,*SCENARIOS['either'])
    by_q={q:list(local(y,inputs,q)) for q in all_q}
    for tag,(a,b) in SCENARIOS.items():
        for pos,mode in enumerate(('fixed','free')):
            best=min((z[pos],q,z[2],z[3],z[4]) for q,vals in by_q.items()
                     if a<=q<=b for z in vals)
            yield tag,mode,best


def threshold(square):
    d=sqrt(float(square))
    return (d-1)/(d+1)


def allowed(square,pct):
    return square<=F(100+pct,100-pct)**2


def witness(series,step,mode,best):
    """A constructive fit at the least feasible error, for a numerical check."""
    square,q,peak,L,U=best
    c=sqrt(float(square))
    g=1.0 if mode=='fixed' else min(max(1.0,float(L)/c), c/float(U) if U else float('inf'))
    e=threshold(square)
    values=series[step-1:6]+series[step+5:]
    n=len(values)//2
    x=STEPS[step-1:]+tuple(s*q for s in STEPS[step-1:])
    assert len(x)==len(values) and g>0
    lower={k:max(y/(1+e)/(1 if i<n else g) for i,y in enumerate(values)
                 if x[i]==k) for k in set(x)}
    curve={k:max(v for j,v in lower.items() if j<=k<=peak or j>=k>=peak)
           for k in set(x)}
    errors=[]
    for i,t in enumerate(x):
        pred=curve[t]*(1 if i<n else g)
        errors.append(abs(values[i]/pred-1))
    assert max(errors)<=e+1e-10 and abs(max(errors)-e)<1e-9
    return g,curve


def tables():
    fits=[]
    examples=[]
    for animal,series in records().items():
        for step in (1,2,3):
            for tag,mode,best in evaluate(series,step):
                square,q,peak,L,U=best
                g,curve=witness(series,step,mode,best)
                row=dict(animal=animal,first_step=step,shift=tag,gain=mode,
                         min_pct=f'{100*threshold(square):.6f}')
                row.update({'fit'+str(p):int(allowed(square,p)) for p in PADS})
                fits.append(row)
                examples.append(dict(animal=animal,first_step=step,shift=tag,
                    gain=mode,ratio_example=str(q),gain_example=f'{g:.7f}',
                    peak_input=str(peak/100),
                    predicted_base_uv=' '.join(f'{curve[v]/100:.5f}' for v in STEPS[step-1:]),
                    predicted_later_uv=' '.join(f'{curve[q*v]*g/100:.5f}' for v in STEPS[step-1:])))
    return fits,examples


def save(filename,rows,write=False):
    b=io.StringIO()
    wr=csv.DictWriter(b,list(rows[0]),lineterminator='\n')
    wr.writeheader()
    wr.writerows(rows)
    if write:
        (HERE/filename).write_text(b.getvalue(),encoding='utf8',newline='\n')
    assert (HERE/filename).read_text(encoding='utf8')==b.getvalue(), filename


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--write',action='store_true')
    args=ap.parse_args()
    fits,examples=tables()
    assert len(fits)==len(examples)==288
    save('fits.csv',fits,args.write)
    save('examples.csv',examples,args.write)
    print('PASS 288 minimum tolerances, 1440 feasibility checks and 288 constructive fits')


if __name__=='__main__':
    main()
