"""What-if dispatch for eight fixed-duration four-worker candidate runs.

Run python -B parallel/kernels/packing.py [path/to/metrics.json].
No jobs are executed. This does not measure a new order. Durations recorded
under A are held fixed even though cache, browser and CPU contention can
change when the order changes. No submission or shutdown time is modeled.
"""
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
import sys


def replay(durations, order, browser_start, lock):
    # Assign each queued job to the earliest free worker. A browser waiting
    # for the lock occupies its worker, with lock requests taken in FIFO order.
    ready = [0]*4
    unlock = wait = 0
    for task in order:
        start = ready[0]
        if lock and task >= browser_start:
            wait += max(0, unlock-start)
            start = max(start, unlock)
            unlock = start + durations[task]
        ready[0] = start + durations[task]
        ready.sort()
    return ready[-1], wait


def main(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    digest = data.pop("digest")
    if digest != sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest():
        raise ValueError("Log digest mismatch")
    a, b = data["orders"]["A"], data["orders"]["B"]
    # Check B independently by its insertion positions (zero-based).
    extras = dict(zip([5,15,24,35,45,56,65,75,0,27,53,81],range(140,152)))
    python_jobs = iter(range(140))
    expected = [extras[i] if i in extras else next(python_jobs) for i in range(152)]
    if data["classes"] != [140,8,4] or a != list(range(152)) or b != expected:
        raise ValueError("Expected the frozen 152-command inventory and queues")
    select = [r for r in data["runs"] if r["tree"]=="C" and r["n"]==4 and r["phase"]!="warm"]
    if [(r["phase"],r["block"]) for r in select] != [(p,i) for p in ("pair","main") for i in range(1,5)]:
        raise ValueError("Expected eight candidate runs")
    gains, ceilings, observed, perturbed, residuals = [], [], [], [], []
    print("Phase block | observed A | replay A | replay B | saving | lock wait (seconds)")
    for row in select:
        jobs = row["jobs"]
        if (row["label"]!="A" or len(jobs)!=len(a) or [j[2] for j in jobs]!=data["tests"]
                or any(not 0<=s<e<=row["elapsed"] for s,e,_ in jobs)):
            raise ValueError("Unexpected jobs or labels")
        d = [e-s for s,e,_ in jobs]
        ta, _ = replay(d, a, 148, False)
        tb, wait = replay(d, b, 148, True)
        best_possible = max((sum(d)+3)//4, max(d), sum(d[148:]))
        if tb < best_possible:
            raise ValueError("Impossible dispatch")
        gains.append(Fraction(ta-tb, ta))
        ceilings.append(Fraction(ta-best_possible, ta))
        observed.append(Fraction(row["elapsed"]-tb, row["elapsed"]))
        perturbed.append(Fraction(ta-tb-20_000_000, ta))
        residuals.append(abs(row["elapsed"]-ta))
        print(row["phase"],row["block"],f'{row["elapsed"]/1e9:.5f} {ta/1e9:.5f} {tb/1e9:.5f}',
              f"{float(gains[-1]):+.4%} {wait/1e9:.5f}")
    print("Median replay savings, all / pair / main:",
          *(f"{float(median(g)):.4%}" for g in (gains,gains[:4],gains[4:])))
    print("Strictly above 5%:",sum(g>Fraction(1,20) for g in gains),"of 8")
    print(f"Maximum A replay discrepancy {max(residuals)/1e6:.4f} ms")
    print(f"Median simulated saving versus observed A: {float(median(observed)):.4%}")
    print(f"Median upper bound from fixed workload and lock: {float(median(ceilings)):.4%}")
    print(f"Illustration if B alone took 20 ms more per run: {float(median(perturbed)):.4%}")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("metrics.json"))
