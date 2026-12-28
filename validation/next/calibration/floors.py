"""Unknown pairing of positive ERG wave magnitudes. See README.md for scope."""
from pathlib import Path
from fractions import Fraction as F
from itertools import product
from math import lcm
from functools import lru_cache
import argparse
import csv
import io

HERE = Path(__file__).resolve().parent
AXES = {8: ((100, -100), (200, -300)), 10: ((150, -100), (300, -300)),
        12: ((50, -150), (100, -300))}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def records(base):
    def load(f):
        with f.open(encoding="utf-8-sig", newline="") as h:
            return {(r["wave"][-1], r["bar"], int(r["week"])): r for r in csv.DictReader(h)
                    if r["wave"] in ("a", "b", "DA_a", "DA_b")}
    marks = load(base / "validation/next/shayan/marks.csv")
    old = load(base / "errors/centres.csv")
    check(set(old) == set(marks) == set(product("ab", "AB", AXES)), "Missing panel")
    for bar, week, reading, sign, r in product("AB", AXES, ("disk", "earlier"), (1, -1), (2, 4)):
        fields = []
        for wave, (high, low), orient in zip("ab", AXES[week], (sign, 1)):
            key = wave, bar, week
            row = marks[key]
            source = (marks if reading == "disk" else old)[key]
            top, bot = F(row["top_y"]), F(row["bottom_y"])
            scale = (high - low) / (bot - top)
            coords = [int(source[f"y{i}"]) for i in range(1, 11)]
            check(all(top + 2*r < y < bot - 2*r for y in coords), "Exterior point")
            values = [orient * (high - (y - top)*scale) for y in coords]
            fields.append((r*scale, *sorted(values)))
        den = lcm(*(v.denominator for wave in fields for v in wave))
        fields = [tuple(int(x*den) for x in wave) for wave in fields]
        yield (bar, week, reading, sign, r), den, fields


def intervals(values, shift):
    # None relaxes to independent tick errors. Otherwise both ticks translate
    # together by the specified fraction of the allowance in amplitude units.
    half, *center = values
    if shift is None:
        return [(v - 2*half, v + 2*half) for v in center]
    return [(v + shift*half - half, v + shift*half + half) for v in center]


def cost(x, y, higher):
    """Infimum absolute trough offset, then 1 if the infimum is excluded."""
    a, b = x
    c, d = y
    both_zero = a <= 0 <= b and c <= 0 <= d
    positive = b > 0 and d > 0 and (not higher or d > a)
    negative = a < 0 and c < 0 and (not higher or c < b)
    if both_zero or positive or negative:
        return (0, 0)
    closest = max(a, min(0, b))
    if higher:
        return (abs(closest), int(not c <= closest <= d))
    return (min(abs(closest), max(c, -d)), 1)


def missed(matrix, cap):
    """Count unavoidable edges above cap using maximum bipartite matching."""
    n = len(matrix)
    owner = [-1]*n
    def augment(i, seen):
        for j, c in enumerate(matrix[i]):
            if c <= cap and j not in seen:
                seen.add(j)
                if owner[j] < 0 or augment(owner[j], seen):
                    owner[j] = i
                    return True
        return False
    return sum(not augment(i, set()) for i in range(n))


def solve(matrix):
    caps = sorted({v for row in matrix for v in row})
    lo, hi = 0, len(caps)-1
    while lo < hi:
        mid = (lo+hi)//2
        if missed(matrix, caps[mid]):
            lo = mid+1
        else:
            hi = mid
    return missed(matrix, (0, 0)), caps[lo]


def matrix(fields, higher, dx=None, dy=None):
    x = intervals(fields[0], dx)
    y = intervals(fields[1], dy)
    return [[cost(a, b, higher) for b in y] for a in x]


def permitted(x, y, cap, higher):
    """Independent gain-direction test with |u| <= cap, including g=1."""
    a, b = x
    c, d = y
    return (max(a, c, -cap) <= min(b, d, cap)
            or min(b, d) > -cap and (not higher or d > a)
            or max(a, c) < cap and (not higher or c < b))


def hall(fields, cap, higher):
    """Largest shortage of usable partners over all sets of a dots."""
    xs, ys = (intervals(v, None) for v in fields)
    masks = [sum(1 << j for j, y in enumerate(ys) if permitted(x, y, cap, higher))
             for x in xs]
    unions = [0]
    for m in masks:
        unions.extend([m | b for b in unions])
    return max(i.bit_count() - u.bit_count() for i, u in enumerate(unions))


def assign(weights, cap, count):
    """Find one assignment meeting BOTH bounds under a common tick shift."""
    @lru_cache(None)
    def search(used, left):
        i = used.bit_count()
        if i == len(weights):
            return () if left == 0 else None
        for j, w in enumerate(weights[i]):
            nonzero = w != (0, 0)
            if w <= cap and not (used >> j) & 1 and nonzero <= left:
                tail = search(used | (1 << j), left - nonzero)
                if tail is not None:
                    return (j,) + tail
        return None
    return search(0, count)


def simultaneous(fields, higher, count, cap):
    for dx, dy in product((0, 1, -1), repeat=2):
        weights = matrix(fields, higher, dx, dy)
        path = assign(weights, cap, count)
        if path is not None:
            return dx, dy, path
    raise ValueError("Independent dot limits may be loose under shared calibration")


def witness(items):
    """Explicit first-reading Vit D-15 week 12 example with common axis shifts."""
    for key, den, fields in items:
        if key == ("B", 12, "disk", 1, 4):
            break
    else:
        raise ValueError("Missing example")
    xs = [F(b, den) for a, b in intervals(fields[0], 1)]
    ys = [F(a, den) for a, b in intervals(fields[1], -1)]
    offsets = []
    for i, j in enumerate((1, 2, 3, 6, 7, 4, 5, 8, 9, 10), 1):
        x, y = xs[i-1], ys[j-1]
        u = x - F(1, 100) if i in (4, 5, 8) else F(0)
        a0 = 200
        g = 1 + (x-u)/a0
        b0 = (y-u)/(g-1)
        check(g > 0 and b0 > a0 and 0 < a0+x < b0+y, "Invalid construction")
        check(x == (g-1)*a0 + u and y == (g-1)*b0 + u, "Wave equations")
        offsets.append(abs(u))
    check(max(offsets) == F(2185, 62) + F(1, 100), "Witness")
    check(sum(t > 0 for t in offsets) == 3, "Witness count")


def table(items):
    for key, den, fields in items:
        bar, week, reading, sign, r = key
        for higher in (False, True):
            relaxed = matrix(fields, higher)
            cnt, cap = solve(relaxed)
            u, strict = cap
            check(hall(fields, 0, higher) == cnt, "Count")
            check(bool(u) == bool(strict), "Unexpected boundary")
            check(bool(hall(fields, u, higher)) == bool(strict), "Endpoint")
            dx, dy, path = simultaneous(fields, higher, cnt, cap)
            if bar == "B" and week == 12 and higher and r == 4:
                for bound, required in ((10, 3), (F(2035, 62), 2), (F(2185, 62), 1)):
                    check(hall(fields, bound*den, higher) >= required, "Stress result")
            if (bar == "B" and not higher and r == 4
                    and (week, sign) in ((10, 1), (12, -1))):
                for bound, required in ((F(3700, 827), 2), (F(12200, 2447), 1)):
                    check(hall(fields, bound*den, higher) >= required, "One polarity")
            yield dict(bar=bar, week=week, reading=reading,
                       a="magnitude" if sign == 1 else "signed", pixels=r,
                       reference="B>A" if higher else "free", need_offset=cnt,
                       infimum_uv=str(F(u, den)), strict=strict,
                       lower_uv_2dp=f"{100*u//den/100:.2f}", dx=dx, dy=dy,
                       b_ranks=" ".join(str(j+1) for j in path))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, default=HERE.parents[2])
    parser.add_argument("--write", action="store_true", help="regenerate floors.csv")
    args = parser.parse_args()
    items = list(records(args.base))
    rows = list(table(items))
    witness(items)
    check(len(rows) == 96, "Panel count")
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    destination = HERE / "floors.csv"
    if args.write:
        destination.write_text(out.getvalue(), encoding="ascii", newline="\n")
    check(out.getvalue() == destination.read_text(encoding="ascii"), "Changed results")
    print("PASS 96 cases, exact assignment and Hall shortages, common ticks, explicit witness")


if __name__ == "__main__":
    main()
