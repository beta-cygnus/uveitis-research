"""Time the complete allocation calculation with verified outputs, locally."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
from platform import python_version
from statistics import median
from time import perf_counter_ns
from alloc import jobs, batch, summary_rows, HEADER
from contrast import HERE, need, save


def trial(pool=None, fresh=0):
    start = perf_counter_ns()
    tasks = jobs()
    prepared = perf_counter_ns()
    if fresh>1:
        with ProcessPoolExecutor(max_workers=fresh) as p:
            blocks = list(p.map(batch,tasks))
    elif pool is not None:
        blocks = list(pool.map(batch,tasks))
    else:
        blocks = list(map(batch,tasks))
    finished = perf_counter_ns()
    rows = [HEADER]+sorted(r for tab in blocks for r in tab)
    need(len(rows)==1201,"Missing batch")
    save(HERE/"allocations.csv",rows,False)
    save(HERE/"summary.csv",summary_rows(rows),False)
    end = perf_counter_ns()
    return dict(ns=end-start,serial_ns=prepared-start+end-finished)


def fingerprint():
    return {p:hashlib.sha256((HERE/p).read_bytes()).hexdigest()
            for p in ("allocations.csv","summary.csv","alloc.py","bounds.py","contrast.py","clockwork.py","scales/scales.csv")}


def collect():
    report = dict(python=python_version(),sha256=fingerprint(),warm=[],fresh=[])
    pools = {w:ProcessPoolExecutor(max_workers=w) for w in (2,3,4)}
    try:
        for n in range(1,5):
            trial(pools.get(n))
        for j in range(4):
            for t in range(4):
                n = 1+(j+t)%4
                out = trial(pools.get(n))
                print("warm",j+1,n,out["ns"]//1000000,flush=True)
                report["warm"].append(dict(r=j+1,p=n,**out))
    finally:
        for p in pools.values():
            p.shutdown()
    for j,workers in enumerate(((1,4),(4,1)),1):
        for n in workers:
            out = trial(fresh=n)
            print("fresh",j,n,out["ns"]//1000000,flush=True)
            report["fresh"].append(dict(r=j,p=n,**out))
    return report


def explain(data):
    need(data["sha256"]==fingerprint(),"Source or input changed")
    for regime in ("warm","fresh"):
        obs = data[regime]
        groups = {i:[r["ns"]/1e6 for r in obs if r["p"]==i] for i in sorted({r["p"] for r in obs})}
        expected = ([(j+1,1+(j+t)%4) for j in range(4) for t in range(4)]
                    if regime=="warm" else [(1,1),(1,4),(2,4),(2,1)])
        need([(r["r"],r["p"]) for r in obs]==expected,"Order changed")
        need(all(0<r["serial_ns"]<r["ns"] for r in obs),"Timing error")
        med = {p:median(v) for p,v in groups.items()}
        s = median(r["serial_ns"]/1e6 for r in obs if r["p"]==1)/med[1]
        print(regime,"serial",s)
        for p,v in groups.items():
            print(p,*[round(x,4) for x in (min(v),med[p],max(v),med[1]/med[p],med[1]/med[p]/p,1/(s+(1-s)/p))])
        print("choose",min(p for p in groups if med[p]<=1.05*min(med.values())))
        if 2 in groups:
            f = 2*med[2]/med[1]-1
            forecast = med[1]*(f+(1-f)/4)
            print("effective",f,"forecast4", forecast,"relative_error",abs(forecast-med[4])/med[4])


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--measure",action="store_true")
    args = parser.parse_args()
    if args.measure:
        result = collect()
        explain(result)
        print(json.dumps(result))
    else:
        explain(json.loads((HERE/"times.json").read_text(encoding="utf8")))
