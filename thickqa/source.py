"""Optional source check on the original PMC raster. Requires NumPy and Pillow."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from PIL import Image
import numpy as np
from replay import read, PANELS, DOTS, SCALE

SHA = "9509a4759a60babcce331288aa4d2b93684d3c2a751c4c3c0df749ab64f60beb"


def both(a, b):
    return [s*i for i in range(a, b+1) for s in (-1, 1)]


# x origin for the bar, upper and lower cap sampling windows (y1, y2,
# x offsets from origin). Select unobscured strips after visual inspection.
WINDOWS = [
    (596, (820, 822, both(3,4)), (849, 852, both(9,13))),
    (771, (813, 816, both(7,13)), (851, 853, both(3,4))),
    (976, (802, 805, both(7,13)), (828, 830, [-6,-5,-4,-3])),
    (1150, (781, 783, both(7,13)), (811, 813, both(7,13))),
    (1360, (811, 813, both(8,13)), (847, 849, both(3,4))),
    (1532, (795, 798, both(8,13)), (810, 812, both(8,13)))
]
# Axis x, approximate tick pixel centers and tick values in micrometers.
TICKS = [
    (537, [693,772,851,930], [15,10,5,0]),
    (917, [695,753,812,871,930], [15,10,5,0,-5]),
    (1303, [694,733,772,812,851,890,930], [20,15,10,5,0,-5,-10])
]


def centroid(img, x, header, background):
    start, end, offsets = header
    yy = np.arange(start, end+1)
    gray = img[yy[:,None], x+np.asarray(offsets)[None,:]]
    weight = np.maximum(0, background-gray).mean(axis=1)
    return round(float(np.average(yy, weights=weight)), 4)


def slope(img, week):
    x, ys, values = TICKS[week]
    ticks = [centroid(img, x, (y-2,y+2,range(-7,-2)), 255) for y in ys]
    px, zero = np.polyfit(values, ticks, 1)
    return round(float(zero),5), round(float(-px),5)


def detect(img, xc, radius):
    # Disk-mean minima. All disk centers in [xc-40, xc+40] x [691,932].
    window = np.lib.stride_tricks.sliding_window_view
    y, x = np.mgrid[-6:7,-6:7]
    support = x*x + y*y <= radius*radius
    source = img[685:939,xc-46:xc+47]
    mean = window(source, (13,13))[:,:,support].mean(axis=2)
    minima = np.min(window(np.pad(mean, 3, constant_values=255), (7,7)), axis=(2,3))
    candidates = [(int(i)+691, int(j)+xc-40, float(mean[i,j]))
                  for i, j in zip(*np.where(mean == minima))]
    # Keep one deterministic center in any plateau.
    chosen = []
    for i, j, d in sorted(candidates, key=lambda v:(v[2],v[0],v[1])):
        if d > 44:
            return sorted(chosen), d
        if not any(max(abs(r-i),abs(c-j))<=3 for r,c,_ in chosen):
            chosen.append((i,j,d))
    raise ValueError("No discarded minimum.")


def measure(webp):
    if sha256(webp.read_bytes()).hexdigest() != SHA:
        raise ValueError("Wrong Fig. 3 WEBP bytes.")
    with Image.open(webp) as src:
        if src.size != (1599,969):
            raise ValueError("Unexpected figure size.")
        img = np.asarray(src.convert("L"), dtype=float)
    drows, srows = [], []
    for k, (panel,(xc,top,bot)) in enumerate(zip(PANELS, WINDOWS)):
        upper = centroid(img,xc,top,255)
        lower = centroid(img,xc,bot,128)
        zero, step = slope(img,k//2)
        points, rejected = detect(img,xc,4.55)
        changes = [0]*len(points)
        for radius in (4.0,5.2):
            alternatives, _ = detect(img,xc,radius)
            if len(points) != len(alternatives):
                raise ValueError("Location count sensitivity changed.")
            for i,(y,x,_) in enumerate(points):
                d = min(max(abs(y-r),abs(x-c)) for r,c,_ in alternatives)
                changes[i] = max(changes[i],d)
        for i,(y,x,gray) in enumerate(points,1):
            drows.append([panel,i,x,y,round(gray,2),changes[i-1]])
        srows.append([panel,zero,step,upper,lower,round(rejected,2)])
    return drows, srows


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("webp",type=Path)
    dots, scale = measure(cli.parse_args().webp)
    for spec, rows in ((DOTS,dots), (SCALE,scale)):
        if read(spec) != [list(map(str,r)) for r in rows]:
            raise SystemExit("Measurement mismatch. Check image decoder and source.")
    print("PASS. Source hash, 54 disk locations, 3 radii, 3 axes and 12 cap centroids.")
