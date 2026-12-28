"""Verify the five-level WT shape table. No outcome calculations.

Derived data: Liber et al., doi:10.12751/g-node.91g71z, CC BY-SA 4.0.
The optional archive is read locally. Neither source keys nor raw peaks are written.
"""
import argparse
import csv
from fractions import Fraction as F
from hashlib import sha256
import io
from pathlib import Path
import sys
import zipfile

HERE = Path(__file__).resolve().parent
LOG = ("-3.7", "-2.7", "-1.7", "-0.7", "0.3")
DARK = tuple("dark_" + x for x in LOG)
HEADER = ("panel", "rank", "side", *DARK)
LOCK = "9380eb1b34c9ca46270b04cef24a720cc6488ab020569e25260fc70e003ca203"
TOL = F(1, 10**14)  # published ratios used floating-point divisions


def check(test, message):
    if not test:
        raise ValueError(message)


def sizes(extract):
    return dict(sorted((name.split("_")[0].split()[0], n)
                       for name, (n, *_) in extract.LAYOUT.items()))


def shape(values):
    return tuple(v / values[-1] for v in values)


def right_over_left(pair):
    return tuple(r/l for r, l in zip(*pair, strict=True))


def recover(path, extract):
    """Use the existing eye-key checks and independently parse the original decimals."""
    data = path.read_bytes()
    check(sha256(data).hexdigest() == extract.SHA, "Unrecognized source archive")
    records, seen = {}, set()
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        check({v for v in z.namelist() if v.endswith(".xlsx")} == set(extract.LAYOUT),
              "Workbook roster changed")
        for name, (n, row, _, cols, _) in extract.LAYOUT.items():
            panel = name.split("_")[0].split()[0]
            with zipfile.ZipFile(io.BytesIO(z.read(name))) as book:
                ref = extract.eyes(book, panel, n, True, row, cols)
                table, colors = extract.read_sheet(book, True)
            levels = tuple(table[c+str(row-1)].split()[0] for c in cols[1:])
            check(levels == LOG, "Wrong strength labels")
            eyes = {}
            for line in range(row, row+2*n):
                key = cols[0] + str(line)
                mouse = int(table[key].removesuffix("WT").strip())
                side = {"4": "r", "5": "l"}[colors[key]]
                peaks = tuple(F(table[c+str(line)]) for c in cols[1:])
                check((mouse,side) not in eyes and all(v > 0 for v in peaks)
                      and tuple(map(float,peaks)) == ref.get((mouse,side)),
                      "Source row, decimal or side mismatch")
                eyes[mouse,side] = peaks
            ids = {mouse for mouse,_ in eyes}
            check(len(ids) == n and not seen.intersection(ids), "Unexpected ID reuse")
            seen.update(ids)
            records[panel] = [(eyes[i,"r"], eyes[i,"l"]) for i in ids]
    return records


def normalized(records):
    return {panel:sorted((shape(r), shape(l)) for r,l in pairs)
            for panel,pairs in records.items()}


def serialize(records):
    out = io.StringIO(newline="")
    w = csv.writer(out, lineterminator="\n")
    w.writerow(HEADER)
    for panel in sorted(records):
        for rank,pair in enumerate(records[panel],1):
            for side,values in zip(("R","L"), pair, strict=True):
                w.writerow((panel, rank, side, *values))
    return out.getvalue()


def parse(text, counts):
    reader = csv.reader(io.StringIO(text))
    check(tuple(next(reader, [])) == HEADER, "Unexpected shape header")
    result = {}
    for panel,n in counts.items():
        result[panel] = []
        for rank in range(1,n+1):
            pair = []
            for side in ("R","L"):
                row = next(reader, [])
                check(len(row) == len(HEADER) and row[:3] == [panel,str(rank),side],
                      "Unexpected panel, rank or side")
                v = tuple(map(F,row[3:]))
                check(all(x > 0 for x in v) and v[-1] == 1, "Invalid shape")
                pair.append(v)
            result[panel].append(tuple(pair))
        check(result[panel] == sorted(set(result[panel])), "Repeated or unordered pair")
    check(next(reader,None) is None and serialize(result) == text, "Noncanonical table")
    return result


def concordance(records, reference, relative):
    # Compare sorted values within panel and strength, never by file row.
    for panel,pairs in records.items():
        actual = [right_over_left(pair) for pair in pairs]
        expected = reference[panel]
        check(len(actual) == len(expected), "Ratio roster differs")
        if relative:
            expected = list(map(shape, expected))
        for j in range(len(LOG)):
            a = sorted(v[j] for v in actual)
            b = sorted(v[j] for v in expected)
            check(all(abs(u-v) <= TOL*v for u,v in zip(a,b,strict=True)),
                  "Panel-level ratio distribution mismatch")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=HERE.parents[2])
    parser.add_argument("--archive",type=Path)
    args = parser.parse_args()
    outside = args.root / "outside"
    sys.path.insert(0,str(outside.resolve()))
    import extract

    counts = sizes(extract)
    check(len(counts) == 5 and sum(counts.values()) == 66, "Panel roster changed")
    text = (HERE/"profiles.csv").read_text(encoding="ascii")
    check(sha256(text.encode("ascii")).hexdigest() == LOCK, "Changed shape table")
    profiles = parse(text, counts)
    ratios = {panel:[] for panel in counts}
    with (outside/"ratios.csv").open(encoding="ascii",newline="") as f:
        for row in csv.DictReader(f):
            values = tuple(F(row[key]) for key in DARK)
            check(all(v > 0 for v in values), "Invalid reference ratio")
            ratios[row["control_panel"]].append(values)
    concordance(profiles, ratios, True)
    print("PASS 132 relative WT profiles, 66 paired ranks, 25 normalized ratio distributions")
    if args.archive:
        original = recover(args.archive,extract)
        check(serialize(normalized(original)) == text, "Archive projection mismatch")
        concordance(original,ratios,False)
        print("PASS original ZIP, exact shape projection and 25 original ratio distributions")


if __name__ == "__main__":
    main()
