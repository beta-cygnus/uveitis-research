"""Certify unit-duration optima on the 16-task L graph. No task execution or timing."""
from argparse import ArgumentParser
from csv import DictReader
from fractions import Fraction as F
from pathlib import Path


def check(ok, why):
    if not ok:
        raise ValueError(why)


def graph(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(DictReader(stream))
    ids = {r["id"]: r for r in rows}
    tasks = {k for k in ids if k.startswith("L")}
    check(len(rows)==len(ids) and tasks=={f"L{i:02}" for i in range(1,17)}, "Review task set")
    check(ids["Z8"]["status"]=="done", "Previous release not complete")
    check(all(ids[k]["status"]=="external" for k in ("Q1","Q2","Q3")), "Review external gates")
    parents = {}
    for k in tasks:
        raw = ids[k]["requires"].split()
        check(len(raw)==len(set(raw)) and set(raw)<=tasks|{"Z8"}, f"Review prerequisites of {k}")
        parents[k] = set(raw)-{"Z8"}
    edges = sum(map(len,parents.values()))
    check(edges==21 and sum("Z8" in ids[k]["requires"].split() for k in tasks)==6,
          "Review changed dependencies")
    # Only L12 may be a sink. Every other task must finish in an earlier wave.
    children = {k:{t for t in tasks if k in parents[t]} for k in tasks}
    check({k for k in tasks if not children[k]}=={"L12"}, "Last task changed")
    tail = {}
    while len(tail)<len(tasks):
        ready = {k for k in tasks-tail.keys() if children[k]<=tail.keys()}
        check(ready, "Cycle")
        for k in ready:
            tail[k] = 1+max((tail[t] for t in children[k]),default=0)
    return parents,tail


def schedule(parents,tail,p):
    done,waves = set(),[]
    while len(done)<len(parents):
        ready = [k for k,deps in parents.items() if k not in done and deps<=done]
        check(ready,"No feasible continuation")
        wave = sorted(ready,key=lambda k:(-tail[k],k))[:p]
        waves.append(sorted(wave))
        done.update(wave)
    # Verify the entire assignment independently of the priority rule.
    n=len(parents)
    pos={k:i for i,w in enumerate(waves) for k in w}
    check(sum(map(len,waves))==n and pos.keys()==parents.keys(),"Missing or repeated task")
    check(all(0<len(w)<=p for w in waves),"Capacity")
    check(all(pos[t]<pos[k] for k in parents for t in parents[k]),"Precedence")
    bound=max(max(tail.values()),1+(n-1+p-1)//p)
    check(len(waves)==bound,"No optimality certificate for this priority rule")
    return waves


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[1])
    parents,tail=graph(parser.parse_args().root/"tasks.csv")
    times={}
    for p in (1,2,3,4):
        waves = schedule(parents,tail,p)
        times[p] = t = len(waves)
        print("workers",p,"waves",t,"speed",F(times[1],t),"occupancy",F(16,p*t))
        print(" | ".join(" ".join(w) for w in waves))
    check(times=={1:16,2:9,3:6,4:5} and max(tail.values())==5,"Review changed result")
    f=2*F(times[2],times[1])-1
    print("Two-point Amdahl fit in abstract units",f)
    for p in (3,4):
        forecast=times[1]*(f+(1-f)/p)
        print(p,"workers, forecast",forecast,"relative error",abs(forecast-times[p])/times[p])
    print("PASS. Scheduling bounds only. External evidence remains open.")


if __name__=="__main__":
    main()
