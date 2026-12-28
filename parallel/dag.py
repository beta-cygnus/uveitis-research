"""Check the precedence graph and certify optimal equal-duration schedules."""
from pathlib import Path
import csv
from math import ceil

ROOT = Path(__file__).resolve().parents[1]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def graph(source):
    with source.open(encoding="utf8", newline="") as f:
        rows = list(csv.DictReader(f))
    tasks = {r["id"]: r for r in rows}
    require(len(tasks) == len(rows), "Repeated task")
    deps, ancestors, paths = {}, {}, {}
    for key, row in tasks.items():
        full = row["requires"].split()
        require(all(k in tasks for k in full), "Unknown predecessor of "+key)
        if row["status"] in ("active","done"):
            require(all(tasks[p]["status"]=="done" for p in full), "Open prerequisite of "+key)
        if row["status"]=="done":
            path = ROOT / row["artifact"]
            require(path.resolve().is_relative_to(ROOT) and path.is_file(), "Missing artifact for "+key)
        if not key.startswith("Y"):
            continue
        require(all(k.startswith("Y") or tasks[k]["status"]=="done" for k in full),
                "Earlier prerequisite unavailable")
        deps[key] = {k for k in full if k.startswith("Y")}
        require(deps[key] <= paths.keys(), "Cycle or unordered register")
        ancestors[key] = deps[key].union(*(ancestors[p] for p in deps[key]))
        prefixes = [paths[p] for p in deps[key]]
        paths[key] = min(prefixes, key=lambda a: (-len(a),a), default=()) + (key,)
    require(set(deps)=={f"Y{j:02d}" for j in range(1,58)}, "Recheck plan after changing scope")
    require(ancestors["Y11"] == set(deps)-{"Y11"}, "Expected one final join")
    direct = {x: d-set().union(*(ancestors[p] for p in d)) for x,d in deps.items()}
    return deps, direct, paths["Y11"]


def solve(deps, chain, capacity):
    tail = {}
    for key in reversed(deps):
        tail[key] = 1 + max((tail[k] for k in tail if key in deps[k]), default=0)
    pending = dict(deps)
    slots = []
    while pending:
        ready = sorted((k for k,d in pending.items() if d.isdisjoint(pending)),
                       key=lambda k: (-tail[k], k))
        require(ready, "Cycle in dependencies")
        slots.append(ready[:capacity])
        for k in slots[-1]:
            del pending[k]
    position = {k: t for t,batch in enumerate(slots) for k in batch}
    require(position.keys() == deps.keys() and sum(map(len,slots))==len(deps), "Coverage")
    require(all(0<len(batch)<=capacity for batch in slots), "Capacity")
    require(all(position[p]<position[k] for k in deps for p in deps[k]), "Precedence")
    require(all(x in deps[y] for x,y in zip(chain,chain[1:])), "Broken chain")
    bound = max(len(chain), 1+ceil((len(deps)-1)/capacity))
    require(len(slots)==bound, "Schedule does not certify the lower bound")
    return slots


def main():
    deps, direct, chain = graph(ROOT/"tasks.csv")
    print("Tasks, reduced edges, chain:",len(deps),sum(map(len,direct.values())),*chain)
    for p in range(1,5):
        slots = solve(deps,chain,p)
        print(p, "agents,",len(slots),"steps,",p*len(slots)-len(deps),"idle slots")
        if p==4:
            with (ROOT/"parallel"/"waves.csv").open(encoding="utf8",newline="") as f:
                saved = list(csv.reader(f))
            require(saved[0] == ["step","a","b","c","d"] and saved[1:]==[
                [str(i)]+batch+[""]*(4-len(batch)) for i,batch in enumerate(slots,1)],
                "Published four-agent schedule differs")
            for j,batch in enumerate(slots,1):
                print(j,*batch)


if __name__=="__main__":
    main()
