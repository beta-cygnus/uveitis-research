"""A two-visit obstruction independent of the multi-eye search. Fractions in microvolts."""
from argparse import ArgumentParser
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def check(ok, why):
    if not ok:
        raise ValueError(why)


def edges(data, reading, pixels):
    def boxes(wave, week):
        row = data[wave, "A", week]
        h = 2*pixels*row[0]
        return [(x-h, x+h) for x in row[1+reading]]

    x8, y8 = boxes("a", 8), boxes("b", 8)
    x10, y10 = boxes("a", 10), boxes("b", 10)
    check(all(len(v) == 10 for v in (x8,y8,x10,y10)), "marker count")
    m = max(lo for lo,hi in x10)
    n = max(hi for lo,hi in y10)
    M = -min(lo for lo,hi in x8)
    N = -max(hi for lo,hi in y8 if hi < 0)
    H = max(hi for lo,hi in x8)
    P = min(lo for lo,hi in y8 if lo > 0)
    check(all(hi <= -N or lo >= P for lo,hi in y8), "ambiguous week-8 b")
    check(M > N > m > n > 0 and P > max(m,H), "wrong inequality domain")
    check(any(lo <= 0 <= hi for lo,hi in x8), "week-8 a box containing zero needed")
    return m,n,M,N,P


def trajectory(t, pairs, C, U):
    """One positive baseline pair across the supplied dates. Ordered tuples are x,y,z,u."""
    check(0 < t < 1, "nonpositive reference")
    S = C + (U+1)/min(t,1-t)
    A, B = S*t, S*(1-t)
    for x,y,z,u in pairs:
        g = 1+z/S
        check(g > 0 and abs(g-1)*(A+B) <= C and abs(u) <= U, "outside envelope")
        check(g*A+u == A+x > 0 and g*B+u == B+y > 0, "center or box witness")


def centers(data, reading, U):
    # Deliberately relax the cross-visit ratio. Use every original coordinate once.
    maxima = []
    for w in (8,10,12):
        xs,ys = (sorted(data[k,"A",w][1+reading]) for k in "ab")
        terms = []
        for x,y in zip(xs,ys):
            u = -U if (x+U)*(y+U) > 0 else U
            z = x+y-2*u
            check(z != 0, "unexpected zero")
            trajectory((x-u)/z, [(x,y,z,u)], 300, U)
            terms.append(abs(z))
        maxima.append(max(terms))
    return maxima


def contrast(data, reading, pixels):
    m,n,M,N,P = edges(data,reading,pixels)
    # (m+U)(N-U) > (M-U)(n+U). Both denominators positive for U<=m.
    k = m+M-N-n
    check(k > 0, "crossing slope")
    cut = (m*N-M*n)/k
    check(cut > 0, "crossing sign")

    def limits(u):
        return (m+u)/(m+n+2*u), (M-u)/(M+N-2*u)

    if pixels == 4:
        check(cut == Q(136836656596700,6009976917553) < m, "four-pixel boundary")
        low, high = limits(cut)
        check(low == high, "equality")
        # Equality joins only one pair of slots, with u=-cut on both visits.
        trajectory(low,[(-M,-N,2*cut-M-N,-cut),(m,n,m+n+2*cut,-cut)],85,cut)
        result = "U < "+str(cut)
    else:
        check(pixels == 2 and m == Q(80300,2447) < cut, "two-pixel boundary")
        check(limits(m)[0] > limits(m)[1], "strict separation at m")
        # For 0 < e <= 1 and U=m+e, use t=e/(m-n+2e). The largest
        # magnitudes of z and the week-8 |u| on this range occur at e=1.
        d = m-n
        check(P/d < m and max(P*(1+2/d), d+2) < 40, "uniform upper bounds")
        for e in (Q(1),Q(1,10**6)):
            trajectory(e/(d+2*e), [(0,P,P*(1+2*e/d),-e*P/d),(m,n,-d-2*e,m+e)],40,m+e)
        result = "U <= "+str(m)
    print(f"Reading {reading}, +/-{pixels} px, contradiction for every C when {result}")
    for u in (20,25):
        lo,hi = limits(u)
        check((lo > hi) == (pixels == 2 or u == 20), "illustrative setting")
        lo_floor = (10**6*lo)//1
        hi_ceil = -((-10**6*hi)//1)
        print(f"  U={u}, t10 >= 0.{lo_floor:06d}, t8 <= 0.{hi_ceil:06d} (outward)")


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--root",type=Path,default=HERE.parents[2])
    root = cli.parse_args().root.resolve()
    sys.path.insert(0,str(root/"validation"/"next"/"shayan"))
    from trough import data
    source = data(root)
    for reading in (1,2):
        for U in (20,25):
            worst = centers(source,reading,U)
            # Integer ceiling of a positive rational, never nearest rounding.
            upper = [-(-v.numerator//v.denominator) for v in worst]
            check(upper == ([241,263,287-reading] if U == 20 else [231,253,277-reading]),
                  "center limits")
            print(f"Reading {reading}, U={U}, separate center fits, |z| <= {upper}")
        for pixels in (2,4):
            contrast(source,reading,pixels)
    print("PASS both readings. Endpoint examples outside the exclusion address one trajectory only.")


if __name__ == "__main__":
    main()
