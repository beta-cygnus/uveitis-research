"""Reconstruct observed overlap and compare Amdahl predictions with two timed workloads."""
import json
import csv
from pathlib import Path
from collections import Counter
from io import StringIO
from statistics import median
from datetime import datetime
from argparse import ArgumentParser
from expand import DESIGN, PIN
from check import validate

HERE = Path(__file__).resolve().parent
OLD_F = 0.035756


def require(ok, note):
    if not ok:
        raise ValueError(note)


def overlap(run):
    events = []
    for start, end, _ in run["jobs"]:
        require(isinstance(start,int) and 0 <= start < end <= run["elapsed"], "Invalid job")
        events += [(start,1),(end,-1)]
    bins = [0]*5
    active = last = 0
    for now, change in sorted(events):
        bins[active] += now-last
        active += change
        require(0 <= active <= run["n"] <= 4, "Excess concurrency")
        last = now
    bins[0] += run["elapsed"]-last
    require(active == 0 and sum(bins)==run["elapsed"], "Incomplete run")
    require(sum(i*x for i,x in enumerate(bins)) == sum(b-a for a,b,_ in run["jobs"]),
            "Slot area mismatch")
    return bins


def check_new(data):
    require(data["fingerprint"] == PIN, "Unknown workload")
    require(len(data["commands"])==len(set(x[0] for x in data["commands"]))==109,"Inventory")
    require(Counter(s[i] for s in DESIGN for i in range(4)) == Counter("1234"*4), "Counts")
    require(all(set(s[i] for s in DESIGN)==set("1234") for i in range(4)), "Position balance")
    require(len(set((s[i],s[i+1]) for s in DESIGN for i in range(3)))==12,"Carryover balance")
    plan = [("warm" if not i else "main",i,int(n))
            for i, seq in enumerate(("2",*DESIGN)) for n in seq]
    require([(r["phase"],r["block"],r["n"]) for r in data["runs"]] == plan, "Design changed")
    tests = [x[2] for x in data["runs"][0]["jobs"]]
    require(len(tests)==109 and sum(tests)==201 and min(tests)>=0,"Unit tests")
    require(all([z[2] for z in r["jobs"]]==tests for r in data["runs"]), "Outcomes changed")
    wall = datetime.fromisoformat(data["end_utc"])-datetime.fromisoformat(data["start_utc"])
    require(wall.total_seconds()+0.1 >= sum(r["elapsed"]*1.e-9 for r in data["runs"]), "Clock")


def stats(data):
    fixed = len(data["commands"])
    if fixed == 69:
        validate(data)
    else:
        check_new(data)
    main = [r for r in data["runs"] if r["phase"]=="main"]
    by_n = {i: sorted([r for r in main if r["n"] == i], key=lambda r:r["block"])
            for i in sorted(set(r["n"] for r in main))}
    t = {n: median(r["elapsed"] for r in runs)/1e9 for n,runs in by_n.items()}
    f = 2*t[2]/t[1]-1
    print(fixed, "fit f",round(f,6))
    for n, runs in by_n.items():
        earlier = t[1]*(OLD_F+(1-OLD_F)/n)
        fit = t[1]*(f+(1-f)/n)
        value = [r["elapsed"]/1e9 for r in runs]
        speeds = [single['elapsed']/r['elapsed'] for single,r in zip(by_n[1],runs,strict=True)]
        bins = [overlap(r) for r in runs]
        full = [b[n]/r["elapsed"] for b,r in zip(bins,runs)]
        occupied = [sum(i*x for i,x in enumerate(b))/(n*r["elapsed"]) for b,r in zip(bins,runs)]
        print(n,'min & max s', round(min(value),3),round(max(value),3),
              'speed range',round(min(speeds),3),round(max(speeds),3),
              'full load, occupancy',round(median(full),5),round(median(occupied),5))
        if n>1:
            ok = [abs((a["elapsed"]*(OLD_F+(1-OLD_F)/n))/b["elapsed"]-1)<=0.1
                  for a,b in zip(by_n[1],runs)]
            print("prior within-block 10% passes",sum(ok),"of",len(ok))
        for r,b,s,p,q in zip(runs,bins,speeds,full,occupied,strict=True):
            yield dict(commands=fixed,block=r["block"],workers=n,seconds=f"{r['elapsed']/1e9:.7f}",
                       paired_speed=f"{s:.6f}",all_busy_fraction=f"{p:.6f}",occupied_fraction=f"{q:.6f}",
                       **{"active_"+str(i)+"_ns":x for i,x in enumerate(b)})
        print("median",round(t[n],6),"speed",round(t[1]/t[n],6),"eff",round(t[1]/t[n]/n,6),
              "old prediction",round(earlier,5),"error %",round((earlier/t[n]-1)*100,5),
              "fit",round(fit,5),"error %",round((fit/t[n]-1)*100,5))


def main(write):
    allrows = []
    for name in ("observed.json","expanded.json"):
        x = json.loads((HERE/name).read_text(encoding="utf8"))
        allrows.extend(stats(x))
    stream = StringIO()
    w = csv.DictWriter(stream,fieldnames=list(allrows[0]),lineterminator="\n")
    w.writeheader()
    w.writerows(allrows)
    out = HERE/"load.csv"
    if write:
        out.write_text(stream.getvalue(),encoding="utf8",newline="\n")
    require(out.read_text(encoding="utf8")==stream.getvalue(),"Timing table changed")


if __name__=="__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    main(p.parse_args().write)
