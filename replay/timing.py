"""Check a recorded timing run by default. --measure NEW.json repeats the fixed batch."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
import subprocess
import os
import sys
from time import perf_counter_ns

HERE = Path(__file__).resolve().parent
ORDERS = ((1, 2, 4), (2, 4, 1), (4, 1, 2), (4, 2, 1), (2, 1, 4), (1, 4, 2))
CASES = tuple(range(8))
FILES = ("model/simulate.py", "model/eyes.py", "model/chance.py", "model/mc.csv",
         "source/paths.csv", "source/readings.csv")
THREADS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS")


def check(condition, message):
    if not condition:
        raise ValueError(message)


def fingerprint(root):
    files = {key: root / key for key in FILES}
    files["replay/PLAN.md"] = HERE / "PLAN.md"
    return {name: sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
            for name, path in files.items()}


def environment():
    env = os.environ.copy()
    for key in ("PYTHONPATH", "PYTHONOPTIMIZE", "PYTHONSAFEPATH", "PYTHONVERBOSE",
                "PYTHONINSPECT", "PYTHONWARNINGS"):
        env.pop(key, None)
    env.update(dict.fromkeys(THREADS, "1"))
    env["PYTHONHASHSEED"] = "0"
    return env


def trial(root, workers, env):
    def execute(case):
        start = perf_counter_ns()
        cmd = [sys.executable, "-B", "-S", "simulate.py", "--case", str(case)]
        result = subprocess.run(cmd, cwd=root / "model", env=env,
                                stdin=subprocess.DEVNULL, capture_output=True, check=False)
        check(result.returncode == 0 and result.stdout.strip() == f"Verified scenario {case}".encode()
              and not result.stderr, f"Scenario {case} did not verify cleanly.")
        return perf_counter_ns() - start

    start = perf_counter_ns()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        durations = list(pool.map(execute, CASES))
    check(len(durations) == len(CASES), "Missing case")
    wall = perf_counter_ns() - start
    return dict(workers=workers, wall_ns=wall, case_ns=durations)


def measure(root):
    hashes = fingerprint(root)
    env = environment()
    date = datetime.now(timezone.utc).isoformat(timespec="seconds")
    begin = perf_counter_ns()
    warm = trial(root, 2, env)
    blocks = [[trial(root, w, env) for w in order] for order in ORDERS]
    elapsed = perf_counter_ns() - begin
    check(fingerprint(root) == hashes, "Workload or plan changed.")
    return dict(schema="scenario-batch-v1", started_utc=date,
                python=".".join(map(str, sys.version_info[:3])), files=hashes,
                warmup=warm, blocks=blocks, elapsed_ns=elapsed)


def fit(t1, t2):
    f = 2 * t2 / t1 - 1
    return f, t1 * (f + (1 - f) / 4)


def validate(root, data):
    check(data["schema"] == "scenario-batch-v1", "Unknown timing schema.")
    check(data["files"] == fingerprint(root), "Workload or plan differs.")
    check(len(data["blocks"]) == len(ORDERS), "Unexpected block count.")
    check(data["warmup"]["workers"] == 2, "Unexpected warm-up.")
    for block, order in zip(data["blocks"], ORDERS):
        check(tuple(x["workers"] for x in block) == order, "Unexpected worker order.")
    trials = [data["warmup"]] + [x for b in data["blocks"] for x in b]
    for x in trials:
        ns, jobs, w = x["wall_ns"], x["case_ns"], x["workers"]
        check(type(ns) is int and ns > 0 and len(jobs) == 8
              and all(type(t) is int and 0 < t <= ns for t in jobs)
              and sum(jobs) <= w * ns, "Inconsistent durations.")
    check(type(data["elapsed_ns"]) is int and data["elapsed_ns"] >= sum(t["wall_ns"] for t in trials),
          "Batch shorter than its trials.")


def report(data):
    blocks = [{x["workers"]: x["wall_ns"]/1e9 for x in b} for b in data["blocks"]]
    vectors = {w: [b[w] for b in blocks] for w in (1, 2, 4)}
    med = {w: median(t) for w, t in vectors.items()}
    f, prediction = fit(med[1], med[2])
    error = (prediction - med[4]) / med[4]
    recommended = min(w for w in med if med[w] <= 1.1 * min(med.values()))
    print(f"Fixed scenario batch, Python {data['python']}, {data['started_utc']}")
    print("Block   T1 (s)   T2 (s)   T4 (s)")
    for i, b in enumerate(blocks, 1):
        print(f"{i:>5}" + "".join(f" {b[w]:8.4f}" for w in med))
    for w, t in vectors.items():
        speed = med[1] / med[w]
        ratio = [b[1]/b[w] for b in blocks]
        print(f"{w} worker(s): median {med[w]:.4f} s, range {min(t):.4f}-{max(t):.4f}, "
              f"{speed:.3f}x, efficiency {speed/w:.2%}, "
              f"paired range {min(ratio):.3f}-{max(ratio):.3f}x")
    valid = 0 <= f <= 1
    print(f"f = {f:.6f} ({'valid' if valid else 'outside physical range'}), "
          f"held-out prediction {prediction:.4f} s, observed {med[4]:.4f} s, error {error:+.2%}")
    print("Approximation within plan:", valid and abs(error) <= .1)
    print(f"Fewest workers within 10% of fastest median: {recommended}")
    print(f"Two to four workers: {med[2]/med[4]:.3f}x")
    print(f"Timed wall {sum(map(sum, vectors.values())):.4f} s, warm-up "
          f"{data['warmup']['wall_ns']/1e9:.4f} s, entire run {data['elapsed_ns']/1e9:.4f} s")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=HERE.parent, help="trusted project root")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--measure", type=Path, metavar="NEW.json", help="time a new run and save, never overwrite")
    mode.add_argument("--check", type=Path, default=HERE / "observed.json", help="verify a saved run")
    args = parser.parse_args()
    root = args.root.resolve()
    if args.measure is not None:
        if args.measure.exists():
            parser.error("Choose an unused output file.")
        recorded = measure(root)
        validate(root, recorded)
        with args.measure.open("x", encoding="ascii", newline="\n") as f:
            json.dump(recorded, f, indent=2)
            f.write("\n")
    else:
        recorded = json.loads(args.check.read_text(encoding="ascii"))
        validate(root, recorded)
    report(recorded)


if __name__ == "__main__":
    main()
