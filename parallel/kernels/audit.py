"""Independent arithmetic audit of metrics.json. Imports and runs no project code."""
from collections import Counter
from datetime import datetime, timedelta
from fractions import Fraction as F
from hashlib import sha256
from itertools import pairwise
import json
from pathlib import Path
import re
from statistics import median

# Independent pins from the two 522-file exports, verifier inventory and preflight test counts.
COMMANDS = "cfdbdafa4eeaa6b8afe2249c9436cd53850957aff1e1915bab5d5a1d45d83970"
TESTS = "99b289f339fb6d19106cdf670e05fc80c1e536a07e2a33b84e4ba9688762aacb"
SOURCES = {
    "experiment.py": "4c9b36d0f3350f690724fe507915fe259240012ee336cbd6893ac7096201117d",
    "PLAN.md": "af5c7322db14018e4655f7be2ecc150e46d5b6af1139b59176e6a8f1b0e45f2f",
    "schedule.py": "ba9bfd9739929204df750b61c8e7eb2930d613e801d9fbb6e0a55448a5d1c804",
}
# Each row contains the tree digest followed by the two changed file digests.
PINS = {
    "R": ("99838de2ccd0e6b40f55049c22b739c2372e80ad0eab7921ffa96f896fe11116",
          "f8d9247c1e09220ec9f00cb147136750941159d9d681891207b83e3965a14d03",
          "c515de44365682701b03cd5fca947a5079ba2636876d4d8a95348825d9c614b0"),
    "C": ("66d59c5c6715e0d17762d59634ae5de993a8f6c921c8e1fbbaa34b44da05e6b9",
          "72987e0fcd0bac1e868f8d732db875d63d8b9428047020a5c1a3e192ce454d18",
          "f00f91a77682f0e80fffd5a47b6c9f7ac2d6ea85e56d7586ecc80638968dd3f6"),
}
TARGETS = ("model/exact.py", "proof/proof.py", "proof/test_proof.py")
ORDERS = ("RC", "CR", "CR", "RC")
BLOCKS = ("1243", "2314", "3421", "4132")
DESIGN = [["warm", 0, 4, "R"], ["warm", 0, 4, "C"]]
DESIGN += [["pair", i, 4, k] for i,row in enumerate(ORDERS, 1) for k in row]
DESIGN += [["main", i, int(n), "C"] for i,row in enumerate(BLOCKS, 1) for n in row]


def require(ok, what):
    if not ok:
        raise ValueError(what)


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def load_profile(run, tests):
    """Sum disjoint clock intervals at each load, merging simultaneous starts and ends."""
    n, elapsed, jobs = run["n"], run["elapsed"], run["jobs"]
    require(type(elapsed) is int and len(jobs) == 152, "Trial size")
    delta = Counter({0:0, elapsed:0})
    for (a, b, t), expected in zip(jobs, tests, strict=True):
        require(all(type(x) is int for x in (a,b,t)) and t == expected and 0 <= a < b <= elapsed,
                "Task interval or test count")
        delta[a] += 1
        delta[b] -= 1
    load = [0]*(n+1)
    active = 0
    for a,b in pairwise(sorted(delta)):
        active += delta[a]
        require(0 <= active <= n, "Concurrency exceeds worker limit")
        load[active] += b-a
    slots = sum(i*ns for i,ns in enumerate(load))
    require(active+delta[elapsed] == 0 and sum(load) == elapsed and
            slots == sum(b-a for a,b,_ in jobs), "Inconsistent overlap")
    return F(slots, n*elapsed), F(load[n], elapsed)


def validate(d):
    require(d["format"] == "paired-workload-1" and
            d["digest"] == digest({k:v for k,v in d.items() if k != "digest"}), "Log integrity")
    require(d["sources"] == SOURCES and set(d["trees"]) == {"R", "C"}, "Protocol or trees")
    for k, (root, exact, proof) in PINS.items():
        require(d["trees"][k] == dict(files=522, fingerprint=root,
                changed={TARGETS[0]:exact, TARGETS[1]:proof}), "Snapshot "+k)
    require(d["count"] == len(d["commands"]) == len(d["tests"]) == 152 and
            d["classes"] == [140,8,4] and sum(d["tests"]) == 234 and
            digest(d["commands"]) == d["commands_sha256"] == COMMANDS and
            digest(d["tests"]) == TESTS, "Command or unit-test inventory")
    require(d["orders"]["A"] == list(range(152)) and sorted(d["orders"]["B"]) == list(range(152)),
            "Command permutation")
    rt = d["runtime"]
    require(all(re.fullmatch(r"[0-9]+(?:\.[0-9]+){1,4}", rt[x])
                for x in ("python","node","playwright","chromium")) and rt["system"]
            and type(rt["explicit_chromium"]) is bool, "Missing version data")
    require(d["design"] == DESIGN and len(d["runs"]) == 26, "Incomplete plan")
    profiles = {}
    for row, r in zip(DESIGN, d["runs"], strict=True):
        actual = [r[x] for x in ("phase","block","n","tree")]
        require(r["label"] == "A" and actual == row, "Wrong trial order")
        profiles[tuple(row)] = load_profile(r, d["tests"])
    start, end = [datetime.fromisoformat(d[k+"_utc"]) for k in ("start","end")]
    require(start.utcoffset() == end.utcoffset() == timedelta(0) and
            (end-start).total_seconds()*1e9 >= sum(r["elapsed"] for r in d["runs"]), "Trial chronology")
    return profiles


def paired(d):
    trials = {(r["block"],r["tree"]):r for r in d["runs"] if r["phase"] == "pair"}
    gains = []
    for i, order in enumerate(ORDERS, 1):
        ref, fast = (trials[i,k]["elapsed"] for k in "RC")
        gains.append(F(ref-fast, ref))
        print(f"Pair {i} {order} R {ref/1e9:.5f}s C {fast/1e9:.5f}s reduction {float(gains[-1]):+.3%}")
    wins = sum(g > 0 for g in gains)
    rc, cr = [median(g for g, order in zip(gains, ORDERS) if order == k) for k in ("RC","CR")]
    mid = median(gains)
    print(f"Median {float(mid):+.3%} wins {wins}/4 RC {float(rc):+.3%} CR {float(cr):+.3%}",
          "adopt C" if mid >= F(1,20) and wins >= 3 and min(rc,cr) > 0 else "retain R")
    # Pooled job seconds, never wall times. The residual can have either sign.
    work = {}
    for k in "RC":
        work[k] = Counter()
        for i in range(1, 5):
            for cmd, (a,b,_) in zip(d["commands"], trials[i,k]["jobs"], strict=True):
                work[k][cmd[0]] += b-a
    baseline = sum(work["R"].values())
    net = baseline-sum(work["C"].values())
    focus = 0
    for name in TARGETS:
        reduction = work["R"][name]-work["C"][name]
        focus += reduction
        print(f"{name} R {work['R'][name]/1e9:.4f}s C {work['C'][name]/1e9:.4f}s "
              f"saved {reduction/1e9:+.4f} slot seconds")
    for k in "RC":
        print(f"{k} slot seconds summed over four pairs {sum(work[k].values())/1e9:.4f}")
    print(f"Slot savings {net/1e9:+.4f}s ({net/baseline:+.2%} of R), three tasks {focus/1e9:+.4f}s "
          f"({focus/baseline:+.2%} of R), other 149 tasks {(net-focus)/1e9:+.4f}s")
    print(f"Three-task share of net slot savings {focus/net:.2%}" if net > 0 else "No net slot saving")


def scaling(d, profiles):
    main = {(r["block"],r["n"]):r["elapsed"] for r in d["runs"] if r["phase"] == "main"}
    values = {n:[F(main[b,n]) for b in range(1,5)] for n in range(1,5)}
    t = {n:median(x) for n,x in values.items()}
    serial = 2*t[2]-t[1]  # Effective serial time in ns. Leave nonphysical fits unclipped.
    print(f"Fitted fraction {float(serial/t[1]):.7f}", "nonphysical" if not 0 <= serial <= t[1] else "")
    for n, ts in values.items():
        speed = t[1]/t[n]
        ratios = [float(x/y) for x,y in zip(values[1],ts)]
        occ, full = map(median, zip(*(profiles["main",b,n,"C"] for b in range(1,5))))
        print(f"{n} workers {float(t[n]/10**9):.5f}s range {float(min(ts)/10**9):.4f}-{float(max(ts)/10**9):.4f}s "
              f"speed {float(speed):.4f}x block range {min(ratios):.4f}-{max(ratios):.4f}x "
              f"efficiency {float(speed/n):.2%} occupied {float(occ):.2%} all busy {float(full):.2%}")
        if n >= 3:
            forecast = serial+(t[1]-serial)/n
            error = forecast/t[n]-1
            print(f"Held out {float(forecast/10**9):.5f}s error {float(error):+.3%}",
                  "within 10%" if abs(error) <= F(1,10) else "outside 10%")
    print("Fastest candidate median workers", min(t, key=t.get))
    decompose(d, t)


def decompose(d, medians):
    """Post hoc accounting identity. Average every term in the middle two WALL runs.

    For D(n)=n*T(n), Amdahl extrapolates D(1)+(n-1)*(D(2)-D(1)).
    Job times include waits. The remainder includes launch and shutdown gaps.
    A component's arithmetic contribution cannot identify its cause.
    """
    def components(r):
        jobs, n = r["jobs"], r["n"]
        durations = [b-a for a,b,_ in jobs]
        occupied = sum(durations)
        last = max(a for a,b,_ in jobs)
        before = n*last - sum(min(last,b)-a for a,b,_ in jobs)
        empty = n*r["elapsed"] - occupied
        return [occupied, empty, before, empty-before,
                sum(durations[:140]), sum(durations[140:148]), sum(durations[148:])]

    def errors(x, n):
        return [F((n-1)*b - (n-2)*a - c, n) for a,b,c in zip(x[1], x[2], x[n])]

    main = {(r["n"],r["block"]):r for r in d["runs"] if r["phase"]=="main"}
    centers = {}
    for n in range(1,5):
        ordered = sorted((main[n,b] for b in range(1,5)), key=lambda r:r["elapsed"])
        mid = ordered[1:3]
        values = [F(a+b,2) for a,b in zip(*(components(r) for r in mid))]
        require(sum(values[:2]) == n*medians[n], "Medians do not reconcile")
        centers[n] = values
        print(n, "central blocks", [r["block"] for r in mid],
              f"occupied {float(values[0])/1e9:.5f} and unused {float(values[1])/1e9:.5f} slot seconds")
    for n in (3,4):
        jobs, idle, early, tail, py, node, browser = errors(centers, n)
        gap = jobs+idle
        require(jobs == py+node+browser and idle == early+tail and
                gap == (2*medians[2]-medians[1])*(n-1)/n + medians[1]/n - medians[n],
                "Amdahl components do not add to the forecast error")
        print(n, "signed forecast error seconds", f"{float(gap)/1e9:+.6f}",
              "from job intervals", f"{float(jobs)/1e9:+.6f}",
              f"({float(jobs/gap):.2%})" if gap else "", "and unused slots", f"{float(idle)/1e9:+.6f}")
        print("  Python, Node-dependent, browser, unused before and after final job starts",
              [round(float(x)/1e9,6) for x in (py,node,browser,early,tail)])
        shares = []
        for block in range(1,5):
            by_n = {k:components(main[k,block]) for k in range(1,5)}
            busy, free = errors(by_n, n)[:2]
            shares.append(f"{float(busy/(busy+free)):.2%}" if busy+free else "undefined")
        print("  Job-interval share using each block independently", shares)


if __name__ == "__main__":
    data = json.loads(Path(__file__).with_name("metrics.json").read_text(encoding="utf8"))
    load = validate(data)
    print("PASS 26 full runs, 3952 commands, 6084 unit-test executions, pinned files and overlap checks.")
    paired(data)
    scaling(data, load)
