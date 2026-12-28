"""Scales in a related chronic study. Group-level week 0, not trace identity."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import argparse
import hashlib

# Figure 3A, p6 Im4 3417 x 4487 JPEG. y from top, zero based.
# Top tick (200/400), zero tick, approximate week-0 center of group marker.
ROWS = [
    ((113.5,541.5,259),(102.5,542,239.5)),
    ((643,1085.5,819.5),(633,1089.5,768.5)),
    ((1190,1638,1355),(1186.5,1638,1367.5))
]


def vals(triplet, height, radius):
    for ds in product((-radius,radius),repeat=3):
        h,z,m = [Q(p)+d for p,d in zip(triplet,ds)]
        yield height*(z-m)/(z-h)


def reference(a,b,k):
    av,bv = list(vals(a,200,k)),list(vals(b,400,k))
    return (min(av),max(av),min(bv),max(bv),min(bv)-max(av),max(bv)-min(av))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--pdf",type=Path)
    args = p.parse_args()
    if args.pdf and hashlib.sha256(args.pdf.read_bytes()).hexdigest() != (
        "a7640ff9063ec49623dbf7c813ebc671713bcafa9d2ee3fac068df696de0c2c4"):
        raise ValueError("Unexpected article version")
    for i,(a,b) in enumerate(ROWS,1):
        for k in (0,3,6):
            z = reference(a,b,k)
            if min(z)<90 or max(z)>300:
                raise ValueError("Recheck coordinates")
            print(i,k,"px   a, b, P   ",*[f"{float(x):.3f}" for x in z])
