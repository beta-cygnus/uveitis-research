"""Estimate the direction of an inter-eye difference on reserved mouse IDs."""
from collections import Counter, defaultdict
from statistics import median, mean
import sys
from compare import load, match, require, ratio, D, fmt, verify


def grouping(rows, k):
    g = defaultdict(list)
    for r in rows:
        g[r[k]].append(r)
    return g


def partition(x):
    links = match(x)
    original = set(links) | {c for ids in links.values() for c in ids}
    held = {i for i, r in x.items() if r["role"] == "held"}
    require(not original & held and len(held) == 4595 and len(original) == 726, "Split error")
    require(sum(r["litter"] in ("", "None") for r in x.values()) == 171, "Check unknown litters")
    return [x[i] for i in sorted(original)], [x[i] for i in sorted(held)]


def directed(rows, wave):
    y = [ratio(r, wave) for r in rows]
    require(y and None not in y, "Unpaired observation")
    day = grouping(rows, "day")
    date_votes = [mean(ratio(r, wave) < 1 for r in v) for v in day.values()]
    signs = [median(ratio(r, wave) for r in v) for v in day.values()]
    diffs = [r[wave + "_R"] - r[wave + "_L"] for r in rows]
    dates = sorted(day)
    return [len(rows), sum(v < 1 for v in y), sum(v > 1 for v in y), y.count(1),
            sum(v <= D("0.8") for v in y), sum(v >= D("1.25") for v in y),
            fmt(median(y)), fmt(median(diffs)), fmt(median(map(abs, diffs))),
            fmt(mean(v < 1 for v in y)), len(day), sum(v < 1 for v in signs),
            sum(v == 1 for v in signs), fmt(mean(date_votes)), dates[0], dates[-1]]


def tables(x):
    old, reserve = partition(x)
    old_litter = {r["litter"] for r in old} | {"", "None"}  # Unknown cannot establish separation.
    old_dates = {r["day"] for r in old}
    both = [r for r in reserve if all(ratio(r, w) is not None for w in ("light", "dark"))]
    table = [["condition", "subset", "pairs", "right_lower", "left_lower", "ties",
              "right_at_most_0.8_left", "left_at_most_0.8_right", "median_right_over_left",
              "median_R_minus_L_uV", "median_absolute_difference_uV", "right_lower_fraction",
              "dates", "dates_median_ratio_below_one", "dates_median_ratio_one",
              "equal_date_fraction_right_lower", "earliest", "latest"]]
    daily = [["condition", "date", "pairs", "right_lower", "left_lower", "ties", "median_R_L"]]
    for w in ("dark", "light"):
        rows = [r for r in reserve if ratio(r, w) is not None]
        sizes = Counter(r["day"] for r in rows)
        dates = sorted(sizes)
        early = set(dates[:len(dates)//2])
        tests = {
            "all": rows,
            "both conditions": both,
            "experimental": [r for r in rows if r["group"] == "experimental"],
            "control": [r for r in rows if r["group"] == "control"],
            "first half of dates": [r for r in rows if r["day"] in early],
            "second half of dates": [r for r in rows if r["day"] not in early],
            "at most 10 pairs on date": [r for r in rows if sizes[r["day"]] <= 10],
            "over 10 pairs on date": [r for r in rows if sizes[r["day"]] > 10],
            "no shared litter": [r for r in rows if r["litter"] not in old_litter],
            "no shared date": [r for r in rows if r["day"] not in old_dates],
            "no shared date or litter": [r for r in rows if r["day"] not in old_dates
                                        and r["litter"] not in old_litter],
        }
        for tag, sample in tests.items():
            table.append([w, tag, *directed(sample, w)])
        for day, sample in sorted(grouping(rows, "day").items()):
            a = directed(sample, w)
            daily.append([w, day, *a[:4], a[6]])
    sign = lambda v: "R lower" if v < 1 else "L lower" if v > 1 else "tie"
    counts = Counter((sign(ratio(r, "dark")), sign(ratio(r, "light"))) for r in both)
    signs = [["dark", "light", "pairs"]] + [[a, b, counts[a, b]]
             for a in ("R lower", "tie", "L lower") for b in ("R lower", "tie", "L lower")]
    return {"reserved.csv": table, "dates.csv": daily, "signs.csv": signs}


if __name__ == "__main__":
    require(sys.argv[1:] in ([], ["--write"]), "Arguments")
    for name, rows in tables(load()).items():
        verify(name, rows, "--write" in sys.argv)
