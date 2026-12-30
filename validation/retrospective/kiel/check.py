"""Paired fundus grades and behavioural measurements in the Kiel EAU dissertation."""
import argparse
import json
from collections import Counter
from pathlib import Path
from decimal import Decimal
from hashlib import sha256
from statistics import median
import re

DIGEST = "085d587d6539d50009c1cc40d042ba3dd0d1c1245ddc9ecbe527355164202d6c"
DAYS = ("entry", "7", "10", "13", "18")


def require(test, label):
    if not test:
        raise ValueError(label)


def scaled(text, scale):
    x = Decimal(text.replace(",", ".")) * scale
    require(x == int(x), "Not an integer at expected precision")
    return int(x)


def read(path):
    import pypdfium2
    require(sha256(path.read_bytes()).hexdigest() == DIGEST, "Unexpected dissertation")
    records, ids, membership = {}, set(), {}
    with pypdfium2.PdfDocument(str(path)) as doc:
        for index, n in enumerate((27, 34, 34, 34, 18), start=77):
            page = doc[index]
            text = page.get_textpage()
            edges = (65, 109, 143, 171, 215, 253, 301, 343, 382)
            for i in range(n):
                y = (634 if index == 77 else 766) - 20.28 * i
                cells = [text.get_text_bounded(a + 1, y - 6, b - 1, y + 6).strip()
                         for a, b in zip(edges, edges[1:])]
                seq, mouse, side, visit, group = map(int, cells[:5])
                acuity, contrast, fundus = [scaled(cell, scale)
                                            for cell, scale in zip(cells[5:], (1000, 100, 2))]
                key = mouse, side, visit
                require(key not in records and seq not in ids, "Duplicate record")
                require(side in (0, 1) and group in (0, 1) and visit in range(5), "Invalid code")
                require(0 <= acuity <= 600 and fundus in (0, 1, 2, 4, 6, 8), "Unexpected scale")
                require(membership.setdefault(mouse, group) == group, "Inconsistent mouse group")
                records[key] = group, fundus, acuity, contrast
                ids.add(seq)
    require(len(records) == 147, "Unexpected count")
    return records


HERE = Path(__file__).resolve().parent
FLOOR = 61  # 0.001 cycles per degree
NA = 77700  # 0.01 percentage points
ND = 99900


def measured(c):
    return c not in (NA, ND)


def visit_counts(eyes):
    # n, animals, complete pairs, acuity median *1000, below floor,
    # numeric contrast, not detected, not tested.
    n = len(eyes)
    mice = len({m for m, _ in eyes})
    return [n, mice, n - mice, median([a for _, a, _ in eyes.values()]),
            sum(a == 0 for _, a, _ in eyes.values()),
            sum(measured(c) for _, _, c in eyes.values()),
            sum(c == ND for _, _, c in eyes.values()),
            sum(c == NA for _, _, c in eyes.values())]


def changes(pairs):
    # Rows lower / equal / higher grade. Columns higher / lower / tied
    # numeric acuity and below-floor at both visits, in that order.
    counts = [[0] * 4 for _ in range(3)]
    ctr = [0] * 4  # both numeric, early only, later only, neither
    for (f, a, c), (g, b, d) in pairs:
        row = 0 if g < f else 1 if g == f else 2
        col = 0 if b > a else 1 if b < a else 2 if b else 3
        counts[row][col] += 1
        ctr[2 * int(not measured(c)) + int(not measured(d))] += 1
    return {"grade_by_acuity": counts, "numeric_contrast": ctr}


def late(pairs):
    # A coded zero stands for [0,61) in 0.001 cpd. Enclose it by [0,61].
    before, after = zip(*pairs)
    a = [x for _, x, _ in before]
    b = [x for _, x, _ in after]
    hi = lambda q: q if q else FLOOR
    rises = Counter()
    for (f,x,c), (g,y,d) in pairs:
        if measured(c) and measured(d):
            require(g >= f, "Unexpected paired contrast in falling grades")
            rises["improved" if d < c else "worse" if d > c else "tie"] += 1
        elif measured(d):
            require(c == ND and not x and y > 0, "Check newly measured contrasts")
        else:
            require(c == d == ND and x == y == 0, "Check missing contrasts")
    early = [c for _,_,c in before if measured(c)]
    old = [d for (_,_,c),(_,_,d) in pairs if measured(d) and measured(c)]
    new = [d for (_,_,c),(_,_,d) in pairs if measured(d) and not measured(c)]
    return {
        "endpoint_medians_milli": [median(a), median(b)],
        "endpoint_difference_bounds_milli": [median(b)-median(list(map(hi,a))),
                                              median(list(map(hi,b)))-median(a)],
        "paired_median_milli": median([y-x for x,y in zip(a,b)]),
        "paired_median_bounds_milli": [median([y-hi(x) for x,y in zip(a,b)]),
                                        median([hi(y)-x for x,y in zip(a,b)])],
        "threshold_medians_hundredths": [median(early), median(old+new), median(old)],
        "threshold_separation": min(new) > max(early+old),
        "threshold_pairs": [rises[k] for k in ("improved", "tie", "worse")],
    }


def build(records):
    out = {}
    for group, label in ((1, "EAU"), (0, "control")):
        visits = [{(m,s):(f,a,c) for (m,s,v),(g,f,a,c) in records.items()
                   if g == group and v == t} for t in range(5)]
        for eyes in visits:
            require(all(c in (ND,NA) or 0 < c <= 10000 for f,a,c in eyes.values()),
                    "Unexpected contrast coding")
            require(all(a == 0 or a >= FLOOR for f,a,c in eyes.values()), "Floor code")
        summary = {day:visit_counts(eyes) for day,eyes in zip(DAYS, visits)}
        expected = [32,32,24,16,8] if group else [7]*5
        require([len(v) for v in visits] == expected, "Unexpected cohort counts")
        require(all(y.keys() <= x.keys() for x,y in zip(visits,visits[1:])), "Non-nested dates")
        if group:
            # Fundus categories in Table 5. No OCT scores are keyed by eye.
            grades = [[sum(f == k for f,a,c in eyes.values()) for k in (0,1,2,4,6,8)]
                      for eyes in visits]
            require(grades == [[32,0,0,0,0,0],[32,0,0,0,0,0],[8,10,2,2,0,2],
                               [0,1,1,0,2,12],[0,0,1,2,4,1]], "Table 5")
            require([visit_counts(v)[3] for v in visits] == [428,428,397,0,244], "Table 7")
            require(max(a for _,a,_ in visits[4].values()) == 397, "Day 18 maximum")
        out[label] = {"visits":summary}
        for i in (1,2,3):
            start, end = visits[i], visits[i+1]
            pairs = [(start[k], end[k]) for k in end]
            out[label][DAYS[i]+"-"+DAYS[i+1]] = changes(pairs)
            if group and i == 3:
                out["late"] = late(pairs)
    return out


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--pdf", type=Path, help="original Kiel dissertation, requires pypdfium2")
    args = cli.parse_args()
    data = json.loads((HERE / "aggregate.json").read_text(encoding="utf-8"))
    if args.pdf:
        require(build(read(args.pdf)) == data, "Disagreement with original appendix")
        print("Rebuilt all aggregates from 147 eye-visits")
    for group in ("EAU", "control"):
        panel = data[group]
        visits = panel["visits"]
        expected = (112,88,18,6) if group == "EAU" else (35,31,0,4)
        totals = tuple(sum(v[i] for v in visits.values()) for i in (0,5,6,7))
        require(totals == expected, "Observations or code counts")
        for n, mice, bilateral, med, low, numeric, nd, na in visits.values():
            require(n == numeric + nd + na == mice + bilateral, "Visit denominators")
        for i in (1,2,3):
            start, end = DAYS[i:i+2]
            key = start + "-" + end
            rows = panel[key]["grade_by_acuity"]
            lower = rows[0]
            others = [a+b for a,b in zip(*rows[1:])]
            n = visits[end][0]
            both, first, last, neither = panel[key]["numeric_contrast"]
            require(n == sum(lower) + sum(others) == both + first + last + neither,
                    "Matched denominator")
            require(both + last == visits[end][5], "Numeric endpoint count")
            print(group, key, "paired", n, "of", visits[start][0],
                  "lower grade", lower, "others", others, "numeric twice", both)
    final = data["EAU"]["13-18"]
    lower, same, higher = final["grade_by_acuity"]
    require((lower, same, higher) == ([3,0,0,1], [1,0,0,1], [0,1,1,0]), "Late directions")
    require(final["numeric_contrast"] == [2,0,4,2], "Contrast composition")
    late = data["late"]
    m0,m1 = late["endpoint_medians_milli"]
    lo,hi = late["paired_median_bounds_milli"]
    low,high = late["endpoint_difference_bounds_milli"]
    require(0 < lo <= late["paired_median_milli"] <= hi < low <= m1-m0 <= high, "Intervals")
    early, later, paired_later = late["threshold_medians_hundredths"]
    require(later > early > paired_later and late["threshold_pairs"] == [1,1,0]
            and late["threshold_separation"], "Contrast summary")
    print("Median paired acuity change enclosure in cpd", lo/1000, hi/1000)
    print("Difference of visit medians enclosure in cpd", low/1000, high/1000)
    print("Contrast median % early, late, late in paired subset", early/100, later/100, paired_later/100)


if __name__ == "__main__":
    main()
