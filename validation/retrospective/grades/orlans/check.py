"""Check the Oxford mouse example. Uses public chart source data only."""
import argparse
from collections import Counter
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
BOOK = "706ba38bbd23d55123aa237baaa0d1280a01e5362c5c19e01f80958312863dfc"
CAPTIONS = "ce46ed379b6e2e31ecd047a68d16964c88e7564cb86b1bf7317792b9180c2493"
LEVELS = tuple(map(D, ("-6", "-5", "-4", "-3", "-2", "-1", "0", "1", "1.4")))
STRATA = ("AR", "AL", "BR", "BL")
SITES = {"Temporal", "Superotemporal", "Superior", "Superonasal",
         "Nasal", "Inferonasal", "Inferior", "Inferotemporal"}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def matrix(z, index, strings):
    result = {}
    doc = ET.fromstring(z.read(f"xl/worksheets/sheet{index}.xml"))
    for c in doc.iterfind(".//{*}c"):
        value = c.findtext("{*}v")
        if not value:
            continue
        letters, row = re.fullmatch("([A-Z]+)([0-9]+)", c.get("r")).groups()
        col = 0
        for char in letters:
            col = col * 26 + ord(char) - 64
        result[int(row), col] = strings[int(value)] if c.get("t") == "s" else D(value)
    return result


def erg(sheet, label):
    check(sheet[1, 1] == label and sheet[1, 3] == "a wave" and sheet[1, 37] == "b wave",
          "Unexpected ERG sheet")
    check([sheet[2, j] for j in (3, 20, 37, 54)] == ["Injected", "Uninjected"] * 2,
          "Eye groups changed")
    check(tuple(sheet[r, 2] for r in range(4, 13)) == LEVELS, "Strengths changed")
    data, labels = {}, set()
    unnamed = empty = 0
    for start in range(3, 20):
        cols = [start + 17 * offset for offset in range(4)]
        names = {sheet.get((3, c)) for c in cols}
        check(len(names) == 1, "Labels disagree across sides or waves")
        name = names.pop()
        values = [sheet.get((r, c)) for r in range(4, 13) for c in cols]
        if name is None:
            check(None not in values, "Unexpected empty unnamed profile")
            unnamed += 1
            continue
        check(name not in labels, "Duplicate label")
        labels.add(name)
        if None in values:
            check(all(x is None for x in values), "Partial profile")
            empty += 1
            continue
        data[name] = {(side, level): (sheet[r, cols[k]], sheet[r, cols[k + 2]])
                      for k, side in enumerate("RL")
                      for r, level in enumerate(LEVELS, 4)}
    return data, unnamed, empty


def oct_columns(sheet, label, side):
    check(sheet[1, 1] == label, "Unexpected S3 sheet")
    check([sheet[2, j] for j in (3, 20)] == ["Injected", "Uninjected"], "S3 header")
    check({sheet[r, 2] for r in range(3, 11)} == SITES, "S3 sites")
    start = 3 if side == "R" else 20
    out = []
    for j in range(start, start + 17):
        terms = tuple(sheet[r, j] for r in range(3, 11))
        check(all(x >= 0 and int(x) == x for x in terms), "Not eight nonnegative integers")
        out.append((int(sum(terms)), min(terms) == 0))
    return out


def counts(pairs):
    stats = Counter()
    for (a, b), (c, d) in pairs:
        stats["named"] += 1
        if min(a, b, c, d) <= 0:
            stats["nonpositive_ab"] += 1
            continue
        # Positive magnitude assumption at both dates. Preserve signed P.
        if min(b - a, d - c) <= 0:
            stats["nonpositive_P"] += 1
        db, dp = d - b, (d - c) - (b - a)
        flag = "tie" if db * dp == 0 else (
            ("down" if db < 0 else "up") + "_" + ("down" if dp < 0 else "up"))
        stats[flag] += 1
    return stats


def summary(book):
    check(sha256(book.read_bytes()).hexdigest() == BOOK, "Unexpected source book")
    with ZipFile(book) as z:
        shared = ET.fromstring(z.read("xl/sharedStrings.xml"))
        strings = ["".join(n.text or "" for n in s.iterfind(".//{*}t"))
                   for s in shared.findall("{*}si")]
        m = {i: matrix(z, i, strings) for i in (21, 27, 28, 33, 34, 39, 40, 41, 42)}
    # Within the OCT tables only. A positional agreement does not identify an eye.
    check(m[21][1,1] == "Fig 6a" and m[21][3,2] == 1 and m[21][5,2] == 3,
          "Unexpected summary dates")
    mismatches = []
    for sheet, row in ((27, 3), (33, 5)):
        for col in range(3, 37):
            avg = sum(m[sheet][r,col] for r in range(3,11)) / 8
            if abs(avg - m[21][row,col]) > D(".01"):
                mismatches.append((sheet, col, avg, m[21][row,col].quantize(D(".01"))))
    check(mismatches == [(33,12,D("5.25"),D("9.88"))], "OCT positions")
    levels = {l: Counter() for l in LEVELS}
    profiles, overlap, margins = {}, set(), []
    for g, group in enumerate("AB"):
        x, y = [erg(m[i + g], "Fig S4" + "abcd"[i + g - 39]) for i in (39, 41)]
        check((x[1:], y[1:]) == (((1, 0), (0, 1)), ((1, 0), (1, 0)))[g], "Missingness")
        ids = x[0].keys() & y[0].keys()
        check(len(ids) == (15, 16)[g] and not overlap.intersection(ids), "Animal keys")
        overlap.update(ids)
        for side in "RL":
            for l in LEVELS:
                pairs = [(x[0][i][side, l], y[0][i][side, l]) for i in ids]
                stats = counts(pairs)
                levels[l].update(stats)
                if l == 1:
                    margins.extend((min(a,b,c,d,b-a,d-c), abs(d-b), abs((d-c)-(b-a)))
                                   for (a,b),(c,d) in pairs)
                    profiles[group + side] = stats["down_down"]
    check(all(q > t for q, t in zip(map(min, zip(*margins)), (1, 1, 2))), "DA10 sign margin")
    # Only counts at the separating thresholds are retained. Zero-containing
    # columns count as unknown in the guarded calculation, within the same 17.
    oct_rows = []
    for guard in (0, 1):
        for k, stratum in enumerate(STRATA):
            g, side = k // 2, stratum[1]
            u, v = [oct_columns(m[i + g], "Fig S3" + letter, side)
                    for i, letter in ((27, "ab"[g]), (33, "gh"[g]))]
            earlier = [s for s, has_zero in u if not (guard and has_zero)]
            later = [s for s, has_zero in v if not (guard and has_zero)]
            # Sum of eight whole-micrometre sites. For a guarded strict decrease
            # the early minus late mean must exceed 1 micrometre.
            max_late = max(later)
            above = sum(p > max_late + guard * 8 for p in earlier)
            oct_rows.append((stratum, guard, len(earlier), len(later), str(D(max_late)/8),
                             above, profiles[stratum]))
    return levels, oct_rows


# Checked aggregate counts suffice to repeat the bounds without raw measurements.
# Columns are labelled in README.md and tested against the source when supplied.
SIGNS = (
    (25, 15, 16, 9, 11, 1), (27, 16, 16, 15, 3, 1), (22, 6, 35, 4, 1, 0),
    (26, 0, 36, 0, 0, 0), (12, 0, 48, 2, 0, 0), (3, 0, 57, 2, 0, 0),
    (2, 0, 57, 3, 0, 0), (0, 0, 60, 2, 0, 0), (0, 0, 57, 3, 2, 0),
)
OCT = (
    ("AR", 0, 17, 17, "30", 16, 14), ("AL", 0, 17, 17, "19.625", 17, 15),
    ("BR", 0, 17, 17, "24.125", 14, 15), ("BL", 0, 17, 17, "16.625", 17, 16),
    ("AR", 1, 17, 16, "30", 15, 14), ("AL", 1, 17, 16, "19.625", 17, 15),
    ("BR", 1, 16, 12, "24.125", 14, 15), ("BL", 1, 17, 17, "16.625", 17, 16),
)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--book", type=Path, help="original source data workbook")
    ap.add_argument("--captions", type=Path, help="supplementary figures PDF to check by digest")
    args = ap.parse_args()
    if args.captions:
        check(sha256(args.captions.read_bytes()).hexdigest() == CAPTIONS, "Unexpected supplement")
    if args.book:
        levels, rows = summary(args.book)
        labels = ("nonpositive_ab", "nonpositive_P", "down_down", "up_up", "down_up", "up_down")
        for level, expected in zip(LEVELS, SIGNS):
            stats = levels[level]
            check(tuple(stats[key] for key in labels) == expected and stats["named"] == 62
                  and stats["tie"] == 0, f"Sign counts at {level}")
        check(tuple(rows) == OCT, "Unexpected OCT counts")
        print("Verified S3 and S4 against the original workbook")
    print("log level, nonpositive a/b, nonpositive P among retained, b/P: -- ++ -+ +-")
    for level, counts_ in zip(LEVELS, SIGNS):
        check(counts_[0] + sum(counts_[2:]) == 62, "Unaccounted eye")
        print(level, *counts_)
    for guard in (0, 1):
        for missing in (0, 1, 17):
            joint = []
            for group, mode, start, end, threshold, above, falls in OCT:
                if mode == guard:
                    check(above <= start <= 17 and falls <= 17 and end <= 17, "Stratum counts")
                    # At most 'missing' members of each of the late and ERG sets
                    # outside the early roster of 17. No alignment by position.
                    joint.append(max(0, above + max(0,end-missing) + max(0,falls-missing) - 34))
            expected = ((56, 48, 0), (48, 40, 0))[guard][(0, 1, 17).index(missing)]
            check(sum(joint) == expected, "Incorrect count bound")
            print("Guard", guard, "outsiders per set", missing, "lower bound", joint, sum(joint))


if __name__ == "__main__":
    main()
