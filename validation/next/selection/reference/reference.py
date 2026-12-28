"""A hypothetical reference switch for Shayan Figs 3B and 4B. No row recovery."""

import argparse
import csv
from fractions import Fraction as Q
from math import sqrt
from pathlib import Path
from statistics import mean


# Five invented bilateral pairs. Slots persist across rows below. Thickness
# IDs index thickqa/dots.csv, electrical indices count top to bottom from 1.
THICK = ((3, 1), (4, 2), (5, 2), (6, 8), (6, 7))
ORDERS = {
    8: ((2, 10), (3, 8), (5, 9), (6, 7), (1, 4)),
    10: ((1, 2), (3, 10), (4, 5), (6, 8), (7, 9)),
    12: ((8, 10), (2, 6), (3, 7), (4, 9), (5, 1)),
}
AXES = {8: ("649.3", "882.2", 200), 10: ("1027.9", "1276.2", 300),
        12: ("1420.2", "1668.3", 100)}


def require(condition, label):
    if not condition:
        raise ValueError(label)


def rows(root, name):
    with (root / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def bilateral(eyes):
    return tuple(mean(eyes[j:j+2]) for j in range(0, 10, 2))


def cap_gap(ys, upper, lower):
    # Affine axes allow this check entirely in the source's vertical pixels.
    mice = bilateral(ys)
    center = mean(mice)
    sem = sqrt(sum((x - center)**2 for x in mice) / 20)
    return max(abs(float(center - Q(upper)) - sem),
               abs(float(Q(lower) - center) - sem))


def band_flags(root):
    loc = {int(r["id"]): Q(r["y_px"]) for r in rows(root, "thickqa/dots.csv")
           if r["bar"] == "12a"}
    scale, = [r for r in rows(root, "thickqa/scale.csv") if r["bar"] == "12a"]
    ids = [j for pair in THICK for j in pair]
    require(sorted(ids) == sorted(list(loc) + [2, 6]), "eight locations plus repeats")
    ys = [loc[j] for j in ids]
    gap = cap_gap(ys, scale["upper_y"], scale["lower_y"])
    flags = [abs((Q(scale["zero_y"]) - y) / Q(scale["px_per_um"])) <= 5 for y in ys]
    require(gap < 1 and flags == [True, False] * 4 + [True, True], "OCT witness")
    print(f"week 12 thickness: {sum(flags)} in band, cap error {gap:.3f} px")
    return flags


def electrical(root):
    plots = rows(root, "errors/centres.csv")
    published = {int(r["week"]): Q(r["da_b_change_uv"])
                 for r in rows(root, "mouse/means.csv") if r["series"] == "Reg-2.3"}
    values = {}
    for w, pairs in ORDERS.items():
        ids = [j for p in pairs for j in p]
        require(sorted(ids) == list(range(1, 11)), "one use per marker")
        row, = [r for r in plots if (r["bar"], r["wave"], int(r["week"])) ==
                ("A", "DA_b", w)]
        top, bottom, high = map(Q, AXES[w])
        slope = (high + 300) / (bottom - top)
        ys = [Q(row[f"y{j}"]) for j in ids]
        mu = high - (mean(ys) - top) * slope
        target = published.get(w, mu)
        shift = (mu - target) / slope
        ys = [y + shift for y in ys]
        gap = cap_gap(ys, row["top"], row["bottom"])
        values[w] = [high - (y - top)*slope for y in ys]
        require(mean(values[w]) == target and abs(shift) < 1 and gap < 1,
                f"week {w} mean and caps")
        print(f"week {w} b: mean {float(target):.3f} uV, "
              f"row shift {float(shift):.3f} px, cap error {gap:.3f} px")
    return values


def compare(root):
    in_band, dots = band_flags(root), electrical(root)
    centers = [Q(c) for c in (360, 380, 400, 420, 440) for _ in range(2)]
    later = {w: [c + d for c, d in zip(centers, ds)] for w, ds in dots.items()}
    for h in (0, 70):
        # h=0 uses own baseline. h=70 uses the mouse mean as dot reference.
        offsets = [-h, h] * 4 + [0, 0]
        base = [c + o for c, o in zip(centers, offsets)]
        refs = base if not h else [m for m in bilateral(base) for _ in range(2)]
        require(min(base) > 0 and bilateral(base) == bilateral(centers), "baseline")
        own = {}
        for w, current in later.items():
            own[w] = [u - v for u, v in zip(current, base)]
            require(min(current) > 0, "positive absolute values")
            require([u - v for u, v in zip(current, refs)] == dots[w], "same dots")
            require(bilateral(own[w]) == bilateral(dots[w]), "same mouse trajectory")
        skipped = [min(-x, -y) for flag, x, y in zip(in_band, own[8], own[12]) if flag]
        counts = (sum(q > 0 for q in skipped), sum(q >= 50 for q in skipped))
        require(counts == ((3, 2) if h == 0 else (0, 0)), "signed and 50 uV counts")
        print(f"offset {h} uV: both visits below own baseline {counts[0]}/6, "
              f"both at least 50 uV below {counts[1]}/6")
    print("PASS two hypothetical references with identical plotted changes")


def remaining_floor(root):
    cases = [r for r in rows(root, "validation/next/selection/omissions.csv")
             if (r["series"], r["pixels"], r["band_um"], r["weeks"], r["loss_uv"])
             == ("Reg-2.3", "2", "5", "8+12", "0")]
    require({r["reading"] for r in cases} == {"1", "2"}, "missing reading")
    floor = min(Q(r["guaranteed_one_uv"]) for r in cases)
    require(floor == Q("52.84"), "reference analysis must match selection")
    print(f"if baseline eye gap <=100 uV: remaining loss floor {float(floor-50):.2f} uV")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, help="directory containing thickqa, errors and mouse")
    args = parser.parse_args()
    base = args.root or Path(__file__).resolve().parents[4]
    compare(base)
    remaining_floor(base)
