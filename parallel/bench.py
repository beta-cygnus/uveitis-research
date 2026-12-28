"""Time only the trusted, frozen Python verification queue. Standard library only."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from importlib.util import spec_from_file_location, module_from_spec
import itertools
import json
from pathlib import Path
import platform
from statistics import median
import sys
from time import perf_counter_ns

FINGERPRINT = "3a9ceac314b61982b43134a07539dfedad51e8a98f599e03dce39fff7fccdc56"


def fingerprint(root):
    digest = sha256()
    for p in sorted((p for p in root.rglob("*") if p.is_file()),
                    key=lambda p: p.relative_to(root).as_posix().lower()):
        digest.update(p.relative_to(root).as_posix().encode() + b"\0" + sha256(p.read_bytes()).digest())
    return digest.hexdigest()


def forecast(costs, order, n=4):
    load = [0.0] * n
    for j in order:
        load[load.index(min(load))] += costs[j]
    return max(load)


def assignment(runs):
    serial = [r for r in runs if r["n"] == 1 and r["phase"] == "main"]
    costs = [median(r["jobs"][j][1] - r["jobs"][j][0] for r in serial)
             for j in range(len(serial[0]["jobs"]))]
    first = list(range(len(costs)))
    heavy = sorted(first, key=lambda j: -costs[j])
    return costs, first, heavy


def trial(verify, root, commands, order, n, phase, block, label):
    env = verify.environment()

    def run(j):
        begin = perf_counter_ns() - start
        tests, error = verify.execute(commands[j], root, None, env)
        end = perf_counter_ns() - start
        if error:
            raise RuntimeError("Check failed for " + commands[j][0] + " " + error)
        return begin, end, tests

    start = perf_counter_ns()
    with ThreadPoolExecutor(max_workers=n) as pool:
        futures = {j: pool.submit(run, j) for j in order}
        jobs = [futures[j].result() for j in range(len(commands))]
    elapsed = perf_counter_ns() - start
    if len(jobs) != 69 or sum(j[2] for j in jobs) != 148:
        raise RuntimeError("Unexpected number of commands or tests")
    return dict(n=n, phase=phase, block=block, label=label, elapsed=elapsed, jobs=jobs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("release", type=Path, help="freshly extracted Bristol-Same-Eye.zip project folder")
    parser.add_argument("output", type=Path, help="new JSON file outside the release")
    args = parser.parse_args()
    root = args.release.resolve()
    if sys.flags.optimize or not sys.dont_write_bytecode or args.output.resolve().is_relative_to(root):
        parser.error("Run with -B, no optimization and output outside the release.")
    if args.output.exists() or fingerprint(root) != FINGERPRINT:
        parser.error("Expected new output and exactly the unmodified 256-file release, including checksums.")
    spec = spec_from_file_location("frozen", root / "verify.py")
    verify = module_from_spec(spec)
    spec.loader.exec_module(verify)
    commands = verify.commands(True, False)
    first = list(range(len(commands)))
    data = dict(fingerprint=FINGERPRINT, start_utc=datetime.now(timezone.utc).isoformat(),
                python=platform.python_version(), system=platform.system(), commands=commands, runs=[])

    def time_run(order, n, phase, block, label="original"):
        r = trial(verify, root, commands, order, n, phase, block, label)
        data["runs"].append(r)
        print(phase, block, label, n, round(r["elapsed"] * 1e-9, 4), flush=True)
        args.output.write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf8")

    time_run(first, 2, "warm", 0)
    for b, sequence in enumerate(itertools.permutations((1, 2, 4)), 1):
        for count in sequence:
            time_run(first, count, "main", b)
    costs, first, heavy = assignment(data["runs"])
    if forecast(costs, heavy) <= 0.95 * forecast(costs, first):
        for b in range(1, 7):
            orders = [(first, "original"), (heavy, "longest")]
            for order, label in orders if b % 2 else reversed(orders):
                time_run(order, 4, "order", b, label)
    if fingerprint(root) != FINGERPRINT:
        raise RuntimeError("Benchmark inputs changed")
    data["end_utc"] = datetime.now(timezone.utc).isoformat()
    args.output.write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()
