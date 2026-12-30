"""Additional scheduling diagnostics after verifying a saved replay archive."""
from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path
from statistics import median
import csv


def schedule(durations, workers):
    clocks = [0]*workers
    for elapsed in durations:
        i = clocks.index(min(clocks))
        clocks[i] += elapsed
    return max(clocks)


def report(folder):
    def read(name):
        with (folder/name).open(encoding="utf8", newline="") as f:
            return list(csv.DictReader(f))
    raw, rows = read("runs.csv"), read("jobs.csv")
    runs = {int(v["run"]):(int(v["jobs"]), float(v["wall_s"])) for v in raw}
    times, items = defaultdict(list), defaultdict(list)
    hashes, jobs, order = defaultdict(set), defaultdict(list), {}
    if len(runs) != 33 or len(rows) % len(runs):
        raise ValueError("Incomplete run set")
    n = len(rows)//len(runs)
    for row in rows:
        r, cmd = int(row["run"]), row["command"]
        hashes[cmd].add(row["output_sha256"])
        items[r].append(float(row["elapsed_s"]))
        order.setdefault(r, []).append(cmd)
        if r and runs[r][0] == 1:
            jobs[cmd].append(float(row["elapsed_s"]))
    if len(hashes) != n or any(len(s)!=1 for s in hashes.values()):
        raise ValueError("Inconsistent commands or hashes")
    for i in range(1, 33, 4):
        if {runs[j][0] for j in range(i,i+4)} != set(range(1,5)):
            raise ValueError("Widths must be balanced within each block")
    for r in range(1,33):
        w, t = runs[r]
        if order[r] != order[1] or len(set(order[r])) != n or sum(items[r]) > w*t + 1e-7:
            raise ValueError("Dispatch or occupancy")
        times[w].append(t)
    for w in range(1,5):
        indices = [r for r in range(1,33) if runs[r][0]==w]
        totals = [sum(items[r]) for r in indices]
        occupied = [a / (w*t) for a,t in zip(totals,times[w])]
        ratios = [a/b for a,b in zip(times[1],times[w])]
        drop = lambda v,k: median(v[:k]+v[k+1:])
        deletion = [drop(times[1],i)/drop(times[w],i) for i in range(8)]
        print(w, "paired speedup min/median/max", *(round(x,5) for x in (min(ratios),median(ratios),max(ratios))),
              "delete-block range",round(min(deletion),5),round(max(deletion),5),
              "sum task seconds",round(median(totals),5),"occupation",round(median(occupied),5))
    d = [median(jobs[key]) for key in order[1]]
    ceiling = max(sum(d)/4,max(d))
    print(n, "checks. Ideal load floor, pilot order, serial-median order",
          *(round(x,6) for x in (ceiling,schedule(d,4),schedule(sorted(d,reverse=True),4))))
    ratio = median(times[4])/median(times[1])
    print("Effective 4-worker residual", round((4*ratio-1)/3,6))


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("folder",type=Path)
    report(cli.parse_args().folder)
