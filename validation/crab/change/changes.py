"""Two dates only. Exact compatibility on the printed clinical grid, no assigned identities."""
from functools import lru_cache
from itertools import combinations_with_replacement, product, permutations

EYES = (0, 1, 2, 4, 6, 8)  # grades in half units
# q is each rat's bilateral mean in quarter units.
SPLITS = {q: tuple(r for r in EYES if q-r in EYES) for q in sorted({x+y for x,y in product(EYES, repeat=2)})}
# n rats, h terminal positives, day 12 and day 14 (mean, whisker length) in pixels.
DATA = ((4, 4, (248, 95), (209, 64)),
        (5, 1, (20, 14), (31, 13)),
        (5, 1, (52, 24), (63, 31)))


def check(b):
    if not b:
        raise ValueError("Inconsistent bounds")


@lru_cache(None)
def support(n, height):
    for_scores = []
    for q in combinations_with_replacement(SPLITS, n):
        if abs(209*sum(q)-4*n*height) <= 6*4*n:
            for_scores.append((q, n*sum(x*x for x in q)-sum(q)**2))
    return for_scores


def profiles(n, bar, err, law):
    check(law in ("nonzero", "means", "se") and 0 <= err <= 6)
    height, arm = bar
    out = []
    for q, s in support(n, height):
        if abs(209*sum(q)-4*n*height) > err*4*n:
            continue
        if law == "nonzero" and not s:
            continue
        if law == "se":
            denom = 16*n*n*(n-1)
            if not (arm-err)**2*denom <= s*209**2 <= (arm+err)**2*denom:
                continue
        out.append(q)
    check(out)
    return out


def projections(q, side):
    if side == "average":
        return q, q
    return tuple(sorted(SPLITS[x][0] for x in q)), tuple(sorted(SPLITS[x][-1] for x in q))


def maximum(x, y, k):
    # Match smallest available y to first x able to beat it.
    hits = 0
    for a in x:
        if a-y[hits] >= k:
            hits += 1
    return hits


def bounds(data, err, law, side, point):
    n, h, a, b = data
    first, last = [[projections(q, side) for q in profiles(n, bar, err, law)] for bar in (a,b)]
    k = (4 if side == "average" else 2) if point else 1
    low, high = h, 0
    for (xlo, xhi), (ylo, yhi) in product(first, last):
        nonfalls = maximum(yhi, xlo, 1-k)
        low = min(low, max(0, h-nonfalls))
        high = max(high, min(h, maximum(xhi, ylo, k)))
        if low == 0 and high == h:
            break
    return low, high


def verify():
    # Independent brute-force matches on tiny populations including ties and endpoints.
    for x, y in product(list(combinations_with_replacement((0,1,2,4), 3)), repeat=2):
        for k in (1, 2, 4):
            all_hits = [sum(a-b >= k for a, b in zip(x, v)) for v in permutations(y)]
            check(maximum(x, y, k) == max(all_hits))
            check(3-maximum(y, x, 1-k) == min(all_hits))
    check(set(SPLITS) == {0,1,2,3,4,5,6,7,8,9,10,12,14,16})
    # One fixed bilateral matching can support both extremes for four right eyes.
    a, b = (2,3,4,10), (1,6,3,6)
    for q, bar in zip((a,b), DATA[0][2:]):
        check(tuple(sorted(q)) in profiles(4, bar, 2, "se"))
    for i, j, expected in ((0, -1, 0), (-1, 0, 4)):
        check(sum(SPLITS[x][i]-SPLITS[y][j] >= 2 for x,y in zip(a,b)) == expected)
    check(all(SPLITS[x][0] <= SPLITS[y][-1] for x,y in zip(a,b)))


def rows():
    for law in ("se", "nonzero", "means"):
        for err in (2, 3, 4, 6):
            for side, point in product(("right", "average"), (False, True)):
                parts = [bounds(d, err, law, side, point) for d in DATA]
                yield (law, err, side, "one" if point else "any",
                       *(f"{x}-{y}" for x,y in parts), *(sum(p) for p in zip(*parts)))


if __name__ == "__main__":
    verify()
    print("whisker,px,measurement,decline,first,second,third,total_min,total_max")
    for r in rows():
        targets = [(0,6),(0,5),(1,5),(0,2)] if r[0]=="se" else [(0,6),(0,6),(1,5),(0,4)]
        check(r[-2:] == targets[2*(r[2]=="average")+(r[3]=="one")])
        print(*r, sep=",")
