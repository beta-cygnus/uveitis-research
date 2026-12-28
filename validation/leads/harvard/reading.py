"""Re-read PBS bars and SDs in Fig 7A, DOI 10.1371/journal.pone.0227524.g007.

Select TIFF original image on the publisher's figure page. With Python 3 and
Pillow, run python -B reading.py g007.tif. Uses only the supplied file. The
hard-coded strips apply to that specific native image. Nominal displacements
of 3 pixels are an analyst sensitivity test, not a statistical interval.
"""
from argparse import ArgumentParser
from hashlib import sha256
from itertools import groupby, product
from pathlib import Path
from PIL import Image

HASH = "a8faa0d4601c566999c29f14b2402fc1a97dcfe9b075f0545f75cc96dde418f9"

def runs(im, x, xlast, y0, ylast, n, threshold):
    rows = (y for y in range(y0, ylast + 1)
            if sum(im.getpixel((i, y)) < threshold for i in range(x, xlast + 1)) >= n)
    for _, run in groupby(enumerate(rows), lambda pair: pair[1] - pair[0]):
        yy = [y for i, y in run]
        yield yy[0], yy[-1]

def read(im, rowspec, threshold=128):
    _, tick, xcenters, low = rowspec
    ticks = [sum(b)/2 for b in runs(im, *tick, 7, threshold)]
    if len(ticks) != 5:
        raise ValueError("Unexpected number of ticks")
    data = []
    for i,x in enumerate(xcenters):
        # Bottom three substantial marks for hollow bars are cap, top and axis.
        # For filled bars the last run extends from their top edge through the axis.
        band = list(runs(im, x-16, x+16, low, int(ticks[-1])+4, 18, threshold))
        cap, bar = (band[:-1] if i%2 else band)[-2:]
        capmid = sum(cap)/2
        # Give the filled top stroke the same nominal 6-px width as hollow tops.
        mid = sum(bar)/2 if i%2 else bar[0] + 2.5
        if not capmid < mid < ticks[-1]:
            raise ValueError("Unresolved stroke order")
        data.append((mid, capmid))
    return ticks, data

def limits(func):
    vals = [func(*r) for r in product((-3,3),repeat=3)]
    return f"{min(vals):.2f}-{max(vals):.2f}"

def report(im, label, spec):
    ticks, data = read(im, spec)
    z = ticks[-1]
    span = z-ticks[0]
    scale = spec[0]
    print(f"{label}-wave, tick rows {ticks}")
    print("dB stage mean_row cap_row mean_uV range SD_uV range")
    for i, (mean,cap) in enumerate(data):
        val, sd = (z-mean)*scale/span, (mean-cap)*scale/span
        print((-20,-10,0,10)[i//2],('pre','late')[i%2], mean, cap,
              f"mean {val:.2f}",limits(lambda a,b,c: (z+a-mean-b)*scale/(span+a-c)),
              f"SD {sd:.2f}", f"{(mean-cap-6)*scale/(span+6):.2f}-{(mean-cap+6)*scale/(span-6):.2f}")
        if i%2:
            pre=data[i-1][0]
            print(f"drop {100*(mean-pre)/(z-pre):.2f}%",limits(lambda a,b,c: 100*(mean+a-pre-b)/(z+c-pre-b)))
    for t in (92,164):
        ticks2, data2 = read(im, spec, t)
        p = ticks + [row for pair in data for row in pair]
        q = ticks2 + [row for pair in data2 for row in pair]
        print(t, "max displacement in px", max(abs(a-b) for a,b in zip(p,q)))

if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path, help="Publisher's unmodified Figure 7 TIFF")
    path = parser.parse_args().original
    if sha256(path.read_bytes()).hexdigest() != HASH:
        parser.error("Expected original TIFF for Figure 7, DOI 10.1371/journal.pone.0227524.g007")
    with Image.open(path) as original:
        im = original.convert("L")
    report(im, 'b', (400, (1035,1045,80,575), [1105,1171,1283,1350,1462,1531,1643,1710],130))
    report(im, 'a', (200, (144,153,128,592), [209,272,377,439,543,606,712,775],220))
