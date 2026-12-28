"""Exact fellow-eye support over the nominated Shome bilateral totals."""
from argparse import ArgumentParser
from collections import defaultdict
from csv import DictReader
from itertools import product
from pathlib import Path


def data(root):
    def load(name):
        with (root / "source" / name).open(encoding="utf-8-sig", newline="") as f:
            return list(DictReader(f))
    picks = {r["panel"]:r["paths"].split("|") for r in load("readings.csv") if int(r["nominated"])}
    traces = {(r["mouse"],r["panel"],r["path"]):[int(r[f"w{j}"]) for j in range(1,13)]
              for r in load("paths.csv")}
    return [list(zip(*(traces[f"M{i+1}",k,picks[k][i]] for k in ("A3a","A2d"))))
            for i in range(6)]


def split(v,s):
    return [(a,v-a,b,s-b) for a,b in product(range(5),range(4))
            if 0 <= v-a <= 4 and 0 <= s-b <= 3]


def edge(x,y,restricted):
    d = [new-old for old,new in zip(x,y)]
    if restricted and (d[0]*d[1]<0 or d[2]*d[3]<0):
        return None
    drops = [i for i in (0,1) if d[i]<0]
    rises = [i for i in (0,1) if d[i+2]>0]
    if len(drops)!=1 or len(rises)!=1:
        return (0,0)
    return (1,0) if drops == rises else (0,1)


def paths(z,restricted,focus,tied=False):
    # Continue through week 12 even when scoring just one transition.
    states = {x:{(0,0)} for x in split(*z[0])}
    for t,(v,s) in enumerate(z[1:],1):
        out = defaultdict(set)
        for x,counts in states.items():
            for y in split(v,s):
                score=edge(x,y,restricted)
                if score is None:
                    continue
                eligible = not tied or (x[0]==x[1] and x[2]==x[3])
                a,b = score if focus in (0,t) and eligible else (0,0)
                out[y].update((u+a,w+b) for u,w in counts)
        states=out
    return {(x[2:].count(3),a,b) for x,c in states.items() for a,b in c}


def support(series,restricted,focus,tied=False):
    table=[paths(z,restricted,focus,tied) for z in series]
    # For these totals the sum of individual minima is exactly the observed six.
    # Hence each mouse must attain its own minimum. Refuse a different dataset.
    k=[min(u for u,_,_ in one) for one in table]
    if sum(k)!=6:
        raise ValueError("Cannot factor the terminal constraint.")
    possibilities=[{(a,b) for u,a,b in one if u==need} for one,need in zip(table,k)]
    combined={(0,0,0)}
    for pairs in possibilities:
        if pairs!={(b,a) for a,b in pairs}:
            raise ValueError("Lost the structural-side permutation symmetry.")
        combined={(u+a,v+b,n+int(bool(a+b))) for u,v,n in combined for a,b in pairs}
    return possibilities,combined


def bounds(values):
    v=set(values)
    return str(min(v)) if len(v)==1 else f"{min(v)}..{max(v)}"


def report(series):
    for restrict,tied in product((True,False),(False,True)):
        print("No opposing changes" if restrict else "Opposing changes allowed",
              "(post hoc: initial V and S both tied)" if tied else "(primary contrast)")
        print("window   informative  same     opposite  net      mice     forced/possible mice")
        for t in (*range(1,12),0):
            per,pairs=support(series,restrict,t,tied)
            mark=lambda pred: ",".join(str(i) for i,p in enumerate(per,1) if pred(p)) or "-"
            forced=mark(lambda p:(0,0) not in p)
            possible=mark(lambda p:p!={(0,0)})
            name=f"{t}->{t+1}" if t else "all"
            fields=[bounds(a+b for a,b,n in pairs), bounds(a for a,b,n in pairs),
                    bounds(b for a,b,n in pairs),bounds(a-b for a,b,n in pairs),
                    bounds(n for a,b,n in pairs)]
            print(f"{name:8} {fields[0]:12} "+" ".join(f"{x:8}" for x in fields[1:])+f" {forced}/{possible}")
            directions = {(a,b) for a,b,n in pairs}
            totals = [a+b for a,b in directions]
            full = {(j,k-j) for k in range(min(totals),max(totals)+1) for j in range(k+1)}
            if directions!=full:
                raise ValueError("A split of the informative count is not possible.")
            if not t:
                print("Every weekly and pooled partition attained.",
                      len(directions), "pooled (same, opposite) count pairs.")


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=Path(__file__).resolve().parent.parent)
    report(data(p.parse_args().root))
