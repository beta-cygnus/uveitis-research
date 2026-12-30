"""One retrospective displacement test on Chen et al. rat printouts 30 and 33."""
import argparse
from fractions import Fraction as Q
from pathlib import Path
from itertools import product

from melbourne import require
from repeat import check_reports, records_at, fit

# Fixed crop. Origin upper left, x rightward, y downward.
MARKS = {30: (173, 301), 33: (100, 337)}
LEVELS = (80, 100, 120, 140, 160, 180)
# Minimum and maximum y in the connected component. Every x is represented.
BANDS = {
    30: [(291, 312), (291, 313), (291, 313), (290, 313), (290, 314), (290, 314)],
    33: [(326, 347), (326, 347), (326, 347), (325, 348), (325, 348), (325, 348)],
}


def inspect(path, page):
    data = path.read_bytes()
    header = b"P5\n640 617\n255\n"
    require(data.startswith(header) and len(data) == len(header)+640*617)
    pixels = data[len(header):]
    x, y = MARKS[page]
    for cutoff, bounds in zip(LEVELS, BANDS[page]):
        ink = {(i, j) for i in range(x-17, x+18) for j in range(y-50, y+36)
               if pixels[640*j+i] < cutoff}
        layer = {(x, y)}
        require(layer <= ink)
        seen = set()
        while layer:
            seen.update(layer)
            layer = {(i+a, j+b) for i, j in layer for a, b in product((-1, 0, 1), repeat=2)}
            layer = (layer & ink)-seen
        cols, rows = zip(*seen)
        require(len(set(cols)) == 35 and (min(rows), max(rows)) == bounds)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--crops", type=Path, help="directory with window-30.pgm and window-33.pgm")
    args = parser.parse_args()
    if args.crops:
        for page in MARKS:
            inspect(args.crops / f"window-{page}.pgm", page)
    d, _ = check_reports()
    require([d[5, day]["page"] for day in (12, 20)] == [30, 33])
    a, b, x, y = pair = records_at(d, 5, "R")
    g, u = fit(pair)
    require(u < 0)
    # Smallest possible error requirement at half a last printed digit.
    # g=(y-x)/(b-a) is positive. (g*a-x)/(1+g) increases in a and g,
    # decreases in x. Simultaneous extreme a low, b high, x high, y low.
    q = Q(1, 20)
    h = (y-x-2*q)/(b-a+2*q)
    need = (h*(a-q)-(x+q))/(1+h)
    require(min(-v/(1+r) for r, v in
                (fit([s+w for s, w in zip(pair, eps)])
                 for eps in product((-q, q), repeat=4))) == need)
    # Earlier correction must be a move upwards, later downwards, to
    # provide -u = delta1 - g*delta0. Include even the mark's crossbars.
    early = MARKS[30][1]-min(low for low, high in BANDS[30])
    late = max(high for low, high in BANDS[33])-MARKS[33][1]
    require(early == late == 11 and Q(7, 2)*4+2 <= 17)
    allowed = Q((max(early, late)+2)*100, 88)
    require(allowed < need <= Q((max(early, late)+3)*100, 88))
    print("PASS per-visit uV, nominal required", float(-u/(1+g)), "rounding minimum", float(need),
          "display allowance", float(allowed), "verified crops" if args.crops else "stored bounds only")


if __name__ == "__main__":
    main()
