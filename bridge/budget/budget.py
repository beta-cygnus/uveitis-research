"""Exact visit-budget check for the primary six-mouse archive, weeks 1 to 12."""
import argparse
import csv
from itertools import groupby
from pathlib import Path


HERE = Path(__file__).resolve().parent
MICE = tuple(f"M{i}" for i in range(1, 7))
HEADER = ("visits", "max_windows", "min_worst_missed", "min_mice_at_max",
          "max_mice_at_max", "max_with_all_mice", "max_with_forced", "max_with_all_seven")


def bits(rows, label):
    return {m: sum(1 << (int(r["start"])-1) for r in rows
                   if r["mouse"] == m and int(r[label])) for m in MICE}


def full_runs(edges):
    # Consecutive candidate edges form paths. Each covered edge needs both endpoints.
    lengths = []
    for v in edges.values():
        for digit, run in groupby(f"{v:011b}"):
            if digit == "1":
                lengths.append(len(list(run)))
    return sorted(lengths, reverse=True)


def cost(lengths, target):
    if target == 0:
        return 0
    capacity = 0
    for j, length in enumerate(lengths, 1):
        capacity += length
        if capacity >= target:
            return target+j
    raise ValueError("Unreachable target")


def choose(edges, seven):
    # Exhaust all 4096 visit subsets per mouse. Keep maxima for each exact cost,
    # number represented, inclusion of the forced window and all bilateral examples.
    states = {(0, 0, True, True): 0}
    for m in MICE:
        single = {}
        for visits in range(1 << 12):
            covered = visits & (visits >> 1) & edges[m]
            anchor = m != "M4" or bool(covered & (1 << 6))
            key = visits.bit_count(), int(covered != 0), anchor, (covered & seven[m]) == seven[m]
            single[key] = max(single.get(key, -1), covered.bit_count())
        merged = {}
        for (b, n, a, e), value in states.items():
            for (c, r, x, y), count in single.items():
                key = b+c, n+r, a and x, e and y
                merged[key] = max(merged.get(key, -1), value+count)
        states = merged
    return states


def frontier(edges, seven):
    runs = full_runs(edges)
    assert runs == [10, 10, 8, 8, 6, 5, 2, 1]
    states = choose(edges, seven)
    for b in range(73):
        choices = [(k, n, a, e) for (c, n, a, e), k in states.items() if c <= b]
        best = max(k for k, *_ in choices)
        assert best == max(i for i in range(51) if cost(runs, i) <= b)
        represented = [n for k, n, _, _ in choices if k == best]
        yield (b, best, 50-best, min(represented), max(represented),
               max((k for k, n, _, _ in choices if n == 6), default=""),
               max((k for k, _, a, _ in choices if a), default=""),
               max((k for k, _, _, e in choices if e), default=""))


def reuse(edges, chosen):
    visits = {m: s | (s << 1) for m, s in chosen.items()}
    cost = sum(v.bit_count() for v in visits.values())
    coverage = sum((v & (v >> 1) & edges[m]).bit_count() for m, v in visits.items())
    return cost, coverage


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=HERE.parent / "eligibility.csv")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    with args.source.open(encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["mode"] == "primary"]
    assert sorted((r["mouse"], int(r["start"])) for r in rows) == [
        (m, w) for m in MICE for w in range(1, 12)]
    edges, seven = bits(rows, "possible"), bits(rows, "both")
    assert sum(v.bit_count() for v in seven.values()) == 7
    assert all((v & edges[m]) == v and v for m, v in seven.items())
    results = list(frontier(edges, seven))
    for key, target in {"both": (14, 8), "V_fall": (44, 25), "either": (60, 43),
                        "possible": (58, 50), "all": (72, 50)}.items():
        assert reuse(edges, bits(rows, key)) == target
        print(key, "visits and candidate coverage after reuse", *target)
    print(*HEADER)
    for i in (14, 24, 36, 48, 58):
        print(*results[i])
    path = HERE / "budget.csv"
    if args.write:
        with path.open("w", encoding="utf-8", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows([HEADER, *results])
    with path.open(encoding="utf-8", newline="") as f:
        assert list(csv.reader(f)) == [list(map(str, r)) for r in [HEADER, *results]]
    print("All 73 budgets verified by enumeration and run capacities.")


if __name__ == "__main__":
    main()
