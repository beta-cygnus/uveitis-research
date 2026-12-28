"""Conditional Fig. 1K counterexamples. Only three highest labeled strengths.

The input summaries are manual readings of the open-access chart in Chu et al.
(2016), doi:10.1242/dmm.022475, CC BY 3.0. See README.md for calibration.
"""
from argparse import ArgumentParser
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from math import sqrt
from pathlib import Path

# Twice the plotted vertical distances in pixels, to retain half-pixels.
# Columns: n, three marker heights above zero, three error-bar half-lengths.
CHART = {"LPS": (6, (185, 188, 191), (43, 46, 51)),
         "PBS": (4, (206, 209, 209), (33, 30, 32))}
DIGEST = "e87601945665a9660ba099eabc4fd0f544d40013a545933b055a7c5debcb306b"


def positive(a, b, t):
    """Exact sign test for a + b sqrt(t) > 0 with t positive."""
    if b == 0:
        return a > 0
    if b > 0:
        return a >= 0 or a*a < b*b*t
    return a > 0 and a*a > b*b*t


def check_chart(n, m, d, radius, sem=False):
    """Certify all-pass and none-pass examples throughout the uncertainty box."""
    if n % 2 or n < 2 or radius < 0 or min(d) <= 2*radius:
        raise ValueError("Need even n and strictly positive dispersion.")
    r = 2*radius
    t = F(n-1) if sem else F(n-1, n)
    # Half of the records have each sign at each strength. The two levels are
    # m +/- d*sqrt(t). Their sample SD squared is n*t*d^2/(n-1).
    if n*t/(n-1) != (n if sem else 1):
        raise ValueError("Incorrect moment scaling.")
    for mu, sd in zip(m, d, strict=True):
        if not positive(mu-r, -sd-r, t):
            raise ValueError("Record may not be positive.")

    def bounds(signs, i, direction):
        # direction is -1 for the smallest possible peak, +1 for the largest.
        return (m[i]+direction*r, signs[i]*d[i]+direction*r)

    def violation(signs, i, j, worst):
        # At e=0.10 earlier-in-strength peak u and later v conflict if 9u > 11v.
        a, b = bounds(signs, i, worst)
        c, f = bounds(signs, j, -worst)
        return positive(9*a-11*c, 9*b-11*f, t)

    pairs = tuple(combinations(range(3), 2))
    def stable(sign):
        return not any(violation((sign,)*3, i, j, 1) for i,j in pairs)

    def alternating(sign):
        return any(violation((sign,-sign,sign), i, j, -1) for i,j in pairs)

    return all(stable(s) for s in (-1,1)), all(alternating(s) for s in (-1,1))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--image", type=Path, help="Verify optional source JPEG bytes only.")
    args = parser.parse_args()
    if args.image and sha256(args.image.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unrecognized image edition.")
    if positive(-1,1,F(1)) or positive(1,-1,F(1)) or not positive(-1,1,F(2)):
        raise ValueError("Sign tests failed.")
    for code, (n,m,d) in CHART.items():
        if tuple(sorted(m)) != m:
            raise ValueError("Nominal group profile fails order.")
        for sem in (False, True):
            if check_chart(n,m,d,0,sem) != (True,True):
                raise ValueError("Nominal witness failed.")
        ok = [r for r in range(4) if check_chart(n,m,d,r) == (True,True)]
        if ok != {"LPS":[0,1,2,3], "PBS":[0,1]}[code]:
            raise ValueError("Reading sensitivity changed.")
        # Illustrative sample-SD endpoints. All decisions above are exact.
        bands = [(round((x-y*sqrt((n-1)/n))/2,2),
                  round((x+y*sqrt((n-1)/n))/2,2)) for x,y in zip(m,d)]
        print(code, "low/high peaks in pixels", bands)
        print(f"  0 or {n} of {n} pass. SD certificates at pixel radii {ok}.")
    print("PASS identical column summaries, opposite ordering outcomes.")


if __name__ == "__main__":
    main()
