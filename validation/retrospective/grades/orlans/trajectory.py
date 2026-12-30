"""Check aggregate arithmetic or recompute from the original Oxford S4 workbook.

Use --book PATH for the eye joins, signs and exact sensitivity calculations.
Add --captions PATH to check the supplement digest. Figure dates were read
manually. Only aggregate results are printed.
"""
import argparse
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import xml.etree.ElementTree as ET
from zipfile import ZipFile


LEVELS = (F(1), F(7, 5))
WINDOWS = ((0, 1), (1, 2), (0, 2))  # months 1–3, 3–6, 1–6
NAMED = (62, 58, 56)
# Positive-pair eyes, mice, both down, both up, b down P up, b up P down.
PAIR = (
    ((62, 31, 60, 2, 0, 0), (55, 29, 53, 1, 0, 1), (54, 28, 54, 0, 0, 0)),
    ((62, 31, 57, 3, 2, 0), (53, 28, 51, 1, 1, 0), (51, 27, 51, 0, 0, 0)),
)
# Identical set of 49 eyes over all dates and both strengths. Same direction order.
COMMON = (
    ((47, 2, 0, 0), (47, 1, 0, 1), (49, 0, 0, 0)),
    ((44, 3, 2, 0), (47, 1, 1, 0), (49, 0, 0, 0)),
)


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def totals():
    for pairs, common in zip(PAIR, COMMON):
        for n, (eyes, mice, *both), fixed in zip(NAMED, pairs, common):
            need(eyes == sum(both) and mice <= eyes <= 2*mice and eyes <= n, "Pair totals")
            need(sum(fixed) == 49 and all(a <= b for a, b in zip(fixed, both)), "Common totals")
            need(both[2:] == list(fixed[2:]), "Opposite signs on both rosters")
    need(sum(sum(row[2:]) for level in COMMON for row in level) == 4, "Discordant comparisons")
    print("Verified aggregate sums. Eye linkage and scale checks require --book.")


def classification(rows):
    counts = Counter()
    for (a, b), (c, d) in rows:
        db, dp = d - b, (d - c) - (b - a)
        need(db != 0 and dp != 0, "A tie requires its own category")
        counts[db > 0, dp > 0] += 1
    return tuple(counts[x] for x in ((False, False), (True, True), (False, True), (True, False)))


def pressure(row, z):
    # q is the normalized b change. r is half the normalized peak change.
    (a, b), (c, d) = row
    q = z * d - (1-z) * b
    r = (z * (d-c) - (1-z) * (b-a)) / 2
    return min(abs(q), abs(r)) if q*r < 0 else F(0)


def minimum(rows):
    """Exact smallest common error radius removing every strict disagreement."""
    lo, hi = F(10, 21), F(11, 21)  # z=h/(1+h), 1/1.10 <= h <= 1.10
    knots = {lo, hi, F(1, 2)}
    lines = {(F(0), F(0))}
    active = []
    for row in rows:
        (a, b), (c, d) = row
        pieces = ((d+b, -b), ((b-a+d-c)/2, (a-b)/2))
        edges = [m*z+n for m, n in pieces for z in (lo, hi)]
        if min(edges) > 0 or max(edges) < 0:
            continue  # Both linear changes share one strict sign throughout.
        active.append(row)
        for m, n in pieces:
            lines.update(((m, n), (-m, -n)))
    for (m, n), (s, t) in combinations(lines, 2):
        if m != s and lo <= (z := (t-n)/(m-s)) <= hi:
            knots.add(z)
    error = min(max((pressure(x, z) for x in active), default=F(0)) for z in knots)
    need(error < min(v for x in rows for pair in x for v in pair), "Positivity limit")
    return error


def parse(book):
    from check import BOOK, erg, matrix
    need(sha256(book.read_bytes()).hexdigest() == BOOK, "Unexpected workbook")
    with ZipFile(book) as data:
        root = ET.fromstring(data.read("xl/sharedStrings.xml"))
        names = ["".join(t.text or "" for t in cell.iterfind(".//{*}t"))
                 for cell in root.findall("{*}si")]
        sheets = [matrix(data, i, names) for i in range(39, 45)]
    rosters = [set().union(*({s.get((3, j)) for j in range(3, 20)} - {None}
                            for s in sheets[g::2])) for g in (0, 1)]
    need(list(map(len, rosters)) == [17, 17] and rosters[0].isdisjoint(rosters[1]), "Roster")
    visits = [{}, {}, {}]
    for i, sheet in enumerate(sheets):
        rows, unnamed, blank = erg(sheet, "Fig S4" + "abcdef"[i])
        need((unnamed, blank) == ((1, 0), (1, 0), (0, 1), (1, 0), (0, 2), (0, 2))[i],
             "Missing profiles")
        for code, eye in rows.items():
            for side in "RL":
                visits[i//2][i%2, code, side] = {
                    F(level): (F(a), F(b)) for (s, level), (a, b) in eye.items()
                    if s == side and F(level) in LEVELS}
    return visits


def check_book(book):
    dates = parse(book)
    need([len(x) for x in dates] == [64, 64, 60], "Named eyes by date")
    for v, day in enumerate(dates):
        for l, level in enumerate(LEVELS):
            values = [x[level] for x in day.values()]
            bad = tuple(sum(p[k] < 0 for p in values) for k in (0, 1))
            expected = ((2, 1), (4, 1))[l] if v == 2 else (0, 0)
            need(bad == expected, "Negative amplitudes")
            need(all(a and b for a, b in values), "Unexpected measured zero")
    named = set.intersection(*map(set, dates))
    need(len(named) == 56, "Three-visit roster")
    mice = lambda eyes: len({k[:2] for k in eyes})
    def eligible(ids, strengths, visits, peak=False):
        return {k for k in ids if all(min(a, b) > 0 and (not peak or b > a)
                for t in visits for l in strengths for a, b in [dates[t][k][l]])}
    common = eligible(named, LEVELS, range(3))
    stricter = eligible(named, LEVELS, range(3), True)
    need((len(common), mice(common), len(stricter), mice(stricter)) == (49, 27, 43, 24),
         "Joint positive profiles")
    need(min(a for day in dates for key in common for level in LEVELS
             for a in day[key][level]) > F(1, 2), "Fixed error must preserve positivity")
    discordant = []
    for l, level in enumerate(LEVELS):
        own = eligible(named, [level], range(3))
        need((len(own), mice(own)) == ((54, 28), (51, 27))[l], "One-strength roster")
        for w, (i, j) in enumerate(WINDOWS):
            keys = dates[i].keys() & dates[j].keys()
            pair = eligible(keys, [level], (i, j))
            def rows(ids):
                return [(dates[i][k][level], dates[j][k][level]) for k in ids]
            need(len(keys) == NAMED[w], "Paired labels")
            need((len(pair), mice(pair), *classification(rows(pair))) == PAIR[l][w], "Pair signs")
            need(classification(rows(common)) == COMMON[l][w], "Matched signs")
            need(classification(rows(stricter))[2:] == COMMON[l][w][2:], "Positive peak signs")
            for k in common:
                e = pressure(rows([k])[0], F(1, 2))
                if e:
                    discordant.append((k, e))
    need(len(discordant) == len({k[:2] for k, e in discordant}) == 4, "Distinct animals")
    need(sum(e > F(1, 2) for k, e in discordant) == 3, "Fixed scale sensitivity")
    print("Verified all windows, 49 common eyes from 27 mice, four affected mice.")
    for w, (i, j) in enumerate(WINDOWS):
        cells = {(k, l): (dates[i][k][l], dates[j][k][l]) for k in common for l in LEVELS}
        results = []
        for group in (lambda k, l: 0, lambda k, l: l, lambda k, l: k[0], lambda k, l: k[:2]):
            groups = {}
            for (k, level), row in cells.items():
                groups.setdefault(group(k, level), []).append(row)
            results.append(max(minimum(group_rows) for group_rows in groups.values()))
        expected = ((692627, 453684, 0, 0), (244977, 0, 244977, 0), (0, 0, 0, 0))
        need(tuple(round(e * 10**6) for e in results) == expected[w], "Scale check")
        print(("1 to 3", "3 to 6", "1 to 6")[w], "months, shared, strength, cohort, animal:",
              *(f"{float(v):.6f}" for v in results))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--book", type=Path)
    parser.add_argument("--captions", type=Path)
    args = parser.parse_args()
    totals()
    if args.captions:
        from check import CAPTIONS
        need(sha256(args.captions.read_bytes()).hexdigest() == CAPTIONS, "Caption digest")
    if args.book:
        check_book(args.book)
