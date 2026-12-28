"""Compare bilateral scores with S, with exclusions by mouse and caption."""
import argparse
from itertools import pairwise
from input import check, load
from limits import SCORES, save


def contrasts(data):
    for t in data:
        for a, b in pairwise(t):
            d = {name: b.scores()[name]-a.scores()[name] for name in SCORES}
            yield dict(mouse=a.mouse, start=a.week, end=b.week, **d, structure=b.structure-a.structure,
                       layer=b.layer-a.layer, three=b.three-a.three,
                       disputed=int(a.mouse == "M6" and 4 <= a.week <= 6))


def tables(data):
    intervals = list(contrasts(data))
    totals = []
    for comparison in ["all", "omit_caption_edges"] + ["omit_"+t[0].mouse for t in data]:
        sample = [x for x in intervals if not
                  ((comparison == "omit_caption_edges" and x["disputed"]) or
                   comparison == "omit_"+x["mouse"])]
        for k in (1, 2):
            for key in SCORES:
                falling = [a for a in sample if a[key] <= -k]
                flagged = [a for a in falling if a["structure"] >= k]
                mice = set(x["mouse"] for x in flagged)
                totals.append(dict(sample=comparison, k=k, score=key, intervals=len(sample),
                                   declines=len(falling), joint=len(flagged), mice=len(mice),
                                   both_anatomical=sum(x["layer"] >= k for x in flagged),
                                   non_declines=len(sample)-len(falling),
                                   other_structure=sum(x[key] > -k and x["structure"] >= k for x in sample),
                                   ties_structure=sum(x[key] == 0 and x["structure"] >= k for x in sample)))
    check(len(intervals) == 66, "Interval roster")
    primary = [(t["joint"], t["declines"]) for t in totals if t["sample"] == "all" and t["k"] == 1]
    check(primary == [(1, 12), (3, 14), (4, 15), (7, 23)], "Column identities")
    return intervals, totals


if __name__ == "__main__":
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--write", action="store_true")
    opt = arg.parse_args()
    intervals, tables = tables(load())
    save("changes.csv", intervals, opt.write)
    save("bilateral.csv", tables, opt.write)
    print(len(intervals), "first differences and", len(tables), "component comparisons")
