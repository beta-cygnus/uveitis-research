"""Terminal grade bounds from Crabtree et al. (2022) Figures 1 and 3. Stdlib only."""
import argparse
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations, combinations_with_replacement, permutations, product
from pathlib import Path
from statistics import mean, stdev

# Strata follow the left-to-right markers in each panel, never eye identities.
# Observer averages in Figure 3b,c and the day-14 bar top / upper cap in Figure 1.
HIST = (((2, 2, 4, 4), (1.5, 1.5, 2, 3)),) + (((1,)*5, (0, 0, 0, 0, 0.5)),)*2
PIXELS = ((216, 151), (394, 380), (362, 331))
HASH = {
    "fig1.jpg": "34c1cbd6d0b836595da997b157316ed09b44eb5ac44f369d1293a910fc8a2b49",
    "fig3.jpg": "f2f1aa62ff68ec632954b01e8a211b4ab8b8736e3e28f5572ba67d6e7730c841",
}
# Twice the allowed monocular scores. Their sum is four times the rat mean.
EYE = (0, 1, 2, 4, 6, 8)
RIGHT = {r+l: set() for r, l in product(EYE, repeat=2)}
for r, l in product(EYE, repeat=2):
    RIGHT[r+l].add(r)
CUTS = (4, 2, 1)  # clinical grade below 2, below 1, exactly 0
ORIGIN, SCALE = Q(849, 2), Q(837, 4)


def check(ok):
    if not ok:
        raise ValueError("Published summary check failed")


def pathology():
    # Reconcile all four summary statistics per stratum, then enumerate
    # anonymous within-stratum matchings. Point positions do not encode IDs.
    for j, (infil, structural) in enumerate(HIST):
        moments = tuple(round(f(row), 2) for row in (infil, structural) for f in (mean, stdev))
        check(moments == ((3, 1.15, 2, 0.71) if j == 0 else (1, 0, 0.1, 0.22)))
    overlaps = set()
    for order in product(*(set(permutations(s)) for _, s in HIST)):
        pairs = [(a, b) for (infil, _), values in zip(HIST, order) for a, b in zip(infil, values)]
        check(sum(s > 0 for a, s in pairs) == 6)
        check(sum(s == 0 and a == 1 for a, s in pairs) == 8)
        check(sum(s == 0.5 and a == 1 for a, s in pairs) == 2)
        check(sum(s >= 1.5 and a >= 2 for a, s in pairs) == 4)
        overlaps.add(sum(s >= 2 and a == 4 for a, s in pairs))
    check(overlaps == {0, 1, 2})


def candidate_means(n, bar, tol):
    """Enumerate unordered bilateral rat means. y and squared SE in pixel units."""
    for q in combinations_with_replacement(sorted(RIGHT), n):
        total = sum(q)
        # Exclude distant bars with exact integer arithmetic.
        if abs(8*n*(849-2*bar)-837*total) > tol*16*n:
            continue
        y = ORIGIN - SCALE*Q(total, 4*n)
        se2 = SCALE**2 * Q(n*sum(x*x for x in q)-total*total, 16*n*n*(n-1))
        yield q, y, se2


def fits(y, se2, cap, tol, mode):
    if mode == "means only":
        return True
    if mode == "nonzero spread":
        return se2 > 0
    # Compare the upper cap y - SE to its pixel band without taking square roots.
    d = y-cap
    return d+tol >= 0 and max(0, d-tol)**2 <= se2 <= (d+tol)**2


def bounds(q, h, cut):
    # Count below-cut rights, then let the h structural positives overlap
    # them as little or as much as possible within this stratum.
    lo = sum(max(RIGHT[x]) < cut for x in q)
    hi = sum(min(RIGHT[x]) < cut for x in q)
    return max(0, lo+h-len(q)), min(h, hi)


def audit(mode, tol=2):
    sizes, limits = [], []
    for (_, structural), (bar, cap) in zip(HIST, PIXELS):
        h = sum(s > 0 for s in structural)
        profiles = [q for q, y, se2 in candidate_means(len(structural), bar, tol)
                    if fits(y, se2, cap, tol, mode)]
        check(profiles)
        sizes.append(len(profiles))
        rows = []
        for cut in CUTS:
            intervals = [bounds(q, h, cut) for q in profiles]
            result = min(a for a, b in intervals), max(b for a, b in intervals)
            if mode == "SE" and tol == 2:
                # Independent enumeration of every eye orientation and assignment.
                possible = {sum(eyes[i] < cut for i in chosen)
                            for q in profiles for eyes in product(*(RIGHT[x] for x in q))
                            for chosen in combinations(range(len(q)), h)}
                check(possible == set(range(result[0], result[1]+1)))
            rows.append(result)
        limits.append(rows)
    pooled = tuple(tuple(map(sum, zip(*group))) for group in zip(*limits))
    return tuple(sizes), pooled


def verify(raw):
    if raw:
        for name, expected in HASH.items():
            check(sha256((raw/name).read_bytes()).hexdigest() == expected)
    pathology()
    print("PASS Figure 3, 14 observations, six structural scores >0, upper threshold overlap 0 to 2")
    print("mode | tolerance | profiles | clinical <2, <1, =0 among six positives")
    for mode, tol, expected in [
            ("SE", 2, ((3, 1, 1), ((3, 6), (1, 6), (0, 5)))),
            ("SE", 4, ((5, 1, 1), ((3, 6), (1, 6), (0, 6)))),
            ("nonzero spread", 2, ((54, 3, 10), ((2, 6), (0, 6), (0, 6)))),
            ("means only", 2, ((55, 3, 10), ((1, 6), (0, 6), (0, 6))))]:
        sizes, result = audit(mode, tol)
        print(mode, tol, sizes, result, sep=" | ")
        check((sizes, result) == expected)


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--raw", type=Path, help="Optional local directory with fig1.jpg and fig3.jpg")
    verify(args.parse_args().raw)
