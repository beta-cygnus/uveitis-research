"""Ward Fig. 4.4, printed p. 125. Small exact moment screen and synthetic witnesses."""
from fractions import Fraction as F
from math import ceil, floor, sqrt

# PDF p. 150, /Meta389. Score-zero centre 46.926, one score unit 48 pt.
# Numerators in thousandths of a point. Both error bars are half-heights.
OBS = {35: (F(115450-46926, 48000), F(9720, 48000)),
       67: (F(166930-46926, 48000), F(13920, 48000))}


def moments(n, t, cap, day):
    """Necessary integer (sum, sum of squares) pairs for the four-grade totals."""
    m, e = OBS[day]
    k = 4*cap
    first = max(0, ceil(4*n*(m-t)))
    last = min(k*n, floor(4*n*(m+t)))
    for s in range(first, last+1):
        a, r = divmod(s, n)
        b, l = divmod(s, k)
        lo = max((n-r)*a*a + r*(a+1)**2, ceil(F(s*s,n) + 16*n*(n-1)*(e-t)**2))
        hi = min(b*k*k + l*l, floor(F(s*s,n) + 16*n*(n-1)*(e+t)**2))
        yield from ((s, q) for q in range(lo+(lo-s)%2, hi+1, 2))


# Each map assigns a four-grade total to its multiplicity. Fully artificial.
WITNESSES = {
    12: {35: {4:3, 5:7, 8:1, 14:1}, 67: {6:5, 7:1, 13:1, 14:5}},
    14: {35: {4:7, 5:3, 6:2, 11:1, 14:1}, 67: {5:4, 6:2, 10:1, 14:7}},
    21: {35: {4:17, 10:1, 14:3}, 67: {4:6, 5:3, 7:1, 14:1, 15:10}},
    24: {35: {4:20, 12:1, 13:1, 16:2}, 67: {4:5, 5:5, 6:2, 7:1, 16:11}},
}


def verify():
    tight, loose = F(1, 1000), F(1, 100)
    expected = {(tight,4): (28,35,10), (tight,5): (28,64,25),
                (loose,4): (70,41,40), (loose,5): (70,71,70)}
    for (t, cap), target in expected.items():
        a, b = ({n for n in range(8,79) if next(moments(n,t,cap,d), None)}
                for d in (35,67))
        assert (len(a), len(b), len(a&b)) == target
        print(f"Tolerance {float(t)}, grade cap {cap}: counts {target}. Common n passing screen")
        print(sorted(a & b))
    for n, days in WITNESSES.items():
        assert days.keys() == OBS.keys()
        for day, hist in days.items():
            totals = [s for s, freq in hist.items() for _ in range(freq)]
            assert len(totals) == n and min(totals) >= 4 and max(totals) <= 16
            scores = [F(s,4) for s in totals]
            m = sum(scores)/n
            sem2 = sum((x-m)**2 for x in scores)/(n*(n-1))
            observed_m, observed_e = OBS[day]
            for t in (tight, loose):
                good = (abs(m-observed_m) <= t and
                        (observed_e-t)**2 <= sem2 <= (observed_e+t)**2)
                assert good == (t == loose or n != 12 or day != 35)
                pair = (sum(totals), sum(x*x for x in totals))
                assert (pair in moments(n,t,4,day)) == good
            print(f"Witness n={n}, day {day}: mean {float(m):.6f}, SEM {sqrt(sem2):.6f}")


if __name__ == "__main__":
    verify()
