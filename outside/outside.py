"""Directional sensitivity from derived right/left ratios. Python 3.10+, no network."""
import argparse
from collections import Counter
import csv
import math
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
PANELS = {"DMDnull": 12, "Mdx": 16, "Mdx2cv": 16, "Mdx5cv": 16}
PRIOR = "Mdx52"
LEVELS = ("-3.7", "-2.7", "-1.7", "-0.7", "0.3")
DATA = ["control_panel", *("dark_" + i for i in LEVELS), "light_0.3"]
RESULT = ("sample dark_log n dark_right_lower dark_tied light_right_lower light_tied "
          "both_lower dark_only light_only neither difference_pp median_dark_RL "
          "median_light_RL median_darkRL_over_lightRL ratio_below_one meets_both").split()


def check(ok, why):
    if not ok:
        raise ValueError(why)


def read(name, header):
    with (HERE / name).open(encoding="utf-8", newline="") as f:
        lines = csv.reader(f)
        check(next(lines) == header, "Header changed")
        return list(lines)


def load():
    rows = [(tag, *map(float, b)) for tag, *b in read("ratios.csv", DATA)]
    check(Counter(r[0] for r in rows) == PANELS | {PRIOR: 6}, "Panel sizes")
    check(all(len(r) == len(DATA) and all(0 < x < math.inf for x in r[1:]) for r in rows),
          "Incomplete or invalid pair")
    check(len(set(rows)) == len(rows), "Repeated row")
    return rows


def counts(pairs):
    dd, ll = zip(*pairs)
    dark, light = sum(x < 1 for x in dd), sum(y < 1 for y in ll)
    both = sum(x < 1 and y < 1 for x, y in pairs)
    n = len(pairs)
    return (n, dark, dd.count(1), light, ll.count(1), both, dark - both, light - both,
            n - dark - light + both, 100 * (dark - light) / n,
            median(dd), median(ll), median(x / y for x, y in pairs),
            sum(x < y for x, y in pairs), int(2 * dark > n and dark > light))


def summarize(rows):
    out = []

    def add(label, sample, j=4):
        values = counts([(r[1 + j], r[-1]) for r in sample])
        out.append([label, LEVELS[j], *(f"{x:.6f}" if isinstance(x, float) else str(x)
                                       for x in values)])

    current = [r for r in rows if r[0] in PANELS]
    add("current", current)
    for tag in PANELS:
        add(tag, [r for r in current if r[0] == tag])
        add("omit_" + tag, [r for r in current if r[0] != tag])
    for i in range(4):
        add("current", current, i)
    add("prior_only", [r for r in rows if r[0] == PRIOR])
    add("include_prior", rows)
    return out


def flip_margin(rows):
    """Fewest whole-mouse side exchanges to meet both signs. Same exchange for both modes."""
    # Reachable (right lower in dark, right lower in light) -> minimum number exchanged.
    frontier = {(0, 0): 0}
    for x, y in rows:
        new = {}
        for (d, l), cost in frontier.items():
            for i, j, swap in ((x < 1, y < 1, 0), (x > 1, y > 1, 1)):
                key = d + i, l + j
                new[key] = min(new.get(key, math.inf), cost + swap)
        frontier = new
    return min((v for (d, l), v in frontier.items() if 2 * d > len(rows) and d > l), default=None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, help="Optional unmodified Liber et al. source ZIP")
    args = parser.parse_args()
    rows = load()
    if args.archive:
        from extract import extract
        check(extract(args.archive) == rows, "Derived ratio mismatch")
        print("PASS 66 control pairs and 396 ratios against five source workbooks")
    result = summarize(rows)
    check(result == read("results.csv", RESULT), "Aggregate replay mismatch")
    margin = flip_margin([(r[-2], r[-1]) for r in rows if r[0] in PANELS])
    check(margin == 3, "Sensitivity margin changed")
    print("PASS 15 directional summaries, 60 primary mice, minimum 3 side exchanges")


if __name__ == "__main__":
    main()
