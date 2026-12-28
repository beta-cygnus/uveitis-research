"""Two baseline-ratio count contradictions. The gain term has no cap here."""
import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def require(value):
    if not value:
        raise ValueError("A marker bound or population count changed")


def allowed(x, y, u, r):
    """Allow A0/B0 <= r or > r, for r >= 1, over both boxes and |offset| <= u."""
    l, h = x
    a, b = y
    # g=1 permits any ratio when x=y=offset.
    low = high = max(l, a, -u) <= min(h, b, u)
    # In each direction place the shifted magnitudes on the positive half-line.
    for p, q, v, w in ((l, h, a, b), (-h, -l, -b, -a)):
        if min(q, w) > -u:
            low |= p + u <= r * (w + u)
            high |= q - r*v + (r-1)*min(u, q, w) > 0
    return int(low) + 2*int(high)


def range_of_counts(panel, u, r):
    """Bit k means that some perfect matching puts k eyes above r."""
    x, y = panel
    options = [[allowed(a, b, u, r) for b in y] for a in x]
    ways = [1]
    for used in range(1, 1 << 10):
        row = options[used.bit_count()-1]
        total = 0
        for j, flag in enumerate(row):
            if used & (1 << j):
                choices = ways[used ^ (1 << j)]
                if flag & 1:
                    total |= choices
                if flag & 2:
                    total |= choices << 1
        ways.append(total)
    require(ways[-1])
    return (ways[-1] & -ways[-1]).bit_length()-1, ways[-1].bit_length()-1


def verify(load, base):
    data = {}
    for (bar, wk, read, sign, pixels), unit, fields in load(base):
        if sign == -1 and ((bar == "A" and pixels == 4) or (bar == "B" and pixels == 2)):
            data[bar, wk, read] = [
                [(Q(c-2*d, unit), Q(c+2*d, unit)) for c in values]
                for d, *values in fields]
    for read in ("disk", "earlier"):
        a8, a10 = data["A", 8, read], data["A", 10, read]
        b8, b12 = data["B", 8, read], data["B", 12, read]
        # Direct count proofs in Bands.md. Every comparison is strict.
        require(all(l > -15 for l, h in a8[0]) and sum(h < -50 for l, h in a8[1]) == 9)
        require(sum(l > 66 for l, h in a10[0]) == 3 and all(h < 10 for l, h in a10[1]))
        require(all(-81 < l < h < 78 for l, h in b8[0]))
        require(sum(l > 73 for l, h in b8[1]) == sum(h < -102 for l, h in b8[1]) == 3)
        require(sum(l > 21 for l, h in b12[0]) == 7 and sum(h >= 14 for l, h in b12[1]) == 2)
        require(Q(58, 53) < Q(6, 5) < Q(41, 34))
        # Independent enumeration of assignment counts with one ratio per matched pair.
        require(range_of_counts(a8, 50, 1) == (0, 1))
        require(range_of_counts(a10, 50, 1) == (3, 6))
        require(range_of_counts(b8, 20, Q(6, 5)) == (0, 4))
        require(range_of_counts(b12, 20, Q(6, 5)) == (5, 7))
        # Two off-grid sensitivity checks. These do not locate the frontier.
        ua, ub = Q("52.68"), Q("21.53")
        require(sum(h < -ua for l, h in a8[1]) == 8)
        require(sum(l > ub for l, h in b12[0]) == 7)
        require((78-ub)/(73-ub) < Q(6, 5) < (2*ub)/(14+ub))
        require(range_of_counts(a8, ua, 1) == (0, 2))
        require(range_of_counts(a10, ua, 1) == (3, 6))
        require(range_of_counts(b8, ub, Q(6, 5)) == (0, 4))
        require(range_of_counts(b12, ub, Q(6, 5)) == (5, 7))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--base", type=Path, default=HERE.parents[2])
    args = cli.parse_args()
    sys.path.insert(0, str(args.base / "validation/next/calibration"))
    from floors import records
    verify(records, args.base)
    print("PASS reversed sign, both readings. Reg 0-1 vs 3-6. Vit 0-4 vs 5-7. No gain cap.")
