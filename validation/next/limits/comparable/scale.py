"""Figure 1B red control trace. All coordinates are zero-based, positive down."""
import argparse
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path

# Image size, SHA256, 1.2 mV and 0 mV ticks, trace reference, trough and peak.
IMAGES = [
    ((808,502), "63cb0053f0f20ca9327f10bf7abf341a562ff1f79c60e1a2dc0641b8aca7dd84",
     (273,368,367,404,292)),
    ((698,424), "aa997f8ce40b1fa07567f1a7a3f94635dad347f8ee2f9b83a68bad1aaad9e4c0",
     (229,313,313,345,246)),
]


def check(ok):
    if not ok:
        raise ValueError("Figure or calculation mismatch")


def check_image(path, i):
    from PIL import Image
    size, digest, values = IMAGES[i]
    check(sha256(path.read_bytes()).hexdigest() == digest)
    im = Image.open(path).convert("RGB")
    check(im.size == size)
    px = im.load()
    ticks = (273,320,368,415) if i == 0 else (229,271,313,355)
    for y in ticks:
        left = (90 if y == 368 else 89) if i == 0 else 74
        right = 93 if i == 0 else 79
        def ink(row):
            return sum(255-px[x,row][0] for x in range(left,right))
        check(max(range(y-2,y+3), key=ink) == y)
    xs = (109,169,251) if i == 0 else (94,146,219)
    for x,y in zip(xs,values[2:]):
        def red(row):
            r,g,b = px[x,row]
            return r - (g+b)//2
        check(max(range(y-5,y+6), key=red) == y and red(y) >= 80)


def magnitudes(coords):
    high,zero,ref,trough,peak = coords
    check(high < peak < ref < trough)
    scale = F(1200,zero-high)
    a = scale*(trough-ref)
    b = scale*(trough-peak)
    return a,b,b-a


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--v1", type=Path, help="Original author manuscript Figure 1 JPEG")
    parser.add_argument("--v2", type=Path, help="Published version Figure 1 JPEG")
    args = parser.parse_args()
    for i,(_,_,coords) in enumerate(IMAGES):
        path = (args.v1,args.v2)[i]
        if path:
            check_image(path,i)
        print(f"Version {i+1}, a, b, b-a in uV")
        for r in (0,2,4):
            ranges = [sorted({x-r,x+r}) for x in coords]
            cols = zip(*(magnitudes(c) for c in product(*ranges)))
            print(f"  +/-{r} px", *(f"{float(min(v)):.1f}..{float(max(v)):.1f}" for v in cols))
        a,b,p = magnitudes(coords)
        check(450 < a < 470 and 1400 < b < 1420 and 940 < p < 960)
    print("PASS one displayed curve, two versions")


if __name__=="__main__":
    main()
