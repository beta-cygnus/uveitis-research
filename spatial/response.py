"""Can an optical improvement offset a focal response loss? Illustrative scenarios only."""
from argparse import ArgumentParser, SUPPRESS
from csv import DictWriter
from fractions import Fraction
from io import StringIO
from itertools import product
from math import isfinite, fsum, ulp
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
EPS = 2e-12


def gain(q, s, n):
    """Light ratio q, initial fractional saturation s and curve exponent n."""
    z = q**n
    return z / ((1-s) + s*z)


def limits(w, qhi=1.25, s=0.5, n=1.0, e=0.05, c=0.0, qlo=1.0, r=1.0, tau=0.20):
    """For one fixed baseline response share, optimize over rectangular nuisance ranges."""
    vals = (w,qhi,s,n,e,c,qlo,r,tau)
    if not all(isinstance(x,(int,float)) and type(x) is not bool and isfinite(x) for x in vals):
        raise ValueError("Use finite numeric parameters.")
    if not (1e-6<=w<=1 and 0.01<=qlo<=qhi<=100 and 0<=s<1 and 0.1<=n<=10 and
            0<=e<=0.9 and 0<=c<=1 and 0<=r<=100 and 0<tau<=1):
        raise ValueError("A scenario value is out of range. See the parameter table.")
    lo = gain(qlo,s,n)*(1-e)/(1+e)
    hi = gain(qhi,s,n)*(1+e)/(1-e)
    a = (1-w)*c
    # Bounds on an exact recorded ratio r. L is constrained to [0,1].
    lmin, lmax = max(0.0,((lo-r)/lo-a)/w), min(1.0,((hi-r)/hi+a)/w)
    tol = EPS+8*ulp(1.)/w
    possible = lmin <= lmax+tol
    if r == 0:
        possible = (w == 1 or c == 1)
        lmin = lmax = 1.
    # Even the largest possible observed ratio must be <= 1 - tau.
    force = max(0.0,(fsum((hi,-1.,tau))/hi+a)/w)
    if tau == 1:
        force = 1. if w == 1 else float('inf')
    return dict(factor_min=lo,factor_max=hi,other_delta=a,compatible=possible,
                loss_min=min(1.0,lmin) if possible else None,
                loss_max=max(0.0,lmax) if possible else None,
                force_loss=min(1.0,force) if force<=1+tol else None)


def ratio_range(w, loss, **params):
    if not (isinstance(loss,(int,float)) and type(loss) is not bool and 0<=loss<=1):
        raise ValueError("Loss must be a fraction from 0 to 1.")
    z=limits(w,**params)
    # This form preserves nonnegativity even at the boundary.
    base = w*(1-loss)
    c = params.get("c",0)
    return (z['factor_min']*(base+(1-w)*(1-c)),
            z['factor_max']*(base+(1-w)*(1+c)))


def optical_offset(w, loss, s=0.5, n=1.0):
    """Exact optical input ratio for r=1, no outside change or error. None means no finite solution."""
    limits(w, s=s, n=n)
    if not (0<=loss<=1):
        raise ValueError("Loss must lie in [0,1].")
    # At the asymptote treat the supplied decimal inputs as exact.
    if isinstance(loss,bool):
        raise ValueError("Use a numeric loss.")
    room=1-Fraction(str(s))
    remaining=room-Fraction(str(w))*Fraction(str(loss))
    if remaining<=0:
        return None
    return float(room/remaining)**(1/n)


def share_band(area, density):
    """Toy conditional mapping only if a functional area and a bound on relative weights are known."""
    if not (0<=area<=1 and 1<=density<=1e6):
        raise ValueError("Specify a fraction and density ratio >= 1.")
    return (area/(area+density*(1-area)), density*area/(density*area+1-area))


def grids():
    for w,q,s,n,e in product((.05,.1,.25,.5,1.),(1.,1.10,1.25,1.5),
                             (0.,.5,.9),(.7,1.,1.3),(0.,.05,.1)):
        yield dict(w=w,qhi=q,s=s,n=n,e=e,c=0.)
    for w,c in product((.05,.1,.25,.5,1.),(.05,.1,.2)):
        yield dict(w=w,qhi=1.25,s=.5,n=1.,e=.05,c=c)


def generate():
    for params in grids():
        result = limits(**params)
        assert result['compatible']
        for loss in (0.,.5,1.):
            lo,hi=ratio_range(loss=loss,**params)
            offset=optical_offset(params['w'],loss,params['s'],params['n'])
            yield {**params,'loss':loss,'ratio_min':lo,'ratio_max':hi,
                   'can_read_one':int(lo-EPS<=1<=hi+EPS),
                   'max_loss_at_one':result['loss_max'],
                   'min_loss_forced_drop_20':result['force_loss'],
                   'q_offset_zero_error_stable_rest':offset}


def fmt(v):
    if v is None:
        return ''
    return f'{v:.12g}'


def write_or_check(write=False):
    rows=list(generate())
    out=StringIO(newline='')
    w=DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    for row in rows:
        w.writerow({k:fmt(x) for k,x in row.items()})
    path=HERE/'scenarios.csv'
    if write:
        path.write_text(out.getvalue(),encoding='utf-8',newline='\n')
    if path.read_text(encoding='utf-8')!=out.getvalue():
        raise SystemExit("Recomputed spatial scenarios differ.")
    print(f"PASS {len(rows)} regional and optical scenarios.")


def main():
    p=ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument('--write',action='store_true',help='Regenerate the fixed scenarios')
    p.add_argument('--share',type=float,help="Specify the region's baseline response share for a custom analysis")
    for flag in ('qhi','s','n','e','c','qlo','r','tau','loss'):
        p.add_argument('--'+flag,default=SUPPRESS,type=float)
    args=vars(p.parse_args())
    w=args.pop('share')
    write=args.pop('write')
    if w is None:
        if args:
            p.error('Custom parameters require --share.')
        write_or_check(write)
    else:
        if write:
            p.error('Choose --share or --write, not both.')
        loss=args.pop('loss',1.)
        try:
            print(json.dumps(dict(inputs=dict(share=w,loss=loss,**args),
                                  ratio_limits=ratio_range(w,loss,**args),
                                  inverse=limits(w,**args)),indent=2,allow_nan=False))
        except ValueError as exc:
            p.error(str(exc))


if __name__=='__main__':
    main()
