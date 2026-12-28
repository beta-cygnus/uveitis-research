"""What could an interval selection rule omit under exact bilateral grade constraints?"""
from itertools import pairwise
from fractions import Fraction
from pathlib import Path
import sys
import argparse
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"components"))
from input import load, check
from limits import STEP, pairs, bits, combine, encode

SCENARIOS = {
    "primary": (3, 1, False), "two": (3, 2, False),
    "coherent": (3, 1, True), "coherent_two": (3, 2, True),
    "cap4": (4, 1, False),
}


class Chain(NamedTuple):
    visits: list
    states: list
    links: list
    maximum: list
    k: int


def event(x, y, k):
    return sum(x[j]-y[j] >= k and y[j+1]-x[j+1] >= k for j in (0, 2))


def compatible(x, y, coherent):
    return not coherent or all((x[j]-y[j])*(x[j+2]-y[j+2]) >= 0 for j in (0, 1))


def graph(t, cap, k, coherent):
    # The required six grade-3 eyes are exhausted by M1–M5. M6 cannot finish 0 + 3.
    nodes = [list(pairs(v, "vitreous", cap)) for v in t]
    if cap == 3 and t[-1].mouse == "M6" and t[-1].week == 12:
        nodes[-1] = [x for x in nodes[-1] if 3 not in (x[1], x[3])]
    # Prune any prefix or suffix with no complete extension.
    for order in (range(1,len(t)), range(len(t)-2,-1,-1)):
        for i in order:
            prev = i-order.step
            nodes[i] = [y for y in nodes[i] if any(compatible(x, y, coherent) for x in nodes[prev])]
    check(all(nodes), "No history")
    links = []
    for a, b in pairwise(nodes):
        links.append([[(i,event(x,y,k)) for i,x in enumerate(a) if compatible(x,y,coherent)]
                      for y in b])
    greatest = [max(n for col in layer for _,n in col) for layer in links]
    return Chain(t,nodes,links,greatest,k)


def criteria(a, b, n, k):
    v = a.vitreous-b.vitreous >= k
    s = b.structure-a.structure >= k
    fd = a.three+a.structure-b.three-b.structure
    td = a.scores()["total"]-b.scores()["total"]
    return {"three_down": a.three > b.three, "three_flat": a.three == b.three,
            "three_no_rise": a.three >= b.three, "F_down": fd > 0, "F_flat": fd == 0, "F_no_rise": fd >= 0,
            "T_down": td > 0, "T_flat": td == 0, "T_no_rise": td >= 0,
            "V_fall": v, "S_rise": s, "either": v or s, "both": v and s,
            "possible": n > 0, "all": True}


def flags(chain):
    return [criteria(a,b,n,chain.k) for (a,b),n in zip(pairwise(chain.visits),chain.maximum,strict=True)]


def possible(chain, key):
    # Bit 133*D+N records a history with D target eye-events and N of them missed.
    prior = [1]*len(chain.states[0])
    for eligible, layer in zip(flags(chain), chain.links, strict=True):
        shift = STEP+int(not eligible[key])
        after = []
        for col in layer:
            now = 0
            for prev, n in col:
                now |= prior[prev] << (n*shift)
            after.append(now)
        prior = after
    union = 0
    for v in prior:
        union |= v
    return union


def count_rows(chains, key, omit=None):
    rows = [((a.mouse,a.week),f) for chain in chains
            for a, f in zip(chain.visits[:-1],flags(chain),strict=True)
            if not (omit and (a.mouse == omit or (omit == "caption" and a.mouse == "M6" and 4<=a.week<=6)))]
    kept = [(x,f) for x,f in rows if f[key]]
    visits = {(m,j) for (m,w),f in kept for j in (w,w+1)}
    return dict(windows=len(rows), reviewed=len(kept), visits=len(visits), eye_visits=2*len(visits),
                reported=sum(f["both"] for _,f in rows), reported_kept=sum(f["both"] for _,f in kept),
                reported_mice=len({m for (m,w),f in kept if f["both"]}),
                S_rises_kept=sum(f["S_rise"] for _,f in kept),
                V_falls_kept=sum(f["V_fall"] for _,f in kept))


def summary(chains, key):
    union = 1
    for chain in chains:
        union = combine(union, possible(chain,key))
    counts = [divmod(val,STEP) for val in bits(union)]
    ratios = [(Fraction(n,d),n,d) for d,n in counts if d]
    result = count_rows(chains,key)
    result.update(possible_pairs=len(counts), total_min=min(d for d,n in counts),
                  total_max=max(d for d,n in counts), kept_min=min(d-n for d,n in counts),
                  kept_max=max(d-n for d,n in counts), missed_min=min(n for d,n in counts),
                  missed_max=max(n for d,n in counts))
    if ratios:
        lo, hi = min(ratios,key=lambda p:(p[0],-p[2])), max(ratios)
        result.update(frac_min_n=lo[1],frac_min_d=lo[2],frac_max_n=hi[1],frac_max_d=hi[2])
    return result


def collect(data):
    check([t[-1].structure for t in data] == [5,5,5,6,5,3], "Terminal shortcut")
    rows, exclusions, eligible = [], [], []
    for mode, spec in SCENARIOS.items():
        chains = [graph(t,*spec) for t in data]
        for key in flags(chains[0])[0]:
            results = summary(chains,key)
            rows.append(dict(mode=mode,policy=key,**results))
            if mode == "primary":
                for omitted in ("caption",*(t[0].mouse for t in data)):
                    exclusions.append(dict(omit=omitted,policy=key,**count_rows(chains,key,omitted)))
        for chain in chains:
            for a, n, f in zip(chain.visits[:-1],chain.maximum,flags(chain),strict=True):
                eligible.append(dict(mode=mode,mouse=a.mouse,start=a.week,max_events=n,
                                     **{k:int(v) for k,v in f.items()}))
    return rows, exclusions, eligible


def save(name, rows, write):
    s = encode(rows)
    p = HERE / name
    if write:
        p.write_text(s,encoding="utf8",newline="\n")
    check(p.read_text(encoding="utf8") == s, name+" changed")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write",action="store_true")
    write = cli.parse_args().write
    rows, exclusions, eligible = collect(load())
    save("screen.csv",rows,write)
    save("exclusions.csv",exclusions,write)
    save("eligibility.csv",eligible,write)
    print(len(rows),"rules by assumption,",len(eligible),"interval checks and",len(exclusions),"exclusions")
