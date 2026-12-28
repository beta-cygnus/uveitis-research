"""Audit saved intervals only. Never import the runner or start a recorded command."""
import argparse
from collections import Counter
from datetime import datetime
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
SEC = 10**9
BLOCKS = ("1243", "2314", "3421", "4132")
PAIRS = ("AB", "BA", "BA", "AB")


def check(ok, label):
    if not ok:
        raise ValueError(label)


def digest(obj):
    return sha256(json.dumps(obj, separators=(",", ":"), sort_keys=True).encode()).hexdigest()


def load(folder):
    d = json.loads((folder/"fullqueue.json").read_text(encoding="utf8"))
    check(d.pop("digest") == digest(d), "run digest")
    for f, k in (("PLAN.md","plan_sha256"), ("schedule.py","runner_sha256")):
        check(sha256((folder/f).read_text(encoding="utf8").encode()).hexdigest() == d[k], f)
    check(d["commands_sha256"] == digest(d["commands"]) and
          len({r[0] for r in d["commands"]}) == len(d["commands"]) == d["count"] == 137 and
          d["files"] == 477 and d["classes"] == [128,6,3] and
          len(d["tests"]) == 137 and sum(d["tests"]) == 214, "inventory")
    design = [["warm",0,2,"B"]]
    design.extend(["main",i,int(c),"B"] for i, block in enumerate(BLOCKS, 1) for c in block)
    design.extend(["pair",i,4,c] for i, pair in enumerate(PAIRS, 1) for c in pair)
    # Original task numbers assigned to prescribed Python insertion positions.
    b = list(range(128))
    insertions = [(0,134),(32,135),(64,136),(5,128),(16,129),(26,130),
                  (37,131),(48,132),(58,133)]
    for at, job in sorted(insertions, reverse=True):
        b.insert(at,job)
    check(d["orders"] == {"A":list(range(137)), "B":b}, "queue order")
    check(d["design"] == design and len(d["runs"]) == len(design), "design")
    rows = {}
    for spec, run in zip(design,d["runs"]):
        phase, i, n, tag = spec
        check([run[k] for k in ("phase","block","n","label")] == spec, "run order")
        t, jobs = run["elapsed"], run["jobs"]
        check([r[2] for r in jobs] == d["tests"], "tests per command")
        check(all(0 <= a < z <= t for a,z,_ in jobs), "job endpoints")
        check([jobs[j][0] for j in d["orders"][tag]] == sorted(a for a,z,_ in jobs),
              "observed job start order in this log")
        bins = simultaneous(jobs,t)
        busy = sum(k*v for k,v in bins.items())
        check(busy == sum(z-a for a,z,_ in jobs) and max(bins)==n, "slot accounting")
        check(max(simultaneous(jobs[-3:],t)) == (3 if tag == "A" else 1), "browser overlap")
        rows[phase,i,n,tag] = (t, busy, n*t-busy, Q(busy,n*t), Q(bins[n],t))
    wall = (datetime.fromisoformat(d["end_utc"])-datetime.fromisoformat(d["start_utc"])).total_seconds()
    print("25 runs including warmup. Run sum and UTC span (s)",sum(x[0] for x in rows.values())/SEC,wall)
    return rows


def simultaneous(jobs, total):
    # Sum widths of consecutive timestamp bins, grouping simultaneous edges.
    events = Counter({0:0,total:0})
    for a,b,_ in jobs:
        events[a] += 1
        events[b] -= 1
    bins = Counter()
    active = prev = 0
    for t in sorted(events):
        if t > prev:
            bins[active] += t-prev
        active += events[t]
        prev = t
    check(active==0 and sum(bins.values())==total and min(bins)>=0, "interval partition")
    return bins


def fit(name, t):
    _, one,two,three,four = t
    f = 2*two/one-1
    # Direct linear predictions obtained by eliminating f from the two equations.
    pred = ((4*two-one)/3,(3*two-one)/2)
    err = [p/actual-1 for p,actual in zip(pred,(three,four))]
    print(name, "f %.6f"%(f,), "nonphysical" if not 0<=f<=1 else "",
          *["T%d %.5fs %+.3f%% %s"%(j,p/SEC,100*e,"pass" if abs(e)<=Q(1,10) else "miss")
            for j,(p,e) in enumerate(zip(pred,err),3)])
    return f,err


def run(rows):
    blocks = range(1,5)
    main = {n:[rows["main",b,n,"B"] for b in blocks] for n in blocks}
    times = {n:[Q(r[0]) for r in series] for n,series in main.items()}
    t = [None]+[median(times[n]) for n in blocks]
    print("B n, median sec, ratio of medians, efficiency, median busy fraction, median all-slots time, block speedups")
    for n in blocks:
        speed = t[1]/t[n]
        occ = [median(r[k] for r in main[n]) for k in (3,4)]
        speeds = [a/b for a,b in zip(times[1],times[n])]
        print(n,"%.6f %.5f %.3f%% %.3f%% %.3f%%"%(t[n]/SEC,speed,100*speed/n,100*occ[0],100*occ[1]),
              *(round(float(x),5) for x in speeds),"median %.5f"%median(speeds))
        print("  Block seconds", *(round(float(s/SEC),4) for s in times[n]),
              "occupied range %.4f to %.4f%%"%(100*min(x[3] for x in main[n]),100*max(x[3] for x in main[n])))
    best = min(blocks, key=lambda n: t[n])
    print("B fastest median n",best)
    _,err = fit("medians",t)
    for i in blocks:
        fit("block "+str(i), [None]+[times[n][i-1] for n in blocks])
    reductions, gains = [], []
    for b in blocks:
        a,z = (rows["pair",b,4,tag] for tag in "AB")
        diff = [x-y for x,y in zip(a[:3],z[:3])]
        check(4*diff[0] == diff[1]+diff[2],"paired decomposition")
        reductions.append(Q(diff[0],a[0]))
        gains.append(diff)
        vacancy_bound = Q(a[2],4*a[0])
        check(vacancy_bound < Q(1,20),"vacancy bound")
        print("pair",b,PAIRS[b-1],"A %.6fs B %.6fs gain %.4f%% fixed-duration ceiling %.4f%%"%
              (a[0]/SEC,z[0]/SEC,100*reductions[-1],100*vacancy_bound))
    byorder = [median(r for order,r in zip(PAIRS,reductions) if order==tag) for tag in ("AB","BA")]
    adopt = median(reductions) >= Q(1,20) and sum(x>0 for x in reductions)>=3 and min(byorder)>0
    print("Medians pooled, AB, BA %.4f%% %.4f%% %.4f%%"%tuple(100*x for x in [median(reductions), *byorder]))
    print("Mean gain (s), busy and vacancy terms",*[sum(z)/(k*SEC) for z,k in zip(zip(*gains),(4,16,16))])
    work = [sum(a[k]-b[k] for a,b in zip(main[4],main[1]))/(16*SEC) for k in (1,2)]
    print("Mean excess over T1/4 (s), busy and vacancy terms",sum(work),*work)
    for tag in "AB":
        a = [rows["pair",b,4,tag] for b in blocks]
        print(tag, "paired medians busy %.3f%% full %.3f%%"%tuple(100*median(r[i] for r in a) for i in (3,4)))
    check(best==4 and not adopt and abs(err[0])>Q(1,10)>=abs(err[1]),"recorded conclusions")
    print("PASS order decision", "adopt B" if adopt else "retain A")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", nargs="?", type=Path, default=HERE.parent)
    run(load(cli.parse_args().folder))
