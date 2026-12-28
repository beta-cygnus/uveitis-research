"""Independently check positive calibration certificates using rational arithmetic.

Run python -B -S verify.py in this folder. Supply --root PROJECT --file CSV
to verify a staged table. This proves existence only for the independent
marker boxes, without inferring the identity or true baseline of any eye.
"""
from argparse import ArgumentParser
import csv
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
HEADER = "series,reading,pixels,sign,order,C,U,trajectory,week,a,b,t".split(",")
VISITS = (8, 10, 12)
TEN = set(range(1, 11))


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def realize(t, C, U, x, y):
    """Intersect the vertical sections in (s,u) directly, including ties.

    For fixed t, all lower and upper limits for u are affine functions
    of s=(g-1)(A0+B0). Every lower limit must be <= every upper limit.
    """
    low = [(-U, 0), (x[0], -t), (y[0], t-1)]
    high = [(U, 0), (x[1], -t), (y[1], t-1)]
    left, right = -C, C
    for a,b in low:
        for c,d in high:
            if b == d:
                require(a <= c, "parallel boundaries conflict")
            elif b > d:
                right = min(right, (c-a)/(b-d))
            else:
                left = max(left, (c-a)/(b-d))
    require(left <= right, "no allowed gain term at the printed ratio")
    s = (left+right)/2
    u = max(a+b*s for a,b in low)
    require(u <= min(c+d*s for c,d in high), "empty offset slice")
    return s,u


def verify(rows, data):
    groups = {}
    for i,r in enumerate(rows, 2):
        require(len(r) == len(HEADER) and all(v and v == v.strip() for v in r.values()),
                f"malformed row {i}")
        series,order = r["series"],r["order"]
        reading,pixels,sign,tr,w,a,b = (int(r[k]) for k in
            ("reading","pixels","sign","trajectory","week","a","b"))
        C,U,t = (Q(r[k]) for k in ("C","U","t"))
        require(series in ("A","B") and reading in (1,2) and sign in (-1,1)
                and pixels >= 0 and order in ("higher","either") and min(C,U) >= 0,
                f"bad scenario at row {i}")
        require(w in VISITS and {tr,a,b} <= TEN, f"bad marker or slot at row {i}")
        require(0 < t < 1 and (order == "either" or 2*t < 1), f"bad ratio at row {i}")
        key = series,reading,pixels,sign,order,C,U
        slots = groups.setdefault(key, {})
        require((tr,w) not in slots, f"duplicate slot at row {i}")
        slots[tr,w] = (a,b,t)
    require(groups, "no certificates")

    for key,slots in groups.items():
        series,reading,pixels,sign,order,C,U = key
        for w in VISITS:
            week = [v for (_,j),v in slots.items() if j == w]
            require(len(week) == 10 and all({v[k] for v in week} == TEN for k in (0,1)),
                    "each week must use every marker once per wave")
        for tr in sorted(TEN):
            t = slots[tr,8][2]
            # One witness scale per trajectory. S>C and (S-C)*min(t,1-t)>U
            # ensure positive gains and magnitudes even at both adverse limits.
            S = C + (U+1)/min(t,1-t)
            A,B = S*t, S*(1-t)
            require(min(A,B) > 0 and A/(A+B) == t and (order == "either" or B>A),
                    "invalid baseline magnitudes")
            for w in VISITS:
                a,b,tw = slots[tr,w]
                require(t == tw, "ratio changed across visits")
                boxes = []
                for wave,index,orientation in (("a",a,sign), ("b",b,1)):
                    panel = data[wave,series,w]
                    center = orientation*panel[1+reading][index-1]
                    h = 2*pixels*panel[0]
                    boxes.append((center-h,center+h))
                x,y = boxes
                s,u = realize(t,C,U,x,y)
                g = 1 + s/S
                require(g>0 and abs(g-1)*(A+B) <= C and abs(u) <= U, "gain or offset")
                for baseline,(lo,hi) in zip((A,B),boxes):
                    later = g*baseline+u
                    require(later>0 and lo <= later-baseline <= hi, "change outside marker box")
    return len(groups)


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--root",type=Path,default=HERE.parents[2])
    cli.add_argument("--file",type=Path,default=HERE/"certificates.csv")
    args = cli.parse_args()
    root = args.root.resolve()
    sys.path.insert(0,str(root/"validation"/"next"/"shayan"))
    from trough import data
    with args.file.open(encoding="ascii",newline="") as stream:
        rows = csv.DictReader(stream,strict=True)
        require(rows.fieldnames == HEADER, "unexpected certificate header")
        n = verify(rows,data(root))
    print(f"PASS {n} positive certificates, {10*n} fixed ratios, {30*n} paired visits")
    print("Independent chart boxes only. A compatible construction does not identify real eyes.")


if __name__ == "__main__":
    main()
