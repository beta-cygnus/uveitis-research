"""Replay a saved mouse benchmark or measure a fresh trial with --run NEW.json."""
from argparse import ArgumentParser
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from fractions import Fraction as F
from hashlib import sha256
from itertools import permutations, product, repeat
from multiprocessing import get_context
from pathlib import Path
from statistics import median
from time import perf_counter_ns
import json
import os
import platform

import curve
import source

BASE = curve.HERE
WORKERS = (1,2,4)
BLOCKS = tuple(permutations(WORKERS))
ORDER = tuple(n for block in BLOCKS for n in block)
FILES = ("Timing-plan.md","curve.py","frontier.py","source.py","profiles.csv","detection.csv")


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",",":")).encode()).hexdigest()


def inputs():
    files = [Path(__file__), *(BASE/name for name in FILES)]
    return {p.name: sha256(p.read_text(encoding="utf-8").encode()).hexdigest() for p in files}


def batch(n):
    start = perf_counter_ns()
    text = (BASE/"profiles.csv").read_text(encoding="ascii")
    curve.require(sha256(text.encode()).hexdigest() == source.LOCK, "Profile table changed")
    panels = source.parse(text, curve.PANELS)
    mice = [m for name, group in panels.items() if name != "Mdx52" for m in group]
    jobs = list(product((0,1), curve.ERRORS))
    curve.require(len(mice)==60 and len(jobs)==8, "Wrong batch size")
    if n == 1:
        tables = [curve.block(mice,i,e) for i,e in jobs]
    else:
        with ProcessPoolExecutor(n, mp_context=get_context("spawn")) as pool:
            tables = list(pool.map(curve.block, repeat(mice,len(jobs)), *zip(*jobs), chunksize=1))
    data = {"lower":{},"upper":{}}
    for (i,e), table in zip(jobs,tables,strict=True):
        data[("lower","upper")[i]][str(e)] = table
    curve.verify(data)
    answer = digest(data)
    return dict(workers=n, elapsed_ns=perf_counter_ns()-start, result_sha256=answer)


def now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def measure():
    log = dict(protocol="mouse-1",sources=inputs(),os=platform.system(),
               python=platform.python_version(),implementation=platform.python_implementation(),
               logical_cpus=os.cpu_count(),start=now(),warmup=batch(2),runs=[])
    for n in ORDER:
        row = batch(n)
        curve.require(row["result_sha256"] == log["warmup"]["result_sha256"], "Output changed")
        log["runs"].append(row)
    log["end"] = now()
    log["digest"] = digest(log)
    return log


def report(log, replay):
    curve.require(log["protocol"]=="mouse-1" and
                  log["digest"] == digest({k:v for k,v in log.items() if k!="digest"}), "Log changed")
    curve.require(log["sources"] == inputs(), "Source hashes differ")
    rows = [log["warmup"],*log["runs"]]
    curve.require(tuple(r["workers"] for r in rows)==(2,*ORDER), "Trial order changed")
    curve.require(all(type(r["elapsed_ns"]) is int and r["elapsed_ns"]>0 for r in rows), "Duration")
    hashes = {r["result_sha256"] for r in rows}
    curve.require(len(hashes)==1, "Result hashes differ")
    answer = hashes.pop()
    if replay:
        curve.require(digest(curve.curves()) == answer, "Fresh result disagrees")
    print("PASS 1 warm-up and 18 timed batches with result", answer)
    times = [F(r["elapsed_ns"],10**9) for r in log["runs"]]
    blocks = [dict(zip(b,times[3*i:3*i+3],strict=True)) for i,b in enumerate(BLOCKS)]
    winners = [tuple(n for n in WORKERS if b[n]==min(b.values())) for b in blocks]
    med = {n: median(b[n] for b in blocks) for n in WORKERS}
    t1,t2,t4 = med.values()
    for n,t in med.items():
        ts = [b[n] for b in blocks]
        ratios = [b[1]/b[n] for b in blocks]
        print(f"{n} worker(s): {float(t):.6f} s median [{float(min(ts)):.6f}, {float(max(ts)):.6f}], "
              f"{float(t1/t):.3f}x, paired range [{float(min(ratios)):.3f}, {float(max(ratios)):.3f}], "
              f"{winners.count((n,))} outright wins")
    print("Block winners (ties included)", winners)
    print("Fastest median", [n for n in WORKERS if med[n] == min(med.values())])
    f = 2*t2/t1 - 1
    predicted = t1*(f+(1-f)/4)
    error = abs(predicted-t4)/t4
    hit = 0<=f<=1 and error<=F(1,10)
    print(f"f = {float(f):.6f}, predicted T4 = {float(predicted):.6f} s, "
          f"relative error {float(error):.2%}, forecast {'pass' if hit else 'miss'}")


def main():
    parser = ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--run",type=Path,metavar="NEW.json")
    mode.add_argument("--log",type=Path,default=BASE/"times.json")
    args = parser.parse_args()
    if args.run:
        curve.require(not args.run.exists(), "Use a new log file")
        log = measure()
        report(log,False)
        with args.run.open("x",encoding="utf-8",newline="\n") as f:
            json.dump(log,f,indent=2)
            f.write("\n")
    else:
        report(json.loads(args.log.read_text(encoding="utf-8")),True)


if __name__ == "__main__":
    main()
