"""Deterministic repeat tests. Python 3.10+ standard library. See README.md."""
import argparse
import csv
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations
from math import sqrt
from pathlib import Path
from statistics import mean, median, pstdev, stdev

from melbourne import HERE, read, V1, V2, control, require

RAT = "889bb6d9fd7bc0dbe031d0535989bb1ad00810d8444b55d4903a93eb420a9032"
DARK = "7523f15e9809c9770a110a1fc1686678f52bdcc26a8bec7004b8ede45f89fc7b"
LIGHT = "ba27d2d8ef4c42db8923f03a446034a16be5283d6c5984c0561b339ea981af92"
CAPS = [Q(t, 100) for t in (105, 110, 115, 120)]
ERRORS = [Q(t, 100) for t in (0, 1, 5, 10, 15, 20)]


def show(*values):
    return " ".join(f"{float(x):.6f}" for x in values)


def reports(file, expected):
    path = HERE/file
    require(sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == expected)
    with path.open(encoding="utf-8", newline="") as f:
        visits = {}
        for row in csv.DictReader(f):
            key = (int(row.pop("code")), int(row.pop("day")))
            require(key not in visits and key[1] in (12, 20))
            visits[key] = {k: Q(v) if k != "time" else v for k, v in row.items()}
    return visits


def check_reports():
    d, l = reports("dark.csv", DARK), reports("light.csv", LIGHT)
    require(len(d) == 20 and len(l) == 14)
    require(sorted(r["page"] for records in [d, l] for r in records.values()) == list(range(1, 35)))
    for records in (d, l):
        for key, row in records.items():
            code, day = key
            require((code, 32-day) in records)
            require(d[key]["time"] == row["time"])
            for s in ("R", "L"):
                require(0 < row["at_"+s] < row["bt_"+s])
                a, b = row["a_"+s], row["b_"+s]
                require(min(a, b) > 0)
                if records is d:
                    # b/a is printed with roughly two significant digits.
                    # Check overlap at half a final displayed digit for A and B.
                    ratio = row["ba_"+s]
                    half = Q(1, 2) if ratio >= 10 else Q(1, 20)
                    ua = Q(1, 20) if a >= 10 else Q(1, 200)
                    ub = Q(1, 2) if b >= 100 else Q(1, 20)
                    require((b-ub)/(a+ua) <= ratio+half and (b+ub)/(a-ua) >= ratio-half)
    return d, l


def records_at(records, k, side):
    return tuple(records[k, day][wave + "_" + side]
                 for day in (12, 20) for wave in ("a", "b"))


def fit(pair):
    a, b, x, y = pair
    require(min(a, b, x, y, b-a, y-x) > 0)
    g = (y-x)/(b-a)
    u = x-g*a
    require(y-g*b == u)
    return g, u


def outside(ratio, cap):
    return not 1/cap <= ratio <= cap


def flash(pair, raw=False):
    """An endpoint and error radius multiplier at each visit."""
    a, b, x, y = pair
    return b-a, a+b if raw else abs(b-a), y-x, x+y if raw else abs(y-x)


def scalar(x, y):
    require(x > 0 and y > 0)
    return x, x, y, y


def compatible(endpoints, q, cap=None):
    """Intersect signed endpoint rectangles with y = g*x, g positive."""
    lo, hi = (1/cap, cap) if cap else (Q(0), None)
    for x, rx, y, ry in endpoints:
        # g * (x - q rx) <= y + q ry,  -g * (x + q rx) <= -y + q ry
        for m, c in ((x-q*rx, y+q*ry), (-x-q*rx, -y+q*ry)):
            if m > 0:
                hi = c/m if hi is None else min(hi, c/m)
            elif m < 0:
                lo = max(lo, c/m)
            elif c < 0:
                return False
    return hi is None or (hi > 0 and lo <= hi)


def tolerance(ratios):
    require(min(ratios) > 0)
    h = sqrt(max(ratios)/min(ratios))
    return (h-1)/(h+1)


def stats(label, rows):
    print(label, len(rows))
    for name, v in zip(("A", "B", "D"), (
            [(a, x) for a, b, x, y in rows],
            [(b, y) for a, b, x, y in rows],
            [(b-a, y-x) for a, b, x, y in rows])):
        diff = [y-x for x, y in v]
        print(name, "means, change, mean abs change, extrema", show(
            *map(mean, zip(*v)), mean(diff), mean(map(abs, diff)), min(diff), max(diff)))
    gs, us = zip(*(fit(pair) for pair in rows))
    print("g then u, min median max", show(min(gs), median(gs), max(gs),
                                         min(us), median(us), max(us)))
    print("Outside caps", [sum(outside(g, cap) for g in gs) for cap in CAPS])
    print("one scale across all D, endpoint tolerance", show(tolerance(gs)))
    print("u needed even after fitting g, per-date min, worst",
          show(max(abs(u)/(1+g) for g, u in zip(gs, us))))
    return gs


def challenge(label, groups):
    print(label, "incompatible at 0 1 5 10 15 20 pct",
          [sum(not compatible(group, e) for group in groups) for e in ERRORS])



def human_summary(rows):
    """Compute aggregate-only metrics. No human records are written or printed."""
    vals = {}
    selected = [tuple(map(Q, r[:6])) for r in rows]
    pairs = [(a, b, x, y) for a, b, f, x, y, h in selected]
    gains, offsets = zip(*(fit(pair) for pair in pairs))
    vals["erg_n"] = len(rows)
    oct_set = [i for i, r in enumerate(rows) if r[6] and r[7]]
    vals["oct_erg_n"] = len(oct_set)
    vals["oct_erg_outside_110"] = sum(outside(gains[i], CAPS[1]) for i in oct_set)
    for name, endpoints in [
            ("a", [(a, x) for a, b, x, y in pairs]),
            ("b", [(b, y) for a, b, x, y in pairs]),
            ("f", [(f, h) for a, b, f, x, y, h in selected]),
            ("peak", [(b-a, y-x) for a, b, x, y in pairs])]:
        for what, total in [
                ("before", sum(u for u, v in endpoints)),
                ("after", sum(v for u, v in endpoints)),
                ("abs_change", sum(abs(v-u) for u, v in endpoints))]:
            require((10*total).denominator == 1)
            vals[name+"_"+what+"_tenths"] = int(10*total)
    for name, seq in [("factor", gains), ("offset", offsets)]:
        for stat in (min, median, max):
            vals[name+"_"+stat.__name__] = show(stat(seq))
    vals["one_factor_all_tolerance"] = show(tolerance(gains))
    for cap in CAPS:
        tag = str(int(100*cap))
        vals["outside_"+tag] = sum(outside(g, cap) for g in gains)
        vals["alternative_b_outside_"+tag] = sum(outside(y/b, cap) for a, b, x, y in pairs)
    flicker = [scalar(f, h) for a, b, f, x, y, h in selected]
    fq = [h/f for a, b, f, x, y, h in selected]
    direct = [[flash(r), fr] for r, fr in zip(pairs, flicker)]
    for endpoint, g, h in zip(direct, gains, fq):
        for e in ERRORS:
            require(compatible(endpoint, e) == (max(g, h)/min(g, h) <= ((1+e)/(1-e))**2))
    vals["max_flash_flicker_tolerance"] = show(max(tolerance(q) for q in zip(gains, fq)))
    for name, tests in [
            ("peak_f", direct),
            ("raw_f", [[flash(r, True), fr] for r, fr in zip(pairs, flicker)]),
            ("no_offset", [[scalar(a, x), scalar(b, y)] for a, b, x, y in pairs]),
            ("alternative_b_f", [[scalar(b, y), fr] for (a, b, x, y), fr in zip(pairs, flicker)])]:
        for e in ERRORS:
            vals[name+"_fail_"+str(int(100*e))] = sum(not compatible(test, e) for test in tests)
    certain = possible = 0
    for a, b, x, y in pairs:
        low, high = (y-x-Q(1, 10))/(b-a+Q(1, 10)), (y-x+Q(1, 10))/(b-a-Q(1, 10))
        certain += high < 1/CAPS[1] or low > CAPS[1]
        possible += low < 1/CAPS[1] or high > CAPS[1]
    vals["outside_110_rounding_min"] = certain
    vals["outside_110_rounding_max"] = possible
    return {k: str(v) for k, v in vals.items()}


def people(book, earlier):
    target = HERE/"human.csv"
    require(sha256(target.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == "ef6eb3799074eb5718b64319fc004d8775732314502d71849c7a4540fb925231")
    with target.open(encoding="utf-8", newline="") as f:
        hdr, *records = csv.reader(f)
    facts = dict(records)
    require(hdr == ["aggregate", "value"] and len(facts) == len(records))
    if book:
        source = read(book, V2)
        require(human_summary(control(source)) == facts)
        if earlier:
            require(source[1:] == read(earlier, V1)[1:])
    print("Human, source matched" if book else "Human, archived aggregate checks only")
    q = {k: Q(v) for k, v in facts.items()}
    require(q["erg_n"] == 17 and q["oct_erg_n"] == 13 and q["oct_erg_outside_110"] == 7)
    for moment in ("before", "after"):
        suffix = "_"+moment+"_tenths"
        require(q["b"+suffix] - q["a"+suffix] == q["peak"+suffix])
    for endpoint in ("a", "b", "peak", "f"):
        m = [q[endpoint+"_"+t+"_tenths"]/(10*q["erg_n"])
             for t in ("before", "after", "abs_change")]
        require(abs(m[1]-m[0]) <= m[2])
        print(endpoint, "means then change and mean absolute change", show(m[0], m[1], m[1]-m[0], m[2]))
    for name in ("peak_f", "raw_f", "no_offset", "alternative_b_f"):
        ns = [int(facts[name+"_fail_"+str(int(e*100))]) for e in ERRORS]
        require(17 >= ns[0] and ns == sorted(ns, reverse=True) and ns[-1] >= 0)
        print(name, "incompatible at 0 1 5 10 15 20 pct", ns)
    ns = [int(facts["outside_"+str(int(g*100))]) for g in CAPS]
    require(q["outside_110_rounding_min"] <= ns[1] <= q["outside_110_rounding_max"])
    require(ns == [11, 10, 6, 3])
    print("Outside caps", ns)


def rats():
    d, l = check_reports()
    codes, both = [sorted({k for k, t in z}) for z in [d, l]]
    require(codes == [1, 2, 3, 4, 5, 6, 7, 8, 9, 13] and both == [1, 3, 4, 6, 7, 8, 13])
    strict = [k for k in codes if k != 9]  # p.31 spells the token differently from p.34
    for keys in (codes, strict, both):
        print("Initial right eye, n", len(keys), "mean popSD sampleSD range")
        for field in ("at_R", "bt_R", "a_R", "b_R"):
            a = [d[k, 12][field] for k in keys]
            print(field, show(mean(a), pstdev(a), stdev(a), max(a)-min(a)))
    for side in ("R", "L"):
        pairs = {k: records_at(d, k, side) for k in codes}
        gs = stats("Rat DA "+side, list(pairs.values()))
        if side == "R":
            require(all(outside(g, CAPS[1]) for g in gs))
        stats("Rat DA stable token "+side, [pairs[k] for k in strict])
        stats("Rat DA with photopic pages "+side, [pairs[k] for k in both])
        for t in ["at_", "bt_"]:
            dt = [d[k, 20][t+side]-d[k, 12][t+side] for k in codes]
            for tag, sub in [("numeric", codes), ("stable token", strict), ("stable header", both)]:
                shift = [v for k, v in zip(codes, dt) if k in sub]
                print(t, tag, "ms change min median max, earlier n", show(min(shift), median(shift), max(shift)), sum(v < 0 for v in shift))
        for k, pair in pairs.items():
            g, u = fit(pair)
            print(side, k, "D0 D1 g u min per date", show(pair[1]-pair[0], pair[3]-pair[2], g, u, abs(u)/(1+g)))
        photo = {k: records_at(l, k, side) for k in both}
        print("LA peak signs", [(k, (b > a), (y > x)) for k, (a, b, x, y) in photo.items() if min(b-a, y-x) <= 0])
        for raw in [False, True]:
            triplets = [[flash(pairs[k], raw), flash(photo[k], raw),
                         scalar(l[k, 12]["f_"+side], l[k, 20]["f_"+side])] for k in both]
            challenge(side+(" DA LA F raw" if raw else " DA LA F"), triplets)
            challenge(side+(" DA F raw" if raw else " DA F"), [[a, f] for a, b, f in triplets])
    for raw in [False, True]:
        eyes = [[flash(records_at(d, k, side), raw) for side in ("R", "L")] for k in codes]
        for tag, sub in [("numeric", codes), ("stable token", strict), ("stable header", both)]:
            challenge("R and L paired DA "+tag+(" raw" if raw else ""), [row for k, row in zip(codes, eyes) if k in sub])
    # Sign reversal in the seven-member subset, with every seven-member selection as sensitivity.
    changes = {k: d[k, 20]["b_R"]-d[k, 12]["b_R"] for k in codes}
    subsets = [mean(changes[k] for k in group) for group in combinations(codes, 7)]
    print("All seven-record subsets", len(subsets), "below zero", sum(v < 0 for v in subsets),
          "extrema", show(min(subsets), max(subsets)))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", type=Path, help="check the source version only")
    parser.add_argument("--book", type=Path, help="Tran 2023 revised workbook")
    parser.add_argument("--earlier", type=Path, help="original file in the same deposit")
    args = parser.parse_args()
    if args.earlier and not args.book:
        parser.error("supply --book to compare file versions")
    if args.pdf:
        require(sha256(args.pdf.read_bytes()).hexdigest() == RAT)
    people(args.book, args.earlier)
    rats()
    print("PASS deterministic checks, manual rat extraction requires visual review")


if __name__ == "__main__":
    main()
