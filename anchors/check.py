"""Check the single-eye Chu Figure S4 annotation overlap, never raw tissue labels."""
from argparse import ArgumentParser
from bisect import bisect_right
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
from pathlib import Path

# Columns then rows, top to bottom. x in zero-based TIFF pixels.
# The binary string is the ten colored structural sectors. Lists are
# the horizontal centers of abnormal and normal vascular arrows in panel C.
ROWS = [
    ("1110111111", [657.5,1016.5,1361.5], []),
    ("0010111001", [1067.5,1275.5], [808.5]),
    ("1100001111", [580.5,1441.5], [1030.5]),
    ("0001110001", [2540.5], [2271.5,2820.5]),
    ("1110011110", [2311.5], [2508.5,2923.5]),
    ("1111111110", [2588.5], []),
]
BOUNDARY = [[485,610,725,845,960,1081.5,1200,1315,1435,1550,1673],
            [2058,2183,2298,2418,2533,2654.5,2773,2888,3008,3123,3246]]
DIGEST = "b1e752d4c41ede09aa8a9629ed42be277388e1deb5ba185ebe978b30614f5d00"


def counts(rows):
    # Independent, even subpixel, horizontal shifts up to 20 pixels.
    # Every sector touched by each interval must agree on the label.
    sector_count, colored, overlap = 0,[0,0],[0,0]
    for j,(s,red,green) in enumerate(rows):
        sector_count += s.count("1")
        edges = BOUNDARY[j//3]
        seen = set()
        for k,xs in enumerate((red,green)):
            for x in xs:
                a,b = (bisect_right(edges,x+d)-1 for d in (-20,20))
                cells = set(range(a,b+1))
                if not 0<=a<=b<10 or len({s[i] for i in cells})!=1 or seen&cells:
                    raise ValueError("Overlap depends on position or labels collide.")
                seen |= cells
                colored[k] += 1
                overlap[k] += int(s[a])
    return sector_count,colored,overlap


def runs(arr):
    indexes = [i for i,v in enumerate(arr) if v]
    for a in indexes:
        if a==0 or not arr[a-1]:
            first = a
        if a+1==len(arr) or not arr[a+1]:
            yield first,a


def inspect(path):
    import numpy as np
    from PIL import Image
    if sha256(path.read_bytes()).hexdigest()!=DIGEST:
        raise ValueError("Use the original published S4 TIFF.")
    with Image.open(path) as t:
        c = np.asarray(t.convert("RGB"))
        lum = np.asarray(t.convert("L"))
    if lum.shape!=(4528,3346):
        raise ValueError("Unexpected raster.")
    found = []
    def arrows(mask,left):
        return [(a+b)/2+left for a,b in runs(mask.sum(axis=0)>1) if b-a>12]
    for column,(start,stop) in enumerate(((488,1671),(2060,3244))):
        edges = BOUNDARY[column]
        # Inner vertical boundaries in the D grid.
        ink = (c[3289:4425,start:stop,0]<55).mean(axis=0)>.3
        if [(a+b)/2+start for a,b in runs(ink) if b>a]!=edges[1:-1]:
            raise ValueError("Grid changed.")
        for (y1,y2),yd in zip(((1995,2359),(2388,2680),(2750,3100)),(3287,3663,4052)):
            r,g,b = (p.astype("i2") for p in c[y1:y2,start:stop].transpose(2,0,1))
            red = arrows((r>210)&(g<40),start)
            green = arrows((g>r+18)&(g>b+18)&(g<92),start)
            bits = ""
            for a,b in zip(edges,edges[1:]):
                block = c[yd+25:yd+350,int(a)+14:int(b)-14,:]
                bits += str(int(block[:,:,0].mean()>block[:,:,1].mean()))
            found.append((bits,red,green))
    if found!=ROWS:
        raise ValueError(("Check marks manually",found))
    # Positional check. Compare each C strip to all six D strips after
    # brightness normalization. Sampling avoids sector borders.
    def sample(y,x,off=0,dy=0):
        cols = np.arange(10)[:,None]*118 + np.arange(32,90,11)
        return lum[(y+dy+np.arange(36,335,6))[:,None],x+off+cols.ravel()].astype(float)
    def norm(a):
        a = a-a.mean()
        return a/(a*a).sum()**0.5
    offsets = tuple(product(range(-16,17,4),range(-16,17,2)))
    scans = list(product((485,2058),(1986,2366,2746)))
    grid = list(product((485,2058),(3287,3663,4052)))
    sources = [norm(sample(y,x)) for x,y in scans]
    scores = [[] for _ in scans]
    for x,y in grid:
        candidates = [norm(sample(y,x,dx,dy)) for dx,dy in offsets]
        for i,a in enumerate(sources):
            scores[i].append(max((float((a*b).sum()),dx,dy)
                                 for b,(dx,dy) in zip(candidates,offsets)))
    for i,row in enumerate(scores):
        same = row[i]
        other = max(row[:i]+row[i+1:])
        print("Scan",i+1,"expected vs next",round(same[0],3),round(other[0],3),
              "best dx,dy",same[1:])
        if same[0]<=other[0]:
            raise ValueError("Check row correspondence.")


if __name__=="__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--tiff",type=Path,help="Optional original pone.0063002.s004.tif")
    args = parser.parse_args()
    if args.tiff is not None:
        inspect(args.tiff)
    if counts(ROWS)!=(40,[10,6],[10,2]):
        raise SystemExit("Check graphic co-location.")
    disc = Q(1941+2101,2)
    score = 64+35*(disc/1695)**2+300*Q(10,16)+40*Q(3,2)
    print("PASS. Structural sectors overlap 10/10 red and 2/6 green arrowheads.")
    print("Illustrative weighted sum",round(float(score),3))
