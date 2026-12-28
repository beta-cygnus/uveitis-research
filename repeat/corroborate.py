"""Source cross-check of Bach, Figshare 4246982 v1. No network, no record export."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
from statistics import mean, stdev
from xml.etree.ElementTree import fromstring
from zipfile import ZipFile


DIGEST = "d281c03f624a72baf9928f7c3efea44148d7c7117f5df7309fc499cc1135f125"
EYES = ("OD", "OS")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    check(path.stat().st_size == 88400, "Use the unmodified v1 workbook.")
    raw = path.read_bytes()
    check(sha256(raw).hexdigest() == DIGEST, "Workbook differs from the v1 source.")
    with ZipFile(BytesIO(raw)) as z:
        strings = ["".join(c.itertext()) for c in fromstring(z.read("xl/sharedStrings.xml"))]
        sheet = fromstring(z.read("xl/worksheets/sheet1.xml")).find("{*}sheetData")
    rows = []
    for row in sheet:
        vals = {}
        for cell in row:
            v = cell.findtext("{*}v")
            vals[cell.get("r")[0]] = strings[int(v)] if cell.get("t") == "s" else v
        rows.append(vals)
    head = rows.pop(0)
    check(len(rows) == 456 and len(head) == 19, "Workbook layout")
    return [{h: row.get(k) for k, h in head.items()} for row in rows]


def episodes(rows):
    # Preserve first appearance, as in load.R. The script's typo substitution never fires.
    blocks = defaultdict(dict)
    kept = {}
    pilot = set()
    for r in rows:
        if r["stimName"] != "SCOTOPIC":
            continue
        who, ep = r["subjectPIZ"], int(r["epNum"])
        if ep <= 8:
            pilot.add(who)
            continue
        b = blocks[who].setdefault(ep, 1 + len(blocks[who]))
        eye = r["eyeKey"]
        key = (who, b, eye, round(float(r["flashStrength"]), 6))
        check(key not in kept and EYES[int(r["channel"])] == eye, "Eye or repeated key")
        check(Fraction(r["PeakP1Ampl"]) > 0 and
              float(r["PeakP1Time"]) > float(r["PeakN1Time"]), "Peak fields")
        kept[key] = r
    check(len(kept) == 330 and len(blocks) == 5 and len(pilot & set(blocks)) == 4
          and "EE2068" not in blocks, "Coverage or keys")
    check(all(len(x) == 3 for x in blocks.values()), "Session coverage")
    groups = {b: {m: kept[m, b, "OD", 3] for m in blocks} for b in (1, 2, 3)}
    for a, b, expected in [(1, 2, [31, 31, 31, 32, 32]), (2, 3, [10]*5)]:
        days = sorted(int(groups[b][m]["date"]) - int(groups[a][m]["date"]) for m in blocks)
        check(days == expected, "Date gaps")
        print(f"Eligible blocks {a}-{b}, days by subjectPIZ", dict(Counter(days)))
    ages = [float(r["ageInWeeks"]) for r in groups[1].values()]
    check((min(ages), max(ages)) == (12.1, 12.4), "Ages")
    check(sum(len({g[m]["dateBorn"] for g in groups.values()}) > 1 for m in blocks) == 1,
          "Birth date conflicts")
    at = [b for (_, b, _, s), r in kept.items() if s == .01 and float(r["PeakN1Ampl"]) < 0]
    check(at == [1] and float(kept["E13324", 1, "OS", .01]["PeakN1Ampl"]) < 0,
          "Fig. 2 outlier clue")
    print("At 0.01, negative N1 counts by eligible block:", [at.count(b) for b in groups])
    print("At 10, across-eye N1 sample SD (uV):",
          [round(stdev(float(kept[m, b, e, 10]["PeakN1Ampl"]) for m in blocks
                       for e in EYES), 1) for b in groups])
    return kept, groups


def pairs(groups, a, b, names):
    def mapping(g):
        return {re.search(r"[1-5]", r["subjectName"])[0] if names else m: m
                for m, r in groups[g].items()}
    x, y = mapping(a), mapping(b)
    check(len(x) == 5 and x.keys() == y.keys(), "Pair keys")
    out = [(x[k], y[k]) for k in x]
    check(sum(i != j for i, j in out) == 2*names, "Label conflicts")
    return out


def verify(kept, groups, a, b, names):
    links = pairs(groups, a, b, names)
    print(f"Blocks {a}-{b},", "name-number stress" if names else "subjectPIZ")
    for strength in (3, 10):
        xy = [(float(kept[i, a, e, strength]["PeakP1Ampl"]),
               float(kept[j, b, e, strength]["PeakP1Ampl"])) for i, j in links for e in EYES]
        avg = mean(v for pair in xy for v in pair)
        helper = 196 * mean(stdev(pair) for pair in xy) / avg
        width = 196 * stdev(y - x for x, y in xy) / avg
        print(f"  Strength {strength}, relative helper {helper:.2f}%, SD half-width {width:.2f}%")
    flags, timing = [], []
    for i, j in links:
        x, y = [[Fraction(kept[m, k, e, 3]["PeakP1Ampl"]) for e in EYES]
                for m, k in ((i, a), (j, b))]
        p, q = [[float(kept[m, k, e, 3]["PeakP1Time"]) for e in EYES]
                for m, k in ((i, a), (j, b))]
        timing.append((abs(q[0] - q[1]), max(abs(t - u) for t, u in zip(p, q))))
        for e in (0, 1):
            f = 1 - e
            ratios = y[e]/x[e], y[e]/y[f], (y[e]*x[f])/(y[f]*x[e])
            flags.append(tuple(v <= Fraction(4, 5) for v in ratios))
    counts = tuple(map(sum, zip(*flags)))
    print("  At 3 and 20%, temporal / final asymmetry / ratio-change eye counts:", counts)
    if a == 1 and not names:
        patterns = Counter(flags)
        check(patterns == {(False, False, False): 9, (False, True, True): 1}, "Main pattern")
        k = flags.index((False, True, True)) // 2
        others = timing[:k] + timing[k+1:]
        check(all(timing[k][j] > max(t[j] for t in others) for j in (0, 1)), "Timing rank")
        print("  Sole discordant rabbit leads both timing ranks. Maxima in ms:",
              *[max(v) for v in zip(*timing)])
    return counts


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    kept, groups = episodes(read(parser.parse_args().workbook))
    for a, names, expected in [(1, False, (0, 1, 1)), (1, True, (0, 1, 1)),
                               (2, False, (3, 1, 3)), (2, True, (4, 1, 3))]:
        check(verify(kept, groups, a, a+1, names) == expected, "Threshold counts")
    print("Aggregate checks passed.")


if __name__ == "__main__":
    main()
