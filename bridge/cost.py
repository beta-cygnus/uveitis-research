"""Minimize missed eye events under a fixed budget of bilateral visit reads."""
from pathlib import Path
from argparse import ArgumentParser
import csv
import screen as sc

HERE = Path(__file__).resolve().parent
POLICIES = ("unrestricted", "force_M4", "all_mice", "all_seven")
EMPTY = (0, 0, 0, 0, 0, ())


def worst(chain, covered):
    """Maximize omitted events on a consistent eye history for one mouse."""
    score = [0]*len(chain.states[0])
    for j, edges in enumerate(chain.links):
        keep = (covered >> j) & 1
        score = [max(score[p]+(0 if keep else events) for p,events in choices)
                 for choices in edges]
    return max(score)


def as_bits(seq):
    return sum(int(bool(x)) << j for j,x in enumerate(seq))


def profiles(chain):
    """No optimal plan needs a visit outside the endpoints of a covered candidate."""
    all_edges = as_bits(chain.maximum)
    roster = all_edges | (all_edges<<1)
    anchor = 1<<6 if chain.visits[0].mouse=="M4" else 0
    reported = as_bits(r["both"] for r in sc.flags(chain))
    available = {name:{} for name in POLICIES}
    subset = roster
    while True:
        covered = all_edges & subset & (subset>>1)
        if subset == (covered | (covered<<1)):
            visits = subset.bit_count()
            missed = worst(chain,covered)
            windows = covered.bit_count()
            # Ties prefer higher window coverage, the forced anchor, representation,
            # then bilateral examples. Lexical order resolves remaining ties only.
            candidate = (missed,-windows,-int(bool(covered&anchor)),-int(bool(windows)),
                         -(covered&reported).bit_count(),(subset,))
            for mode, options in available.items():
                if mode == "force_M4" and anchor and not covered&anchor:
                    continue
                if mode == "all_mice" and not windows:
                    continue
                if mode == "all_seven" and reported&covered != reported:
                    continue
                if visits not in options or candidate < options[visits]:
                    options[visits] = candidate
        if not subset:
            break
        subset = (subset-1)&roster
    return available


def book(profiles_by_animal, mode):
    records = {0:EMPTY}
    for opts in profiles_by_animal:
        new = {}
        for a,x in records.items():
            for b,y in opts[mode].items():
                joined = tuple(i+j for i,j in zip(x,y,strict=True))
                if a+b not in new or joined < new[a+b]:
                    new[a+b] = joined
        records = new
    return records


def build(data):
    chains = [sc.graph(t,*sc.SCENARIOS["primary"]) for t in data]
    tables = [profiles(s) for s in chains]
    rows = []
    with (HERE/"budget"/"budget.csv").open(encoding="utf8") as f:
        win = list(csv.DictReader(f))
    require = sc.check
    fields = ("max_windows","max_with_forced","max_with_all_mice","max_with_all_seven")
    for mode,field in zip(POLICIES, fields, strict=True):
        exact = book(tables, mode)
        for budget in range(73):
            value = win[budget][field]
            feasible = [(x[:5],c,x[5]) for c,x in exact.items() if c <= budget]
            require(bool(value)==bool(feasible),"Independent capacity check")
            if not feasible:
                continue
            (n,w,a,m,r),cost,visits = min(feasible)
            worst_windows = 50-int(value)
            require(worst_windows <= 50+w <= n <= worst_windows+2, "Window and eye bounds")
            require(sum(s.bit_count() for s in visits)==cost,"Schedule cost")
            require(sum(worst(g,s & (s>>1)) for g,s in zip(chains,visits,strict=True)) == n,
                    "Schedule loss")
            if mode=="all_mice":
                require(m==-6,"Animal omitted")
            if mode=="all_seven":
                require(r==-7,"Bilateral pair omitted")
            row = dict(policy=mode,budget=budget,used=cost,missed_eyes_max=n,covered_windows=-w,
                       missed_windows_max=50+w,optimum_missed_windows=worst_windows,
                       anchor=-a,represented=-m,bilateral_events=-r)
            for i,s in enumerate(visits,1):
                row[f"M{i}"] = "|".join(str(j+1) for j in range(12) if (s>>j)&1)
            rows.append(row)
    return rows


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("--write",action="store_true")
    args=cli.parse_args()
    rows=build(sc.load())
    sc.save("cost.csv",rows,args.write)
    print(len(rows),"nonempty budget/constraint combinations with complete schedules checked")
