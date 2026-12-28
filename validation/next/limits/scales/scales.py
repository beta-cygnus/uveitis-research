"""Wild-type mouse amplitude scales for illustrative sensitivity checks.

Liber et al., doi:10.12751/g-node.91g71z. Derived scales.csv is CC BY-SA 4.0.
No downloads, no per-eye amplitudes or original animal IDs written.
"""
import argparse
import csv
import hashlib
import io
import sys
import zipfile
from collections import Counter
from decimal import Decimal as D
from fractions import Fraction as F
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
HEADER = "panel,rank,reused,log_level,n_complete_eyes,missing_a,a_uv,b_uv,p_uv,b_all_uv"
LEVELS = ("-1.7", "-0.7", "0.3")
N = {"DMDnull": 12, "Mdx": 16, "Mdx2cv": 16, "Mdx52": 6, "Mdx5cv": 16}
LOCK = "a0e564e7d35ab9dc79f6ac0f386a87d7db25a055c1b34737df6d9053a56d8a5a"


def check(test, message):
    if not test:
        raise ValueError(message)


def eyes(table, colors, first, n, cols, wave):
    """Use the two label blocks and printed side legend independently in each wave."""
    amp = cols[-3:]
    block = {v.strip().lower().replace("  ", " ") for k, v in table.items()
             if k[0] in cols and k[1:].isdigit() and first-5 <= int(k[1:]) <= first-2}
    check(f"amplitude {wave}-wave (µv)" in block, "wave header")
    check(tuple(table[c+str(first-1)] for c in amp) ==
          ("-1.7", "-0.7", "0.3 log cd.s/m2"), "strength header")
    side = {}
    values = {}
    for r in range(first, first + n*2):
        cell = cols[0] + str(r)
        other = chr(ord(cols[0])-13) + str(r)
        check(table[cell] == table[other] and table[cell].endswith("WT")
              and colors[cell] == colors[other], "paired control labels")
        theme = colors[cell]
        name = table.get(chr(ord(cols[0])-1)+str(r), "").strip().lower()
        if name:
            check(name in ("right eye", "left eye") and
                  side.setdefault(theme, name[0]) == name[0], "eye legend")
        key = (int(table[cell][:-2]), theme)
        vector = tuple(D(table[c+str(r)]) if c+str(r) in table else None
                       for c in (amp if wave == "a" else cols[1:]))
        check(key not in values, "duplicate eye")
        for i, x in enumerate(vector):
            check((wave == "a" and i == 0 and x is None)
                  or (x is not None and x.is_finite() and x > 0), "unexpected amplitude")
        values[key] = vector
    check(side == {"4": "r", "5": "l"}, "unknown side codes")
    return {(mouse, side[theme]): row for (mouse, theme), row in values.items()}


def build(archive, root):
    sys.path.insert(0, str(root / "outside"))
    import extract
    data = archive.read_bytes()
    check(hashlib.sha256(data).hexdigest() == extract.SHA, "wrong archive")
    profiles = root / "validation/profiles/mouse/profiles.csv"
    with profiles.open(encoding="ascii", newline="") as f:
        shapes = {(row["panel"], int(row["rank"]), row["side"].lower()):
                  tuple(F(row["dark_"+s]) for s in ("-3.7", "-2.7", *LEVELS))
                  for row in csv.DictReader(f)}
    check(len(shapes) == 132, "control profile roster")
    output = io.StringIO(newline="")
    output.write(HEADER + "\n")
    writer = csv.writer(output, lineterminator="\n")
    seen = set()
    with zipfile.ZipFile(io.BytesIO(data)) as files:
        for name, (n, first_b, _, cols, _) in sorted(extract.LAYOUT.items()):
            panel = name.split("_")[0].split()[0]
            check(N[panel] == n, "panel size")
            with zipfile.ZipFile(io.BytesIO(files.read(name))) as book:
                reference = extract.eyes(book, panel, n, True, first_b, cols)
                t, colors = extract.read_sheet(book, True)
            a = eyes(t, colors, 5 if panel == "DMDnull" else 6, n, cols, "a")
            b = eyes(t, colors, first_b, n, cols, "b")
            check(a.keys() == b.keys() == reference.keys(), "unpaired wave roster")
            check(all(tuple(map(float, b[k])) == reference[k] for k in b), "b-wave units")
            mice = {m for m, _ in b}
            check(len(mice) == n and not mice.intersection(seen), "mouse count")
            seen.update(mice)

            def vectors(m):
                return tuple(tuple(F(x)/F(b[m,s][-1]) for x in b[m,s]) for s in "rl")

            for rank, m in enumerate(sorted(mice, key=vectors), 1):
                check(vectors(m) == tuple(shapes.pop((panel, rank, s)) for s in "rl"),
                      "normalized dark b-wave shapes")
                for i, level in enumerate(LEVELS):
                    aa = [a[m,s][i] for s in "rl"]
                    bb = [b[m,s][i+2] for s in "rl"]
                    missing = aa.count(None)
                    common = [""] * 3
                    if not missing:
                        p = sum(y-abs(x) for x,y in zip(aa, bb)) / 2
                        common = [sum(aa)/2, sum(bb)/2, p]
                    writer.writerow([panel, rank, int(panel == "Mdx52"), level,
                                     2-missing, missing, *common, sum(bb)/2])
    check(not shapes, "unverified profiles")
    return output.getvalue()


def validate(text):
    check(hashlib.sha256(text.encode("ascii")).hexdigest() == LOCK, "scales.csv digest")
    check(text.splitlines()[0] == HEADER, "schema")
    rows = list(csv.DictReader(io.StringIO(text)))
    keys = {(p, str(i), z) for p, n in N.items() for i in range(1,n+1) for z in LEVELS}
    for row in rows:
        keys.remove((row["panel"], row["rank"], row["log_level"]))
        check(row["reused"] == str(int(row["panel"] == "Mdx52")), "reuse")
        miss = int(row["missing_a"])
        check(miss in (0, 1, 2) and int(row["n_complete_eyes"]) == 2 - miss, "missing")
        check(D(row["b_all_uv"]) > 0, "b magnitude")
        vals = [row[c] for c in ("a_uv", "b_uv", "p_uv")]
        if miss:
            check(not any(vals) and row["log_level"] == "-1.7", "missingness")
        else:
            a, b, p = map(D, vals)
            check(a > 0 and b == D(row["b_all_uv"]) and p == b-a, "signed difference")
    check(not keys, "incomplete roster")
    check(Counter((r["panel"],r["missing_a"]) for r in rows if r["missing_a"] != "0") ==
          {("DMDnull","1"): 1, ("DMDnull","2"): 1, ("Mdx","2"): 2}, "blank a entries")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, help="optional original ZIP")
    parser.add_argument("--root", type=Path, default=HERE.parents[3], help="project root")
    args = parser.parse_args()
    text = (HERE / "scales.csv").read_text(encoding="ascii")
    rows = validate(text)
    if args.archive:
        check(build(args.archive, args.root.resolve()) == text, "source replay differs")
    print("PASS 66 WT mice, 3 levels each, paired scales" +
          (" + original ZIP and prior rank check" if args.archive else ""))
    for reuse in ("0","1"):
        for level in LEVELS:
            group = [r for r in rows if r["reused"] == reuse and r["log_level"] == level]
            complete = [r for r in group if r["missing_a"] == "0"]
            s = []
            for var in ("a_uv","b_uv","p_uv"):
                xs = [D(r[var]) for r in complete]
                s.append(f"{var} {min(xs):.2f}/{median(xs):.2f}/{max(xs):.2f}")
            print(f"reused={reuse} {level} {len(complete)}/{len(group)}", *s)


if __name__ == "__main__":
    main()
