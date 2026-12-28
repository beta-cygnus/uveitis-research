"""Synthetic feasibility certificates. No identified units, fitted probabilities or raw data."""
from fractions import Fraction as F
from math import isqrt, log
import argparse


N = 8
# Six columns per wave: earlier low, mid, high, then later low, mid, high.
# Nominal bar heights and sample SD lengths in pixels. Figure 7A PBS, dark.
A = ((97.5, 199.5, 281.5, 61.5, 109.5, 202.5), (44, 63, 67, 26, 45, 57))
B = ((193, 250, 372, 142, 155, 206), (32, 61, 57, 38, 35, 35))
FACTORS = {"e": F(1,200), "d": F(1,20), "u": F(1,2)}
# Only the b wave is varied. Offsets are (bar row, cap row), positive down.
OFFSETS = {
    "edduuuuu": {},
    "dddduuuu": {},
    "eeuuuuuu": {0: (1,-1), 4: (-1,-1)},
    "ddduuuuu": {0: (2,2), 1: (2,-2), 4: (-2,-2), 5: (-2,2)},
}

# Integer directions for four invented eight-unit arrays. Each row below
# seeds one column, not one unit. Its own mean and SD are discarded.
SEEDS = {
    "edduuuuu": (
        (
            (157, 152, 66, 34, 95, 85, 125, 65),
            (191, 231, 307, 156, 133, 258, 194, 126),
            (319, 348, 311, 316, 141, 270, 315, 231),
            (39, 34, 58, 30, 91, 81, 97, 61),
            (43, 147, 62, 80, 125, 131, 177, 110),
            (124, 212, 284, 171, 137, 266, 198, 227),
        ),
        (
            (254, 210, 209, 145, 186, 177, 186, 178),
            (272, 293, 370, 206, 194, 257, 215, 194),
            (407, 426, 380, 405, 247, 359, 404, 347),
            (97, 86, 117, 140, 182, 173, 168, 174),
            (103, 126, 121, 149, 190, 181, 190, 182),
            (135, 214, 213, 210, 198, 261, 219, 198),
        ),
    ),
    "dddduuuu": (
        (
            (128, 165, 82, 33, 93, 81, 140, 58),
            (180, 224, 308, 190, 130, 259, 185, 120),
            (319, 346, 312, 316, 139, 272, 314, 233),
            (67, 25, 63, 25, 89, 77, 93, 54),
            (78, 152, 78, 29, 126, 133, 165, 116),
            (139, 210, 288, 161, 135, 268, 192, 228),
        ),
        (
            (203, 247, 220, 141, 179, 191, 192, 171),
            (269, 291, 358, 275, 187, 241, 200, 179),
            (407, 427, 381, 405, 247, 359, 403, 347),
            (116, 84, 125, 109, 175, 175, 185, 167),
            (120, 125, 129, 118, 183, 195, 196, 175),
            (207, 251, 224, 144, 191, 245, 204, 182),
        ),
    ),
    "eeuuuuuu": (
        (
            (1395, 1750, 581, 444, 931, 845, 1169, 684),
            (1967, 2380, 2952, 1495, 1324, 2623, 2011, 1208),
            (3226, 3519, 2968, 3196, 1432, 2674, 3183, 2323),
            (259, 321, 573, 436, 923, 837, 895, 676),
            (267, 1468, 1518, 751, 1040, 1315, 1533, 868),
            (1369, 1730, 2960, 1766, 1424, 2648, 2019, 2284),
        ),
        (
            (2468, 2458, 1709, 1624, 1804, 1750, 1798, 1748),
            (3204, 3606, 2566, 2096, 1966, 2464, 2163, 1935),
            (4070, 4264, 3805, 4050, 2472, 3590, 4041, 3468),
            (847, 849, 1415, 1482, 1797, 1742, 1488, 1740),
            (945, 1060, 1716, 1631, 1811, 1757, 1805, 1755),
            (1582, 1659, 2574, 2104, 1974, 2472, 2171, 1943),
        ),
    ),
    "ddduuuuu": (
        (
            (783, 1659, 1320, 1147, 547, 1226, 325, 793),
            (3096, 2128, 2535, 1276, 1594, 1246, 1962, 2122),
            (3106, 2148, 2623, 3622, 3236, 1753, 3535, 2497),
            (478, 500, 399, 1096, 536, 816, 315, 778),
            (488, 1431, 665, 1157, 802, 1236, 1084, 1896),
            (3086, 1706, 2217, 1816, 1623, 1256, 2009, 2487),
        ),
        (
            (2611, 1767, 1966, 1936, 1653, 1579, 1773, 1995),
            (3268, 2926, 3433, 2169, 2102, 1599, 2279, 2064),
            (3289, 3392, 3594, 4355, 4214, 3207, 4569, 3141),
            (1189, 1149, 945, 1926, 1268, 1277, 1621, 1985),
            (1310, 1238, 1027, 1946, 1663, 1589, 1783, 2004),
            (2621, 1777, 1975, 2182, 2112, 1609, 2289, 2074),
        ),
    ),
}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def lower_bounds(px):
    """Necessary k for all q positive, and with q >= .01 for all units.

    Conservative relaxation. A difference of two means changes by at most
    2*px (common zero). Each SD may move by 2*px independently.
    """
    am = A[0]
    bm, bs = B
    check(am[4]-am[0] > 2*px and bm[0]-bm[4] > 2*px, "Common shift not ruled out")
    d = bm[0]-bm[4]-2*px
    sd = bs[0]+bs[4]+4*px
    d2 = bm[1]-bm[4]-2*px
    sd2 = bs[1]+bs[4]+4*px
    budget = N*(bm[5]-bm[0]+2*px)
    first, second = [], []
    for k in range(N+1):
        h = N-k
        spread2 = F((N-1)*k*h,N)
        if (h*d)**2 <= sd**2 * spread2:
            first.append(k)
            if max(0,h*d2-budget)**2 <= sd2**2 * spread2:
                second.append(k)
    return min(first), min(second)


def perturbed(offsets):
    m, s = map(list, B)
    for j,(bar,cap) in offsets.items():
        m[j] -= bar
        s[j] += bar-cap
    return m,s


def column(direction, mean, sd):
    """Exact values mean + d_i*sqrt(rad), enclosed by rational intervals."""
    check(len(direction)==N and sd>0, "Bad column")
    d = [N*v-sum(direction) for v in direction]
    ss = sum(t*t for t in d)
    check(ss>0, "Constant direction")
    rad = F((N-1)*sd**2, ss)
    check(sum(d)==0 and rad*ss/(N-1)==sd**2, "Moment identity")
    scale = 10**12
    # Integer square root of the floor gives the floor of the square root.
    floor = isqrt(rad.numerator*scale**2//rad.denominator)
    lo,hi = F(floor,scale),F(floor+1,scale)
    check(lo**2<=rad<hi**2, "Root enclosure")
    return [tuple(sorted((F(mean)+v*lo,F(mean)+v*hi))) for v in d]


def enclosures(code):
    q = tuple(FACTORS[t] for t in code)
    check(len(q)==N and min(q)>0, "Unit count")
    for source,(means,sds) in zip(SEEDS[code],(A,perturbed(OFFSETS[code])),strict=True):
        cols = [column(v,m,s) for v,m,s in zip(source,means,sds,strict=True)]
        check(len(cols)==6, "Visit columns")
        yield q,cols


def certificate(code, show=False):
    """One factor per unit for both waves. Certify strict order and K=1."""
    largest = 0.
    for wave,(q,cols) in zip(("a","b"),enclosures(code),strict=True):
        for i,r in enumerate(q):
            inputs = (1,10,100,r,10*r,100*r)
            row = [c[i] for c in cols]
            knots = sorted(zip(inputs,row,strict=True))
            check(knots[0][1][0]>0, "Nonpositive")
            for (u,(lo,hi)),(v,(low,high)) in zip(knots,knots[1:]):
                check(u<v and hi<low, "Non-increasing response")
                check(high*u < lo*v, "Log-slope cap exceeded")
                # Only the displayed slope approximation uses floating point.
                largest = max(largest,log((low+high)/(lo+hi))/log(F(v,u)))
            if show:
                print("SYNTHETIC",wave,i+1,str(r),*(f"{float((l+h)/2):.5f}" for l,h in row))
    return largest


def main(show):
    check(SEEDS.keys()==OFFSETS.keys(), "Scenario set")
    check(lower_bounds(0)==(3,4) and lower_bounds(3)==(2,3), "Lower bounds")
    print("Synthetic only. Code, largest pixel offset, q<.1, q<.01, max log slope (approx.)")
    for code in SEEDS:
        q = [FACTORS[v] for v in code]
        peak = max((abs(z) for pair in OFFSETS[code].values() for z in pair),default=0)
        count = sum(v<F(1,10) for v in q)
        below = sum(v<F(1,100) for v in q)
        restricted = int(below==0)
        check(count==lower_bounds(3 if peak else 0)[restricted],"Failed to attain bound")
        slope = certificate(code,show)
        print(code,peak,count,below,f"{slope:.6f}")
    print("PASS 4 constructions, 12 means and 12 sample SDs each, common unit factors, K=1.")


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show",action="store_true",help="show synthetic responses, rounded for display only")
    main(parser.parse_args().show)
