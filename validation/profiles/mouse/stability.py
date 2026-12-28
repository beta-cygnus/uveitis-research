"""Post hoc denominator and panel stress. Independent of the profile solvers."""
import argparse
import csv
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

PCT = (0, 5, 10, 20)
PANELS = ("DMDnull", "Mdx", "Mdx2cv", "Mdx5cv")


def check(ok):
    if not ok:
        raise ValueError("Unexpected roster, ordering or count")


def needed(v):
    # A nondecreasing latent sequence exists iff x/(1+e) <= y/(1-e)
    # for every earlier-in-strength x and later y.
    return max(F(0), max((x-y)/(x+y) for x,y in combinations(v, 2)))


def screen(v, e):
    a,b,c,d = v
    b,d = 3*b/4, 3*d/4
    nominal = needed((a,b,c,d)) > e
    reverse = needed((b,a,d,c)) > e
    return nominal and reverse, nominal, 5*d <= 4*c


def counts(cohort, hits):
    return tuple(len(cohort & h) for h in hits)


def stress(cohort, hits):
    # hits are lower either, nominal, peak, then upper in the same order.
    def gaps(keys):
        a,_,b,c,_,_ = counts(keys, hits)
        return F(a-c,len(keys)), F(a-b,len(keys))
    mice = {k[:2] for k in cohort}
    complete = {k for k in cohort if (*k[:2],"R") in cohort and (*k[:2],"L") in cohort}
    print("Eyes, mice, complete mice, counts on complete pairs:", len(cohort), len(mice),
          len(complete)//2, counts(complete,hits))
    print("Distinct mice with hits:", *(len({k[:2] for k in cohort & h}) for h in hits))
    added = (cohort & hits[0]) - hits[2]
    check(not (cohort & hits[2] - hits[0]))
    print("Additional lower hits, eyes and mice:", len(added), len({k[:2] for k in added}))
    for tag, groups, length in (("panel",PANELS,1), ("mouse",sorted(mice),2)):
        values = []
        for label in groups:
            keep = {k for k in cohort if (k[0] if length == 1 else k[:2]) != label}
            if tag == "panel":
                print("Omit",label,len(keep),counts(keep,hits))
            values.append(gaps(keep))
        for contrast,col in zip(("lower-upper", "lower-peak"),zip(*values)):
            print(f"Drop a {tag}, {contrast} (pp): {float(100*min(col)):.2f} to {float(100*max(col)):.2f}")


def main(root):
    with (root/"profiles.csv").open(newline="",encoding="ascii") as f:
        rows = list(csv.reader(f))[1:]
    records = {(p,i,h):tuple(map(F,v)) for p,i,h,*v in rows if p != "Mdx52"}
    check(len(records) == 120 and {k[0] for k in records} == set(PANELS))
    check(all(len(v) == 5 and (*k[:2],side) in records
              for k,v in records.items() for side in ("R","L")))
    with (root/"detection.csv").open(newline="",encoding="ascii") as f:
        reference = {(r["split"],int(r["error_percent"])):r for r in csv.DictReader(f)
                     if r["panel"] == "current"}
    print("Counts: lower (either, nominal, peak), upper (either, nominal, peak)")
    eligible = {}
    for pct in PCT:
        e = F(pct,100)
        hits = []
        for i,split in enumerate(("lower","upper")):
            data = {k:v[i:i+4] for k,v in records.items()}
            cohort = {k for k,v in data.items() if needed(v) <= e}
            check(cohort == eligible.setdefault(pct,cohort))
            outcomes = {k:screen(data[k],e) for k in cohort}
            tests = [{k for k,flags in outcomes.items() if flags[j]} for j in range(3)]
            ref = reference[split,pct]
            check([len(cohort), *map(len,tests)] ==
                  [int(ref[x+"_eyes"]) for x in ("eligible","either","nominal","peak")])
            hits.extend(tests)
        fixed = eligible[0]
        check(fixed <= cohort)
        print(pct, "% all / fixed:",len(cohort),counts(cohort,hits),len(fixed),counts(fixed,hits))
        if pct == 10:
            stress(cohort, hits)
            stress(fixed, hits)
    check(eligible[5] == eligible[10] and len(eligible[10]) == 119)
    out, = set(records)-eligible[10]
    check(out[0] == "Mdx2cv")
    cuts = [tuple(i+1 for i,(a,b) in enumerate(zip(v,v[1:])) if a>b)
            for k,v in records.items() if k not in eligible[0]]
    check(cuts.count((2,)) == 1 and cuts.count((3,)) == 11)
    print(f"PASS same exclusions. Last nominal exception requires {float(100*needed(records[out])):.7f}%.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--data",type=Path,default=Path(__file__).resolve().parent)
    main(cli.parse_args().data)
