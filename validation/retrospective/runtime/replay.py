"""Replay the local retrospective checks with Python 3.10+ and Node.js.

Use --jobs 1 through 4 for one pass, or --benchmark --out NEW_DIRECTORY
for the fixed comparison. Run --verify DIRECTORY to check the saved timings,
input hashes and output consistency without launching any checks. Add --jobs
to verify and compare a fresh pass too. Use --root for a different location
of validation/retrospective. The archive needs its original directory tree.

Run 0 is an excluded serial pilot. It sets the longest-first submission order
and the expected SHA-256 of each command's captured output. Every job starts a
fresh process in its script's directory. Wall times include the thread pool,
launches, capture, output hashing and shutdown, excluding initial file hashing,
result comparison and CSV export. Times cover software replay only. Browser
tests and optional checks on separately obtained source files are outside it.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from hashlib import sha256
import os
from pathlib import Path
import re
import shutil
from statistics import median
import subprocess
import sys
from time import perf_counter_ns


BASE = (
    "adaptation.py", "animal.py", "assignment.py", "coverage.py", "directcheck/omit.py",
    "erg/audit.py", "erg/rosenberg.py", "erg/vkh.py", "foci/check.py", "foci/matched.py",
    "grades/ahn.py", "grades/detection.py", "grades/nhp.py", "grades/orlans/check.py",
    "grades/orlans/other.py", "grades/oxford.py", "grades/sourd/check.py",
    "grades/sourd/markers.py", "grades/sourd/ratio_check.py", "grades/sourd/ratios.py",
    "grades/sourd/sourd.py", "influence.py", "kiel/behavior.py", "kiel/check.py",
    "kiel/oct_counts.py", "kiel/sensitivity.py", "nhpcheck/check.py", "quality/check.py",
    "quality/detection.py", "ratio/check.py", "shayan/check.py", "shayan/figures.py",
    "tool/replay.py", "visibility/check.py", "tool/qa.cjs",
)
EXTRA = (
    "directcheck/anchored.py", "directcheck/sharp.py", "directcheck/radius.py",
    "kiel/contrast.py", "kiel/dashboard.py", "grades/orlans/trajectory.py",
    "grades/orlans/three_dates.py", "search/check.py",
)
COMMANDS = BASE + EXTRA
DATA = (
    "animal.csv", "leakage.json", "erg/aggregates.json", "erg/vkh.json",
    "grades/ahn.json", "grades/detection.json", "kiel/aggregate.json",
    "quality/sources.csv", "shayan/figures.csv", "shayan/sources.csv", "tool/cases.json",
) + tuple("grades/sourd/" + name for name in (
    "changes.csv", "coverage.csv", "gains.json", "guides.csv", "ratios.csv", "records.csv",
))
# Other inputs are relative to the top of the project.
PROJECT_DATA = (
    "Review.html", "errors/centres.csv", "mouse/marks.csv", "mouse/means.csv",
    "validation/next/pig/histology.csv", "validation/next/pig/printed.csv",
    "validation/next/shayan/marks.csv",
)
EXTRA_DATA = tuple("validation/retrospective/search/" + filename for filename in
                   ("candidates.csv", "queries.csv", "receipts.csv"))
BLOCKS = ("1243", "2314", "3421", "4132")
SCHEDULE = (1,) + tuple(map(int, "".join(BLOCKS) + "".join(BLOCKS)[::-1]))
HEADERS = {
    "inputs.csv": ("file", "sha256"),
    "runs.csv": ("run", "jobs", "wall_s"),
    "jobs.csv": ("run", "position", "command", "elapsed_s", "output_sha256"),
}
HERE = Path(__file__).resolve().parent
DEFAULT = HERE.parent if HERE.name == "runtime" else HERE
NS = 1_000_000_000


def need(ok, message):
    if not ok:
        raise ValueError(message)


def seconds(n):
    return f"{n // NS}.{n % NS:09d}"


def ticks(value):
    need(re.fullmatch(r"(0|[1-9][0-9]*)[.][0-9]{9}", value), "Invalid elapsed time")
    n = int(value.replace(".", ""))
    need(n > 0, "Nonpositive time")
    return n


def snapshot(root):
    """Capture the driver, command entry points and the named local inputs."""
    files = {"runner": Path(__file__).resolve()}
    need(len(set(COMMANDS)) == len(COMMANDS), "Duplicate command")
    for cmd in COMMANDS:
        need(re.fullmatch(r"[a-z][a-z0-9_/]*[.](py|cjs)( --check)?", cmd),
             "Unexpected command in the frozen manifest")
    for name in sorted({cmd.split()[0] for cmd in COMMANDS} | set(DATA)):
        files["validation/retrospective/" + name] = root / name
    for name in PROJECT_DATA + EXTRA_DATA:
        files[name] = root.parents[1] / name
    return [(name, sha256(file.read_bytes()).hexdigest()) for name, file in sorted(files.items())]


def launcher(root):
    node = shutil.which("node")
    need(node, "Node.js is required for tool/qa.cjs")
    env = os.environ.copy()
    for name in ("PYTHONOPTIMIZE", "PYTHONPATH", "PYTHONWARNINGS", "NODE_OPTIONS"):
        env.pop(name, None)
    env.update(PYTHONUTF8="1", PYTHONHASHSEED="0", PYTHONDONTWRITEBYTECODE="1")

    def run(cmd):
        script, *args = cmd.split()
        file = root / script
        prefix = [node] if file.suffix == ".cjs" else [sys.executable, "-B", "-S", "-X", "utf8"]
        start = perf_counter_ns()
        child = subprocess.run([*prefix, file.name, *args], cwd=file.parent, env=env,
                               stdin=subprocess.DEVNULL, capture_output=True, timeout=90)
        if child.returncode:
            raise RuntimeError(f"{cmd} failed with exit {child.returncode}. Run it alone to inspect.")
        # Length framing distinguishes stdout from stderr. No captured text is exported.
        digest = sha256(len(child.stdout).to_bytes(8, "big") + child.stdout + child.stderr)
        return perf_counter_ns() - start, digest.hexdigest()
    return run


def batch(run, jobs, order):
    start = perf_counter_ns()
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        rows = dict(zip(order, pool.map(run, order), strict=True))
    return perf_counter_ns() - start, rows


def priority(pilot):
    return sorted(COMMANDS, key=lambda cmd: (-pilot[cmd][0], cmd))


def collect(run, inputs):
    """One excluded pilot followed by eight balanced four-run blocks."""
    tables = {"inputs.csv": inputs, "runs.csv": [], "jobs.csv": []}
    order = COMMANDS
    for index, jobs in enumerate(SCHEDULE):
        wall, rows = batch(run, jobs, order)
        tables["runs.csv"].append((str(index), str(jobs), seconds(wall)))
        for pos, (cmd, (duration, digest)) in enumerate(rows.items(), start=1):
            if index:
                need(digest == pilot[cmd][1], f"Output changed for {cmd} at run {index}")
            tables["jobs.csv"].append((str(index), str(pos), cmd, seconds(duration), digest))
        if not index:
            pilot, order = rows, priority(rows)
        print(f"Run {index:02d}  {jobs} workers  {seconds(wall)} s", flush=True)
    return tables


def verify(tables, inputs):
    """Check membership, submission order, hashes and basic timing constraints."""
    need(tables["inputs.csv"] == inputs, "Input files or runner differ from the benchmark")
    runs, records = tables["runs.csv"], tables["jobs.csv"]
    n = len(COMMANDS)
    need(len(runs) == len(SCHEDULE) and len(records) == n * len(SCHEDULE), "Incomplete run set")
    timings = {j: [] for j in range(1, 5)}
    order = COMMANDS
    for index, jobs in enumerate(SCHEDULE):
        number, workers, elapsed = runs[index]
        need((number, workers) == (str(index), str(jobs)), "Wrong run order")
        wall = ticks(elapsed)
        rows = {}
        for pos, cmd in enumerate(order, start=1):
            run, place, name, duration, digest = records[index*n + pos - 1]
            need((run, place, name) == (number, str(pos), cmd), "Wrong job or position")
            need(re.fullmatch("[0-9a-f]{64}", digest), "Malformed digest")
            if index:
                need(digest == pilot[cmd][1], f"Output mismatch at {index} for {name}")
            rows[name] = (ticks(duration), digest)
        lengths = [t for t, digest in rows.values()]
        need(max(lengths) <= wall and sum(lengths) <= jobs * wall, "Inconsistent wall time")
        if index:
            timings[jobs].append(wall)
        else:
            pilot, order = rows, priority(rows)
    return timings, pilot


def export(folder, tables):
    folder.mkdir(parents=True, exist_ok=True)
    need(not any(folder.iterdir()), "Choose a new or empty output folder")
    for name, header in HEADERS.items():
        with (folder / name).open("x", encoding="utf8", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(header)
            writer.writerows(tables[name])


def load(folder):
    tables = {}
    for name, header in HEADERS.items():
        with (folder / name).open(encoding="utf8", newline="") as f:
            reader = csv.reader(f, strict=True)
            need(tuple(next(reader, ())) == header, "Unexpected CSV header")
            tables[name] = list(map(tuple, reader))
    return tables


def report(timings):
    t = {p: median(data) / NS for p, data in timings.items()}
    s = 2 * t[2] / t[1] - 1
    print(f"{len(COMMANDS)} commands, eight runs per width, pilot excluded")
    print(f"Amdahl fit from one and two workers, serial fraction {s:.6f}")
    if not 0 <= s <= 1:
        print("The fitted fraction is outside [0, 1]. These forecasts are diagnostic only.")
    print("workers  min_s  median_s  max_s  speedup  efficiency  model_s  model_error_pct")
    for p, data in timings.items():
        speed = t[1] / t[p]
        pred = t[1] * (s + (1 - s) / p)
        error = "fit" if p <= 2 else f"{100 * (pred / t[p] - 1):+.2f}"
        print(p, f"{min(data)/NS:.6f} {t[p]:.6f} {max(data)/NS:.6f} {speed:.4f}",
              f"{speed/p:.2%} {pred:.6f} {error}")
    print("Fewest workers within 5% of the best median",
          min(p for p in t if t[p] <= 1.05 * min(t.values())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=DEFAULT)
    parser.add_argument("--jobs", type=int, choices=range(1, 5))
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--benchmark", action="store_true")
    modes.add_argument("--verify", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.benchmark != bool(args.out) or (args.benchmark and args.jobs):
        parser.error("Use --benchmark together with --out, without --jobs")
    root = args.root.resolve()
    inputs = snapshot(root)
    if args.benchmark:
        need(not args.out.exists() or not any(args.out.iterdir()), "Choose an empty output folder")
        tables = collect(launcher(root), inputs)
        verify(tables, snapshot(root))
        export(args.out, tables)
        timings, _ = verify(load(args.out), inputs)
        report(timings)
        return
    pilot = None
    if args.verify:
        timings, pilot = verify(load(args.verify), inputs)
        report(timings)
        if not args.jobs:
            return
    wall, rows = batch(launcher(root), args.jobs or 1, priority(pilot) if pilot else COMMANDS)
    for name, (length, digest) in rows.items():
        if pilot:
            need(pilot[name][1] == digest, f"Fresh output differs for {name}")
        print(name, seconds(length), digest)
    need(snapshot(root) == inputs, "Named inputs changed during replay")
    print(f"PASS {len(rows)} checks in {seconds(wall)} seconds")


if __name__ == "__main__":
    main()
