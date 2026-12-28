"""Deterministic area sensitivity and archived-count compatibility. Never scores an eye."""
import argparse
import csv
from fractions import Fraction as F
from io import StringIO
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
SCAR = (15, 20, 24, 25, 26, 28, 30, 35, 40, 49, 50, 51, 55, 60)
HIDDEN = (0, 2, 5, 10, 20)
CUTS = (25, 50)


def ratios(p, h):
    """(fraction of domain hidden and scarred, full denominator, readable denominator)."""
    if not (0 <= p <= 1 and 0 <= h < 1):
        raise ValueError("Need a domain fraction and at least some readable area.")
    spots = {"away": max(F(0), h+p-1), "proportional": h*p, "targeted": min(h, p)}
    return {k: (x, p-x, (p-x)/(1-h)) for k,x in spots.items()}


def crossing(initial, clear, t):
    if initial < t < clear:
        return "rise"
    if clear < t < initial:
        return "fall"
    if initial == t or clear == t:
        return "boundary"
    return "same_side"


def critical(p,t):
    """Infima for strict crossing on clearing. None means impossible."""
    return (p-t if p>t else None,                   # fixed, targeted
            (p-t)/p if p>t else None,               # fixed, proportional
            (p-t)/(1-t) if t<p<1 else None,         # readable, targeted
            1-p/t if 0<p<t else None)               # readable, away


def bounds(visible_scar, hidden, total):
    """Unmasked-scar count, unreadable count, nominal count. All disjoint except total."""
    if not (0 < total and 0 <= hidden <= total and 0 <= visible_scar <= total-hidden):
        raise ValueError("Use disjoint visible scar and hidden areas inside a positive total.")
    return F(visible_scar,total), F(visible_scar+hidden,total)


def common(a,b):
    lo,hi = max(a[0],b[0]), min(a[1],b[1])
    return (lo,hi) if lo<=hi else None


def fields(n):
    """Five synthetic footprints, 100 unique units, 10 exactly twice, n repeated scar units."""
    if n not in range(11):
        raise ValueError("Need 0 through 10 repeated scar units.")
    scar = set(range(24))
    # Central field spans units 0..9 (scar), 24..35 (clear background).
    # Other four fields partition all remaining units and duplicate 2,3,2,3 central units.
    center = set(range(10)) | set(range(24,36))
    repeat = list(range(n)) + list(range(24,34-n))
    rest = sorted(set(range(100)) - center)
    footprints = [center]
    for r in (2,3,2,3):
        footprints.append(set(rest[:22-r]+repeat[:r]))
        rest,repeat = rest[22-r:],repeat[r:]
    return scar, footprints


def pct(x):
    if x is None:
        return "impossible"
    return f"{float(100*x):.6f}".rstrip("0").rstrip(".")


def masking():
    yield ["clear_pct","masked_pct","allocation","masked_scar_pct","fixed_pct","readable_pct",
           "fixed_25","readable_25","fixed_50","readable_50"]
    for p in SCAR:
        for h in HIDDEN:
            for k,(x,f,r) in ratios(F(p,100),F(h,100)).items():
                flags = [crossing(a,F(p,100),F(t,100)) for t in CUTS for a in (f,r)]
                yield [p,h,k,pct(x),pct(f),pct(r),*flags]


def limits():
    yield ["clear_pct","boundary_pct","fixed_targeted_gt_pct","fixed_proportional_gt_pct",
           "readable_targeted_gt_pct","readable_away_gt_pct"]
    for t in CUTS:
        for p in SCAR:
            yield [p,t,*map(pct,critical(F(p,100),F(t,100)))]


def overlap():
    yield ["duplicated_scar_units","unique_total","unique_scar","summed_total","summed_scar",
           "unique_pct","summed_pct","summed_vs_25"]
    for i in range(11):
        scars,fs = fields(i)
        union = set.union(*fs)
        total = sum(map(len,fs))
        marked = sum(len(s & scars) for s in fs)
        yield [i,len(union),len(union & scars),total,marked,
               pct(F(len(union & scars),len(union))),pct(F(marked,total)),
               "above" if 4*marked>total else "below" if 4*marked<total else "boundary"]


def verify(write):
    for name, rows in (("masking",masking),("limits",limits),("overlap",overlap)):
        stream = StringIO()
        csv.writer(stream,lineterminator="\n").writerows(rows())
        file = HERE / (name+".csv")
        if write:
            file.write_text(stream.getvalue(),encoding="ascii",newline="")
        if file.read_text(encoding="ascii") != stream.getvalue():
            raise SystemExit("Mismatch in "+file.name)
    print("PASS 210 masking scenarios, 28 threshold calculations and 11 field layouts")


def counts(text):
    if not re.fullmatch(r"[0-9]{1,12},[0-9]{1,12},[0-9]{1,12}",text):
        raise argparse.ArgumentTypeError("Supply three unsigned counts of at most 12 digits each.")
    try:
        return bounds(*map(int,text.split(",")))
    except ValueError as exc:
        raise argparse.ArgumentTypeError(str(exc)) from None


def label(t, pair):
    low,high = pair
    return "below" if high<t else "above" if low>t else "includes boundary"


def display(pair):
    return f"[{pct(pair[0])}%, {pct(pair[1])}%]"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    opt = ap.add_mutually_exclusive_group()
    opt.add_argument("--write", action="store_true", help="replace reference tables")
    opt.add_argument("--compare", type=counts, nargs=2, metavar=("FIRST","SECOND"),
                     help="two visible_scar,masked,total count triples at fixed coverage")
    args = ap.parse_args()
    if args.compare is None:
        verify(args.write)
        return
    print("Conditional on identical nominal footprint and weights. Area only, no grade.")
    for i,pair in enumerate(args.compare,1):
        print("Visit",i,display(pair),*(f"{t}% {label(F(t,100),pair)}" for t in CUTS))
    both = common(*args.compare)
    if both is None:
        print("No shared fraction under these assumptions. Check comparability and tracing.")
    else:
        print("Shared area fractions possible",display(both))
    print("Bounds use exact fractions. Percentages are rounded to six decimal places.")


if __name__=="__main__":
    main()
