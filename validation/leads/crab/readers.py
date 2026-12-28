"""Crabtree studies separately. Recompute reader bounds from public summaries."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import re
import runpy

# Frequencies of paired component means in the 2019 Supplementary Table 1, p.2.
# (Vitreous, rod outer segments [structural], neuronal, morphology, SRNVM).
TABLE = Counter({(0,0,0,0,0):4, (1,0,0,0,0):5, (1.5,1,0,0,0):1,
                 (5,3,0,0,0):1, (4.5,2,1,1,0):1, (5,3,1,1,0):1, (4,2,0,0,0):1})
CAP = (5, 4, 5, 4, 2)
DIGEST = "10b74c234476ee6cb2f31d6a5964bd8136bb00cd15ed41e53b4a9418d67f16ef"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def pairs(mean, cap, half=False, gap=None):
    """Exact in binary for whole and half steps. Mean is taken over two readers."""
    scale = 2 if half else 1
    choices = [i / scale for i in range(cap * scale + 1)]
    options = [(x,y) for x,y in product(choices, repeat=2)
               if x+y == 2*mean and (gap is None or abs(x-y) <= gap)]
    check(options, "Unsupported mean")
    return options


def component_limits(half):
    # Each row is independent for feasibility. This makes no sampling assumption.
    totals = [(0,0)] * 4
    for means, count in TABLE.items():
        outcomes = set()
        for assignment in product(*(pairs(m,c,half) for m,c in zip(means,CAP,strict=True))):
            both = all(any(r[1:]) for r in zip(*assignment))
            low = means[0] < 2
            outcomes.add((both, low and both, both and max(assignment[0]) < 2,
                          low and min(assignment[1]) >= 2))
        totals = [(a + count*min(vals), b + count*max(vals))
                  for (a,b),vals in zip(totals,zip(*outcomes),strict=True)]
    return totals


def earlier():
    rows = list(TABLE.elements())
    low = [r for r in rows if r[0] < 2]
    check((len(rows),len(low),sum(any(r[1:]) for r in rows)) == (14,10,5), "Table margins")
    check([r for r in low if any(r[1:])] == [(1.5,1,0,0,0)], "Low row")
    check(sum(r[0] <= 1 for r in rows) == 9, "Lower threshold")
    print("2019 pooled table: positive structure in 1/10 rows with V <2, 0/9 with V <=1.")
    print("Both structural | also mean V <2 | also both V <2 | both rod >=2 and mean V <2")
    for half in (False,True):
        result = component_limits(half)
        check(result == [(2,5),(0,1),(0,int(half)),(0,0)], "2019 reader bounds")
        print("Half steps" if half else "Whole steps", *result)


def later_bounds(base, half, gap, cap, tol, mode):
    # 2022. Rat-profile compatibility comes from the earlier pixel check.
    # Compute independently the set of possible counts with BOTH scores >0.
    # Match those counts freely to the clinical profiles within each symbol.
    out = [0,0,0,0]
    strata = zip(base["HIST"],base["PIXELS"],strict=True)
    for (_,means),(bar,whisker) in strata:
        flags = [{min(p) > 0 for p in pairs(m,cap,half,gap)} for m in means]
        counts = {sum(option) for option in product(*flags)}
        qs = [q for q,y,se2 in base["candidate_means"](len(means),bar,tol)
              if base["fits"](y,se2,whisker,tol,mode)]
        check(qs, "No clinical profiles")
        # Twice the right grade. Needed below grade 2, hence <4.
        low = {sum(r < 4 for r in grades)
               for q in qs for grades in product(*(base["RIGHT"][v] for v in q))}
        # Smallest and largest possible intersection of two unlinked subsets.
        out[0] += min(counts)
        out[1] += max(counts)
        out[2] += max(0, min(counts)+min(low)-len(means))
        out[3] += min(max(counts),max(low))
    return tuple(out)


def later(basis):
    base = runpy.run_path(str(basis))
    positive = [s for _,vals in base["HIST"] for s in vals if s>0]
    check(sorted(positive)==[.5,.5,1.5,1.5,2,3], "Structural means changed")
    check(base["EYE"] == (0,1,2,4,6,8), "Clinical scale changed")
    check(set(pairs(.5,5))=={(0,1),(1,0)}, "Half-point split")
    print("2022 cap, step, max gap | both structural | also clinical <2")
    for cap,half,gap,expected in [
        (5,False,None,(1,4,0,4)), (5,False,2,(4,4,1,4)),
        (5,False,3,(2,4,0,4)), (5,True,None,(1,6,0,6)),
        (6,False,None,(0,4,0,4))]:
        for tol in (2,4):
            observed = later_bounds(base,half,gap,cap,tol,"SE")
            check(observed == expected, "2022 reader bounds")
        print(cap, 0.5 if half else 1, gap, observed[:2],observed[2:])
    check(later_bounds(base,False,2,5,2,"nonzero spread")==(4,4,1,4), "Spread")
    check(later_bounds(base,False,2,5,2,"means only")==(4,4,0,4), "No spread")
    # Check the three-record decision directly, without the overlap formula.
    high = base["HIST"][0][1]
    check([m for m in high if min(map(min,pairs(m,5)))==0]==[1.5,1.5,2],
          "Unexpected set of pivotal means")
    bar, whisker = base["PIXELS"][0]
    possible = {grades for q,y,se2 in base["candidate_means"](4,bar,2)
                if base["fits"](y,se2,whisker,2,"SE")
                for grades in product(*(base["RIGHT"][v] for v in q))}
    for h in range(1,5):
        overlaps = {sum(grades[i] < 4 for i in group)
                    for grades in possible for group in combinations(range(4),h)}
        check((min(overlaps),max(overlaps)) == (int(h==4),h),"Three-record decision")
    low = base["audit"]("SE",2)[1][0]
    check(low == (3,6), "Changed positive-average comparison")


def optional_source(path):
    check(sha256(path.read_bytes()).hexdigest() == DIGEST, "Unexpected supplement version")
    from pypdf import PdfReader  # only for optional extraction
    pdf = PdfReader(str(path))

    def read(page,n):
        pattern = r"([1-4])\s+(HLA-G|Dex|EAU|Healthy)" + r"\s+([.\d]+)" * n
        rows = re.findall(pattern,pdf.pages[page-1].extract_text())
        check(len(rows)==14, "Unexpected table extraction")
        return [((group,i),tuple(map(float,vals))) for i,group,*vals in rows]
    values,printed = read(2,13),read(3,4)
    check(Counter((r[4],*r[9:]) for _,r in values)==TABLE, "Component frequencies")
    check(Counter(k for k,_ in values)[("Healthy","1")]==2,"Duplicate label")
    # Compare unique labels only. Neither table identifies the actual side or pair.
    source = {k:(sum(r[:9]),sum(r[9:])) for k,r in values if k[0]!="Healthy"}
    target = {k:r[:2] for k,r in printed if k[0]!="Healthy"}
    check(len(source)==12 and source.keys()==target.keys(),"Mismatch of unique labels")
    diffs = [(k,v,target[k]) for k,v in source.items() if v!=target[k]]
    check(diffs==[(("HLA-G","4"), (6.5,1), (6,1))], "Unexpected cumulative discrepancies")
    print("PASS source frequencies, duplicated label and one discrepant inflammatory sum")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--basis",type=Path,
                     default=Path(__file__).resolve().parents[2]/"crab"/"crab.py")
    cli.add_argument("--pdf",type=Path,help="Optional original 2019 supplement with pypdf")
    args = cli.parse_args()
    if args.pdf:
        optional_source(args.pdf)
    earlier()
    later(args.basis)
    print("PASS Separate reader checks. No same-eye trajectories or individual grades inferred.")
