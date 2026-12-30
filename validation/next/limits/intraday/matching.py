"""Sharp assignment bounds for printed rat right-eye dark 3.0 summaries."""
import argparse
import csv
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations
from math import factorial
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def load(path):
    table = {}
    with path.open(encoding="ascii", newline="") as f:
        for r in csv.DictReader(f):
            k = (int(r["code"]), int(r["day"]))
            a,b = F(r["a_R"]),F(r["b_R"])
            require(k not in table and 1<=a<b<100, "Unexpected right-eye amplitudes or key")
            # Half the last place at three significant figures in these magnitude ranges.
            width = lambda x: F(1,20) if x>=10 else F(1,200)
            p = b-a
            q = width(a)+width(b)
            require(p>q, "Signed peak could cross zero")
            table[k] = (p,q,int(r["bt_R"]),int(r["page"]))
    require(set(table) == {(i,t) for i in (*range(1,10),13) for t in (12,20)}, "Incomplete roster")
    return table


def costs(before, after):
    p,u,t,_ = before
    q,v,s,_ = after
    # Closed reciprocal gain interval. Outside means strictly below or above.
    outside = q*11<p*10 or q*10>p*11
    forced = (q+v)*11<(p-u)*10 or (q-v)*10>(p+u)*11
    return int(outside),int(forced),abs(p-q),max(F(0),abs(p-q)-u-v),int(s<t),int(s+1<t)


def minimum(table, roster, pinned):
    """Each coordinate is minimized separately over all complete matchings."""
    def edge(i,j):
        return costs(table[i,12],table[j,20])
    other = tuple(sorted(roster-pinned))
    fixed = [edge(i,i) for i in pinned]
    @lru_cache(None)
    def assign(left):
        if not left:
            return tuple(sum(x) for x in zip(*fixed)) if fixed else (0,)*6
        first = other[len(other)-len(left)]
        possibilities = []
        for later in left:
            tail = assign(tuple(i for i in left if i!=later))
            possibilities.append(tuple(a+b for a,b in zip(edge(first,later),tail)))
        return tuple(map(min,zip(*possibilities)))
    a,b,c,d,e,f = assign(other)
    return a,b,c/len(roster),d/len(roster),e,f


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("table",nargs="?",type=Path,default=Path(__file__).with_name("dark.csv"))
    t = load(cli.parse_args().table)
    all10 = {i for i,j in t}
    nine = all10-{9}
    seven = {i for i in all10 if max(t[i,j][3] for j in (12,20))<=28}
    require(seven == {1,3,4,6,7,8,13}, "Full-header subset changed")
    print("eyes fixed assignments outside rounded_outside mean_abs_uV rounded_abs_uV earlier rounded_earlier")
    for roster,pinned in [(seven,seven),(nine,nine),(nine,seven),(all10,seven),(all10,set())]:
        vals = minimum(t,roster,pinned)
        print(len(roster),len(pinned),factorial(len(roster-pinned)),*vals[:2],
              *(f"{float(x):.6f}" for x in vals[2:4]),*vals[-2:])
    # Two independent counting certificates for the lower bounds.
    def possible(i,j):
        return not costs(t[i,12],t[j,20])[1]
    require(all(not possible(i,i) for i in seven), "Fixed pair overlaps")
    require(all(not possible(i,j) for i in all10-seven for j in all10-seven), "Unfixed block overlaps")
    require(any(sum(any(possible(i,j) for i in block) for j in all10)<=1
                for block in combinations(all10,6)), "No six-to-one obstruction")
    require(sum(t[i,12][2]>=50 for i in all10)==8 and sum(t[j,20][2]<=48 for j in all10)==9,
            "Timing counts changed")
    require(minimum(t,all10,set()) == (5,5,F("6.518"),F("6.3405"),7,7), "Hidden matching")
    require(minimum(t,all10,seven) == (10,10,F("19.834"),F("19.6565"),8,8), "Fixed matching")
    # A maximum compatible matching in a graph of the non-adverse pairs
    # verifies the sharp bound for every smaller unknown overlap as well.
    def maximum_nonadverse(index):
        chosen = {}
        def augment(i, visited):
            for j in sorted(all10):
                if j in visited or costs(t[i,12],t[j,20])[index]:
                    continue
                visited.add(j)
                if j not in chosen or augment(chosen[j],visited):
                    chosen[j] = i
                    return True
            return False
        return sum(augment(i,set()) for i in sorted(all10))
    require([maximum_nonadverse(k) for k in (0,1,4,5)]==[5,5,3,3],
            "Partial overlap matching counts")
    print("PASS assignment minima, partial overlap, timing and ratio certificates")


if __name__=="__main__":
    main()
