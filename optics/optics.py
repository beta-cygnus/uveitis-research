"""Optics-only sensitivity for positive ERG amplitudes. No estimated corrections."""
import argparse
import csv
from fractions import Fraction as F
from io import StringIO
from itertools import product
from math import exp, isclose, isfinite, log, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
# Eckenweiler (LMU, 2008), tables 13,15,...,39. Reference then affected.
# b-wave amplitudes in tenths of a microvolt to keep printed decimals exact.
PAIRS = {
    "I":   ((1620,1690,1690), (361,446,564)),
    "II":  ((1450,1850,1780), (1230,1580,1260)),
    "III": ((295,1880,1640), (381,946,1220)),
    "IV":  ((1660,2380,2180), (1510,1950,1630)),
    "V":   ((1330,1210,1420), (685,836,662)),
    "VI":  ((1790,2290,2190), (1300,1890,2030)),
    "VII": ((1380,1660,1180), (351,254,448)),
}
# Table 54. One serial eye, no extra independent individual inferred.
SERIAL = {"t1_t2":238/307, "t1_t3":238/361, "t2_t3":307/361,
          "fictional_20pct":.8}


def response(q,s,n):
    """Amplitude ratio at relative effective input q and reference saturation s."""
    a = q**n
    return a/(1-s+s*a)


def inverse(r,s,n):
    return (r*(1-s)/(1-s*r))**(1/n)


def required_loss(r,s,n,error):
    if not (0<r<1e12 and 0<=s<1 and .1<=n<=10 and 0<=error<=.9):
        raise ValueError("Check positive ratio, saturation, slope or error.")
    k = (1+error)/(1-error)
    if r>k:
        return None
    # Underlying ratio ranges from r/k to r*k. Require no more light in numerator.
    return 1-inverse(min(1,r*k),s,n), 1-inverse(r/k,s,n)


def demo(x):
    """Unfitted example of a log-Gaussian bump plus a saturating component."""
    return x/(1+x) + exp(-.5*(log(x)/.5)**2)


def serial():
    for (case,r),s,n in product(SERIAL.items(),(0,.5,.9),(.7,1.,1.3)):
        row = dict(example=case,ratio=r,saturation=s,slope=n,
                   equal_input_error=(1-r)/(1+r))
        for pct in (0,5,10,20):
            lo,hi = required_loss(r,s,n,pct/100)
            row["min_loss_"+str(pct)] = lo
            row["max_loss_"+str(pct)] = hi
        yield row


def ratio_floor(rs):
    # A nondecreasing sequence in [0,1] can pass through the independent ratio
    # intervals only when every earlier lower end is below each later upper end.
    k = max(1,max(rs),max(sqrt(x/y) for i,x in enumerate(rs) for y in rs[i:]))
    return (k-1)/(k+1)


def profile(x,y,error):
    """Exact projected feasibility interval for a=q**n, closed limiting cases included."""
    # u_i=1/X_i, v_i=1/Y_i for error-free reference and affected values.
    # u_i=a*v_i+b. Unknown inverse ceiling h=1/M, b=(1-a)*h >= 0.
    # Both u and v are nonincreasing. Each must be at least h.
    if not (0<=error<1 and len(x)==len(y)>0 and min(*x,*y)>0):
        raise ValueError("Positive paired series and an error below one required.")
    e = F(error)
    ranges = lambda data: [((1-e)/d,(1+e)/d) for d in data]
    u,v = ranges(x),ranges(y)
    # Each affine bound is (constant, coefficient of a).
    lower = [(F(0),F(0))]
    hmax = min(b for l,b in u+v)
    upper = [(hmax,-hmax)]
    for i in range(len(x)):
        for j in range(i,len(x)):
            if u[i][1]<u[j][0] or v[i][1]<v[j][0]:
                return None
            lower.append((u[j][0],-v[i][1]))
            upper.append((u[i][1],-v[j][0]))
    # Project b out by comparing every lower bound with every upper bound.
    lo,hi = F(0),F(1)
    for (c,d),(g,h) in product(lower,upper):
        if d>h:
            hi = min(hi,(g-c)/(d-h))
        elif d<h:
            lo = max(lo,(g-c)/(d-h))
        elif c>g:
            return None
        if lo>hi:
            return None
    return lo,hi


def tolerance(x,y):
    if profile(x,y,0) is not None:
        return 0.
    lo,hi = F(0),F(1)
    for _ in range(36):
        mid = (lo+hi)/2
        if profile(x,y,mid) is None:
            lo = mid
        else:
            hi = mid
    return float(hi)


def profiles():
    for key,(x,y) in PAIRS.items():
        r = [v/u for u,v in zip(x,y)]
        row = dict(pair=key,b1=r[0],b2=r[1],b3=r[2],
                   ratio_only_error=ratio_floor(r),profile_error=tolerance(x,y))
        for pct in (5,10,20):
            # Report bounds on q**n, not directly on light unless n=1.
            possible = profile(x,y,F(pct,100))
            lo,hi = ("","") if possible is None else map(float,possible)
            row["min_a_"+str(pct)] = lo
            row["max_a_"+str(pct)] = hi
        yield row


def verify(write,vet):
    if vet:
        with vet.open(encoding="utf-8-sig",newline="") as f:
            printed = {r["horse"]:[F(r[k]) for k in ("b1","b2","b3")] for r in csv.DictReader(f)}
        if printed!={k:[F(j,i) for i,j in zip(x,y)] for k,(x,y) in PAIRS.items()}:
            raise SystemExit("Different b-wave ratios.")
    for name,rows in (("serial",list(serial())),("profiles",list(profiles()))):
        out = StringIO()
        w = csv.DictWriter(out,fieldnames=rows[0].keys(),lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow({k:f"{v:.8f}" if isinstance(v,float) else v for k,v in row.items()})
        path = HERE/(name+".csv")
        if write:
            path.write_text(out.getvalue(),encoding="ascii",newline="")
        if out.getvalue()!=path.read_text(encoding="ascii"):
            raise SystemExit("Difference in "+path.name)
    print("PASS 36 serial or illustration settings and seven paired profiles")
    print(f"Fictional nonmonotone response ratio at half input: {demo(2)/demo(4):.4f}")


def main():
    p = argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument("--ratio",type=float,help="observed numerator/reference amplitude ratio")
    p.add_argument("--saturation",type=float,help="reference fraction of maximum in [0,1)")
    p.add_argument("--slope",type=float,help="shape exponent 0.1 through 10")
    p.add_argument("--error",type=float,help="per-reading fractional error bound 0 through 0.9")
    p.add_argument("--max-loss",type=float,help="optional cap on fractional effective light loss")
    p.add_argument("--write",action="store_true",help="replace the two generated reference tables")
    p.add_argument("--vet",type=Path,help="optional path to audited ratios.csv")
    args = p.parse_args()
    config = [args.ratio,args.saturation,args.slope,args.error]
    if not any(v is not None for v in config+[args.max_loss]):
        return verify(args.write,args.vet)
    if args.write or args.vet or any(v is None or not isfinite(v) for v in config):
        p.error("Use --ratio, --saturation, --slope and --error together without file options.")
    try:
        limits = required_loss(*config)
    except ValueError as ex:
        p.error(str(ex))
    m = args.max_loss
    if m is not None and not 0<=m<=1:
        p.error("The loss cap must lie between 0 and 1.")
    print("Hypothetical rising response only. No measured optical or retinal effect.")
    if limits is None:
        print("Incompatible with attenuation of the numerator under these assumptions.")
    else:
        print(f"Compatible fractional light loss: [{limits[0]:.6f}, {limits[1]:.6f}]")
    if m is not None:
        floor = response(1-m,args.saturation,args.slope)*(1-args.error)/(1+args.error)
        fits = limits is not None and (args.ratio>=floor or isclose(args.ratio,floor,rel_tol=1e-14))
        print(f"Minimum ratio at specified cap: {floor:.6f}. Compatible: {fits}")


if __name__=="__main__":
    main()
