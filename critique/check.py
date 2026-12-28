"""Adversarial week-12 Reg-2.3 audit using anonymous locations only."""
from argparse import ArgumentParser
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
import csv

HERE = Path(__file__).resolve().parent
# Source coordinates in the three original rasters, increasing downwards.
T = [727,801,817,827,851,853,868,894]
T2 = [727,802,817,828,851,853,868,894]
E = [1461,1479,1495,1519,1545,1555,1568,1571,1595,1619]
E2 = [1461,1480,1496,1519,1545,1555,1568,1571,1595,1619]
F = [732]*5 + [788] + [845]*4
CUTOFFS = (0,10,25,50,75,100)
MODES = ("archive","second","affine")
HEADER = "mode,r_px,within_5,erg_over_0,erg_over_50,plot_0,text_0,plot_50,text_50,plot_max_floor_uv,text_max_floor_uv"


def lower(mode, r):
    # The opposite-side marks are possible but receive no credit.
    if mode == "archive":
        d = [Q(abs(5105-6*y)+12*r,6)*30/236 for y in T]
    else:
        d = [(abs(Q("850.98672")-y)+2*r)/Q("7.87433") for y in T2]
    if mode == "affine":
        # Tick endpoints +100 and -300. Both translated downward minimizes
        # the deficit if the data are between them and the marker moves up.
        e = [(y-Q("1420.230")-2*r)*400/Q("248.102")-100 for y in E2]
    else:
        z,s = ((Q("1482.5"),Q("248.5")) if mode=="archive"
               else (Q("1482.348"),Q("248.102")))
        e = []
        for y in E if mode=="archive" else E2:
            v = y-z-2*r
            e.append(v*400/(s+2*r if v>=0 else s-2*r))
    return sorted(d), sorted(e)


def anonymous(k,e,exceptions):
    # Exhaust all placements of k certain thickness marks among ten ERGs.
    # At worst all allowable fundus negatives can be inside that set.
    if k<=exceptions:
        return (0,)*len(CUTOFFS), None
    masks = [sum(1<<i for i,v in enumerate(e) if v>t) for t in CUTOFFS]
    placed = [sum(1<<i for i in indexes)
              for indexes in combinations(range(10), k-exceptions)]
    counts = tuple(min(bin(mask&m).count("1") for m in placed) for mask in masks)
    floor = min(max(e[i] for i in range(10) if m & (1<<i)) for m in placed)
    return counts, floor


def down(v):
    return f"{(1000*v//1)/1000:.3f}"


def rows():
    for mode in MODES:
        for radius in (0,1,2,2.5,3,4,5):
            d,e = lower(mode,Q(radius))
            k = sum(x<=5 for x in d)
            p,v = anonymous(k,e,0)
            t,w = anonymous(k,e,1)
            yield [mode,radius,k,sum(x>0 for x in e),sum(x>50 for x in e),
                   p[0],t[0],p[3],t[3],down(v),down(w)]


TICKS = [Q(x) for x in ("1420.230","1482.348","1544.385","1606.351","1668.332")]


def challenge():
    # Counterexample for the measured ERG markers and printed ERG mean.
    # This supplies no missing thickness values or individual eye identities.
    y = [v+3 if v!=1519 else v-3 for v in E2]
    top = TICKS[0]+3
    s = Q("120.07")/Q("194.1")
    d = [(v-top)/s-100 for v in y]
    t = [(Q("850.98672")+3-(v+3 if v!=817 else v-3))/Q("7.87433") for v in T2]
    if (any(abs(top+100*j*s-v)>3 for j,v in enumerate(TICKS))
            or sum(d)/10!=Q("94.1") or sum(v>50 for v in d)!=6
            or sum(abs(x)<=5 for x in t)!=4):
        raise ValueError("Three-pixel example failed.")
    print("PASS. Fourth smallest hypothetical loss",round(float(sorted(d)[3]),4),"uV.")


def raw(folder):
    from hashlib import sha256
    from PIL import Image
    import numpy as np
    signatures = {2:"d1ba363f436375147bbceb64f243f1e48ff297d58a5141911125f66e173fc8de",
                  4:"fe67b6e07e806997a9c54efa42165469b8fa474f94e80e73630ccfae23cee2a4"}
    for f,x0,x1,y0,y1 in [(2,1350,1440,722,961),(4,801,891,1416,1675)]:
        path = folder/f"fig{f}.webp"
        if sha256(path.read_bytes()).hexdigest()!=signatures[f]:
            raise ValueError("Unexpected raster.")
        a = np.asarray(Image.open(path).convert("L"),float)
        window = np.lib.stride_tricks.sliding_window_view
        yy,xx = np.mgrid[-6:7,-6:7]
        for r,target in ((4,E),(4.55,E2)):
            tiles = window(a[y0-6:y1+6,x0-6:x1+6],(13,13))
            gray = tiles[:,:,xx*xx+yy*yy<=r*r].mean(axis=2)
            local = window(np.pad(gray,3,constant_values=255),(7,7)).min(axis=(2,3))
            rows = np.where((gray<40)&(gray==local))[0]+y0
            if rows.tolist()!=(target if f==4 else F):
                raise ValueError("Location mismatch.")
        if f==4:
            for center,target in zip((1421,1483,1545,1607,1669),TICKS):
                y = np.arange(center-3,center+4)
                dark = 255-a[y,754:760].mean(axis=1)
                if round(float(np.average(y,weights=dark)),3)!=float(target):
                    raise ValueError("Axis mismatch.")
    print("PASS. Figures 2 and 4, two disk radii and five electrical ticks.")


def read(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def compare(base):
    def ys(path,fig):
        return sorted(int(v["y"]) for v in read(base/path)
                      if v["series"]=="Reg-2.3" and v["week"]=="12"
                      and v.get("figure","3")==str(fig))
    if (ys("thickness/positions.csv",3),ys("mouse/marks.csv",4),
        ys("mouse/marks.csv",2)) != (T,E,F):
        raise ValueError("Source coordinate disagreement.")
    snapshots = read(base/"thickness/snapshots.csv")
    n = 0
    for radius in range(6):
        d,e = lower("archive",Q(radius))
        for band in (0.5,1,2,3,4,5,6,8,10,15):
            k = sum(x<=band for x in d)
            p,t = [anonymous(k,e,u)[0] for u in (0,1)]
            for j,cutoff in enumerate(CUTOFFS):
                match = [v for v in snapshots if v["week"]=="12" and
                         v["series"]=="Reg-2.3" and int(v["radius"])==radius and
                         float(v["band_um"])==band and int(v["deficit_over_uv"])==cutoff]
                cols = ("close_min","deficit_min","min_plot_triple","min_text_triple")
                if len(match)!=1 or [int(match[0][c]) for c in cols]!=[
                        k,sum(x>cutoff for x in e),p[j],t[j]]:
                    raise ValueError((radius,band,cutoff))
                n += 1
    print("PASS. Matched",n,"week-12 Reg snapshot rows.")


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--base",type=Path,help="Optional folder containing mouse/ and thickness/.")
    cli.add_argument("--figures",type=Path,help="Optional directory with fig2.webp and fig4.webp.")
    args = cli.parse_args()
    if args.base is not None:
        compare(args.base)
    if args.figures is not None:
        raw(args.figures)
    challenge()
    with (HERE/"stress.csv").open(encoding="utf-8",newline="") as f:
        if list(csv.reader(f)) != [HEADER.split(",")]+[list(map(str,v)) for v in rows()]:
            raise SystemExit("Unexpected sensitivity table.")
    print("PASS. Week-12 coordinate and calibration challenge.")
