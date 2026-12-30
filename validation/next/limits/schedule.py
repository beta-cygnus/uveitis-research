"""Exact minimum equal-duration schedules on the published dependency graph."""
from collections import deque
from itertools import combinations
from functools import lru_cache
from fractions import Fraction
from contrast import ROOT, read, need


def graph():
    rows = {r["id"]:r for r in read(ROOT/"tasks.csv")}
    data = {k:set(r["requires"].split()) for k,r in rows.items() if k.startswith("U")}
    need(set(data)=={f"U{i:02d}" for i in range(1,20)},"Task roster")
    need(data["U01"]=={"K09"} and rows["K09"]["status"]=="done","Prerequisite")
    data["U01"].clear()
    for k,deps in data.items():
        need(deps<=set(data)-{k},"Invalid edge")
        if rows[k]["status"] in ("done","active"):
            need(all(rows[p]["status"]=="done" for p in deps),"Missing dependency")
        if rows[k]["status"]=="done":
            need((ROOT/rows[k]["artifact"]).is_file(),"Missing artifact")
    return data


def optimal(data,p):
    names=sorted(data)
    bit={k:1<<i for i,k in enumerate(names)}
    req=[(k,bit[k],sum(bit[d] for d in data[k])) for k in names]
    final=(1<<len(names))-1
    queue=deque([(0,())])
    seen={0}
    while queue:
        mask,trace=queue.popleft()
        if mask==final:
            return trace
        ready=[k for k,b,d in req if not mask&b and d&mask==d]
        # Moving a ready unit task into an unused slot never makes any other
        # task late, so an optimum with no avoidable idle slots exists.
        for subset in combinations(ready,min(p,len(ready))):
            done=mask+sum(bit[k] for k in subset)
            if done not in seen:
                seen.add(done)
                queue.append((done,trace+(subset,)))
    raise ValueError("Cycle")


STAGES=("01","03 04 05 06","07 08 14 02","13 11 17 18","15 16 19","09 10","12")


def main():
    d=graph()
    done=set()
    for stage in STAGES:
        slots=["U"+k for k in stage.split()]
        need(len(slots)<=4 and len(set(slots))==len(slots),"Stage size")
        for k in slots:
            need(k not in done and d[k]<=done,"Ordering")
        done.update(slots)
    need(done==set(d),"Roster omission")
    @lru_cache(None)
    def path(k):
        return max([path(u) for u in d[k]] or [()],key=len)+(k,)
    need(len(path("U12"))==len(STAGES),"Path mismatch")
    for p in (1,2,3,4,5,19):
        trace=optimal(d,p)
        print(p,len(trace),f"{float(Fraction(len(d),len(trace))):.4f}",trace if p==4 else "")
        if p>=4:
            need(len(trace)==len(STAGES),"Unexpected minimum")
    print("PASS",len(d),"tasks",sum(map(len,d.values())),"internal edges",len(STAGES),"minimum stages")


if __name__=="__main__":
    main()
