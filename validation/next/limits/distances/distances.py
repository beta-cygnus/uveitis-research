"""Five-mouse gain sensitivity from Liber et al. DOI 10.12751/g-node.91g71z.

Only aggregate statistics are written. Derived data are CC BY-SA 4.0.
"""
import argparse
import csv
import hashlib
import io
import sys
import zipfile
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction as F
from itertools import combinations
from math import comb, lcm
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
LEVELS = ("0.3", "-0.7")
SIZES = {"DMDnull": 12, "Mdx": 16, "Mdx2cv": 16, "Mdx5cv": 16}
MODES = ("mouse", "eye", "side", "common", "eye_minus_mouse")
HEADER = "panel,log_level,scope,mice,eyes,nonpositive_eye_peaks,nonpositive_mouse_peaks,subsets,min_D,median_D,max_D,gt_0_1,gt_0_2,gt_0_3"
LOCK = "bb2702d6115e54fdce207fb4bbea0e33035acd7afeb14c692370a4f6ec8e0f9a"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_scales(root, archive):
    folder = root / "validation/next/limits/scales"
    sys.path.insert(0, str(folder))
    import scales
    text = (folder/"scales.csv").read_text(encoding="ascii")
    expected = defaultdict(list)
    for r in scales.validate(text):
        if r["panel"] in SIZES and r["log_level"] in LEVELS:
            require(r["reused"] == "0" and r["missing_a"] == "0", "Incomplete entry")
            expected[r["panel"], r["log_level"]].append((F(r["a_uv"]), F(r["p_uv"])))
    require(len(expected) == 8, "Unexpected number of panels and strengths")
    if archive is None:
        return expected
    require(scales.build(archive, root) == text, "Source and locked bilateral scales disagree")
    import extract
    groups = {}
    with zipfile.ZipFile(archive) as files:
        for name, (n, first_b, _, cols, _) in sorted(extract.LAYOUT.items()):
            panel = name.split("_")[0].split()[0]
            if panel == "Mdx52":
                continue
            require(SIZES[panel] == n, "Panel size")
            with zipfile.ZipFile(io.BytesIO(files.read(name))) as book:
                t, colors = extract.read_sheet(book, True)
            a = scales.eyes(t, colors, 5 if panel == "DMDnull" else 6, n, cols, "a")
            b = scales.eyes(t, colors, first_b, n, cols, "b")
            require(a.keys() == b.keys() and len(a) == 2*n, "Unmatched waves")
            mice = sorted({m for m, _ in a})
            for level in LEVELS:
                k = scales.LEVELS.index(level)
                def pair(m, s):
                    u, v = F(a[m,s][k]), F(b[m,s][k+2])
                    return u, v-u
                rows = [tuple(pair(m,s) for s in "rl") for m in mice]
                bilateral = [tuple((r+l)/2 for r,l in zip(*mouse)) for mouse in rows]
                require(sorted(bilateral) == sorted(expected[panel, level]), "Bilateral check")
                groups[panel, level] = rows
    require(groups.keys() == expected.keys(), "Incomplete source")
    return groups


def distance(parts, a, p):
    # For fixed weights and positive peaks, half L1 equals the sum of positive terms.
    return F(sum(max(0, x*p-y*a) for x,y in parts), a*p)


def summarize(group, from_archive):
    rows = group if from_archive else [(m,) for m in group]
    n = len(rows)
    bad_eyes = sum(p <= 0 for row in rows for a,p in row)
    bad_mice = sum(sum(p for a,p in row) <= 0 for row in rows)
    require(not (bad_eyes or bad_mice), "Nonpositive signed peak. Stop without replacing or dropping.")
    denominator = lcm(*(x.denominator for row in rows for uv in row for x in uv))
    pairs = [tuple(tuple(int(x*denominator) for x in uv) for uv in row) for row in rows]
    sums = [tuple(map(sum, zip(*row))) for row in pairs]
    values = defaultdict(list)
    for ids in combinations(range(n), 5):
        mice = [sums[i] for i in ids]
        a,p = map(sum, zip(*mice))
        # The compact replay uses the half absolute sum instead of positive parts.
        dm = (distance(mice, a, p) if from_archive else
              F(sum(abs(x*p-y*a) for x,y in mice), 2*a*p))
        values["mouse"].append(dm)
        if from_archive:
            eyes = [uv for i in ids for uv in pairs[i]]
            sides = [tuple(map(sum, zip(*(pairs[i][side] for i in ids)))) for side in (0, 1)]
            de, ds = distance(eyes, a, p), distance(sides, a, p)
            dc = distance([(a,p)], a, p)
            # Equal weighting must be identical before and after grouping eyes.
            c = [x*p-y*a for x,y in eyes]
            require(sum(c) == 0 and
                    de == F(sum(map(abs,c)),2*a*p) and
                    dm == F(sum(abs(x+y) for x,y in zip(c[::2],c[1::2])),2*a*p) and
                    ds == F(abs(sum(c[::2])),a*p), "Shared eye weights")
            require(0 == dc <= min(dm, ds) <= max(dm, ds) <= de <= 1, "Gain partition inequality")
            for mode, d in (("eye",de), ("side",ds), ("common",dc), ("eye_minus_mouse",de-dm)):
                values[mode].append(d)
    for mode, ds in values.items():
        require(len(ds) == comb(n,5), "Subset count")
        ds.sort()
        def fmt(x):
            return f"{Decimal(x.numerator)/Decimal(x.denominator):.8f}"
        yield [mode, n, 2*n, bad_eyes if from_archive else None, bad_mice, len(ds),
               *map(fmt, (ds[0], median(ds), ds[-1])),
               *(sum(d.numerator*10 > k*d.denominator for d in ds) for k in (1,2,3))]


def run(root, archive):
    groups = read_scales(root, archive)
    output = []
    for panel,n in SIZES.items():
        for level in LEVELS:
            rows = groups[panel,level]
            require(len(rows) == n, "Mouse count")
            output.extend([[panel,level]+result for result in summarize(rows, archive is not None)])
    return output


def render(rows):
    out = io.StringIO(newline="")
    out.write(HEADER+"\n")
    csv.writer(out, lineterminator="\n").writerows(rows)
    return out.getvalue()


def check(table, root):
    require(hashlib.sha256(table.encode("ascii")).hexdigest() == LOCK, "Aggregate digest")
    rows = list(csv.reader(io.StringIO(table)))
    require(",".join(rows.pop(0)) == HEADER and len(rows) == 40, "Aggregate format")
    keyed = {(r[0], r[1], r[2]):r for r in rows}
    require(len(keyed) == 40, "Duplicate row")
    for panel,n in SIZES.items():
        for level in LEVELS:
            for scope in MODES:
                r = keyed[panel, level, scope]
                require(list(map(int,r[3:8])) == [n, 2*n, 0, 0, comb(n,5)], "Roster or peak sign")
                lo, med, hi = map(F, r[8:11])
                t1, t2, t3 = map(int, r[11:])
                require(0 <= lo <= med <= hi <= 1 and comb(n,5) >= t1 >= t2 >= t3 >= 0, "Range")
                if scope == "common":
                    require(hi == t1 == 0, "Common gain")
                if scope in ("mouse", "side", "eye_minus_mouse"):
                    require(all(F(x) <= F(y) for x,y in zip(r[8:],keyed[panel,level,"eye"][8:])),
                            "Distance cannot grow by sharing gains")
    for values in run(root, None):
        r = keyed[tuple(values[:3])]
        require(all(x is None or str(x) == y for x,y in zip(values,r)), "Mouse summary mismatch")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=HERE.parents[3])
    parser.add_argument("--archive", type=Path, help="Original Liber data ZIP")
    parser.add_argument("--print-table", action="store_true", help="Print recomputed full CSV")
    args = parser.parse_args()
    root = args.root.resolve()
    if args.print_table:
        if not args.archive:
            parser.error("Supply the original ZIP for a full table")
        sys.stdout.write(render(run(root, args.archive)))
        return
    text = (HERE/"distances.csv").read_text(encoding="ascii")
    check(text, root)
    if args.archive:
        require(text == render(run(root,args.archive)), "Full source replay differs")
    print("PASS 40 aggregate rows and 27,792 bilateral subset calculations" +
          (" plus all eye and side results from original ZIP" if args.archive else ""))


if __name__ == "__main__":
    main()
