"""Optional arithmetic check. Supply control/mice.csv. Only date groups are output."""
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from math import comb, perm
from statistics import mean
import csv
import sys


def chance(n, r, l, k):
    # Fixed k right slots and 6-k left slots. For j identified slots with u
    # right slots, successful assignments count (r)_u (l)_(j-u). Right and
    # left successes are disjoint for a positive pair at this cutoff.
    # Inclusion-exclusion for at least 3 successes using binomial moments.
    return sum(Fraction((-1)**(j-3)*comb(j-1,2)*comb(k,u)*comb(6-k,j-u)
                        *perm(r,u)*perm(l,j-u),perm(n,j))
               for j in range(3,7) for u in range(j+1))


def run(path):
    counts = defaultdict(lambda: [0,0,0])
    with open(path,newline="",encoding="utf8") as f:
        for row in csv.DictReader(f):
            if row["role"]!="held" or not (row["dark_R"] and row["dark_L"]):
                continue
            r,l = Decimal(row["dark_R"]),Decimal(row["dark_L"])
            assert min(r,l)>0
            a = counts[row["day"]]
            a[0]+=1
            a[1]+=5*r<=4*l
            a[2]+=5*l<=4*r
    assert sum(a[0] for a in counts.values()) == 4048
    for first,last in [(2019,2026),(2019,2023),(2024,2024),(2025,2026)]:
        rows = [a for d,a in counts.items() if a[0]>=6 and first<=int(d[:4])<=last]
        probs = [mean(chance(*a,k) for a in rows) for k in (6,0,3)]
        print(first,last,len(rows),"dates",sum(a[0] for a in rows),"mice",
              "6R / 6L / balanced",*[f"{float(p):.4%}" for p in probs])


if __name__ == "__main__":
    run(sys.argv[1])
