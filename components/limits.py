"""Sharp support for paired decline and joint counts over projected eye histories."""
import argparse
import csv
from fractions import Fraction
from itertools import pairwise
from io import StringIO
from collections import defaultdict
from input import HERE, load, check

SCORES = ("total", "omit_S", "omit_SR", "vitreous")
SPECS = ((3, 1), (3, 2), (4, 1))
# Encode (number declining, number joint). Neither can exceed 132 for this cohort.
STEP = 133


def pairs(v, score, cap):
    """All feasible (score_A, S_A, score_B, S_B) tuples, without assignment weights."""
    check(score in SCORES, score)
    total = v.scores()[score]
    high = min(v.vitreous, 4)
    if score != "vitreous":
        high += v.upper
    if score in ("total", "omit_S"):
        high += min(v.layer, 4)
    low = total - high - (v.structure if score == "total" else 0)
    for s in range(max(0, v.structure-cap), min(v.structure, cap)+1):
        for g in range(low, high+1):
            a = g + (s if score == "total" else 0)
            yield a, s, total - a, v.structure - s


def step(i, j, k):
    a = i[0] - j[0] >= k
    b = i[2] - j[2] >= k
    return STEP*(a+b) + (a and j[1]-i[1] >= k) + (b and j[3]-i[3] >= k)


def mask(t, score, subset, k):
    check(subset in ("all", "declining"), subset)
    return [subset == "all" or a.scores()[score] - b.scores()[score] >= k
            for a, b in pairwise(t)]


def layers(t, score, cap, k, selected):
    """Bit b is one iff an included prefix through a given state can tally b."""
    levels = [{s: 1 for s in pairs(t[0], score, cap)}]
    for v, use in zip(t[1:], selected, strict=True):
        prev = levels[-1]
        stage = {}
        merged = 0
        if not use:
            for z in prev.values():
                merged |= z
        for j in pairs(v, score, cap):
            support = merged
            if use:
                for i, z in prev.items():
                    support |= z << step(i, j, k)
            stage[j] = support
        levels.append(stage)
    return levels


def bits(number):
    while number:
        bit = number & -number
        yield bit.bit_length() - 1
        number ^= bit


def combine(a, b):
    if a.bit_count() > b.bit_count():
        a, b = b, a
    output = 0
    for shift in bits(a):
        output |= b << shift
    return output


def n3(pair, cap):
    return int(pair[1] == 3) + int(pair[3] == 3) if cap == 3 else 0


def solve(data, score, subset, cap, k, target):
    """Sum accessible support by terminal count, retaining all prefixes for witnesses."""
    check(sum(2*(len(t)-1) for t in data) < STEP, "Larger cohort needs larger stride")
    cohort = [{0: 1}]
    books = []
    for t in data:
        included = mask(t, score, subset, k)
        levels = layers(t, score, cap, k, included)
        bycount = defaultdict(int)
        for j, support in levels[-1].items():
            bycount[n3(j, cap)] |= support
        books.append((levels, bycount, included))
        current = defaultdict(int)
        for y, old in cohort[-1].items():
            for change, add in bycount.items():
                if y + change <= target:
                    current[y + change] |= combine(old, add)
        cohort.append(current)
    check(cohort[-1].get(target, 0), "No feasible histories")
    return list(bits(cohort[-1][target])), cohort, books


def present(z, i):
    return i >= 0 and bool(z & (1 << i))


def backtrace(value, cohort, books, cap, k, target):
    out = []
    for prior, (levels, endings, selected) in reversed(list(zip(cohort[:-1], books, strict=True))):
        count, tally = next((n, p) for n, opts in endings.items() for p in bits(opts)
                            if present(prior.get(target-n, 0), value-p))
        target -= count
        value -= tally
        last = next(j for j, z in levels[-1].items() if n3(j, cap) == count and present(z, tally))
        path = [last]
        for level, use in reversed(list(zip(levels[:-1], selected, strict=True))):
            last, tally = next((prev, new) for prev, z in level.items()
                               if present(z, new := tally - (step(prev, last, k) if use else 0)))
            path.append(last)
        check(tally == 0, "Unconsumed prefix")
        out.append(list(reversed(path)))
    check(target == value == 0, "Unconsumed cohort")
    return list(reversed(out))


def extrema(values):
    def ratio(v):
        d, q = divmod(v, STEP)
        return Fraction(q, d)
    with_denominator = [v for v in values if v >= STEP]
    ends = {"joint_min": min(values, key=lambda v: (v % STEP, -v)),
            "joint_max": max(values, key=lambda v: (v % STEP, v))}
    if with_denominator:
        ends.update(ratio_min=min(with_denominator, key=lambda v: (ratio(v), -v)),
                    ratio_max=max(with_denominator, key=lambda v: (ratio(v), v)))
    return ends


def verify(data, score, cap, k, subset, paths, target, value):
    total = 0
    for t, path in zip(data, paths, strict=True):
        for v, j in zip(t, path, strict=True):
            check(j in pairs(v, score, cap), "Infeasible witness")
        for use, (a, b) in zip(mask(t, score, subset, k), pairwise(path), strict=True):
            for pos in (0, 2):
                if use and a[pos] - b[pos] >= k:
                    total += STEP + int(b[pos+1] - a[pos+1] >= k)
    check(total == value, "Witness count")
    check(sum(n3(p[-1], cap) for p in paths) == target, "Terminal constraint")


def encode(rows):
    s = StringIO()
    w = csv.DictWriter(s, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return s.getvalue()


def save(name, rows, write):
    f = HERE / name
    table = encode(rows)
    if write:
        f.write_text(table, encoding="utf8", newline="\n")
    check(f.read_text(encoding="utf8") == table, "Mismatch in " + name)


def compute(data):
    rows, witnesses = [], []
    for cap, k in SPECS:
        target = 6 if cap == 3 else 0
        for score in SCORES:
            for subset in ("all", "declining"):
                key = dict(score=score, subset=subset, cap=cap, k=k)
                support, groups, books = solve(data, score, subset, cap, k, target)
                ends = extrema(support)
                row = dict(key, eye_intervals=2*sum(sum(book[-1]) for book in books),
                           pairs=len(support), decline_min=support[0]//STEP,
                           decline_max=support[-1]//STEP)
                check(len(ends) == 4, "No positive denominator")
                for bound, value in ends.items():
                    d, q = divmod(value, STEP)
                    if bound.startswith("joint"):
                        row[bound] = q
                    else:
                        row[bound + "_n"] = q
                        row[bound + "_d"] = d
                    paths = backtrace(value, groups, books, cap, k, target)
                    verify(data, score, cap, k, subset, paths, target, value)
                    for t, path in zip(data, paths, strict=True):
                        witness = dict(key, bound=bound, n=q, d=d, mouse=t[0].mouse)
                        for i, field in enumerate(("score_A", "structure_A", "score_B", "structure_B")):
                            witness[field] = "|".join(str(j[i]) for j in path)
                        witnesses.append(witness)
                rows.append(row)
    return rows, witnesses


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    rows, witnesses = compute(load())
    save("bounds.csv", rows, args.write)
    save("witnesses.csv", witnesses, args.write)
    print(len(rows), "sharp supports and", len(witnesses)//6, "verified six-mouse witnesses")


if __name__ == "__main__":
    main()
