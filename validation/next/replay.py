"""Replay the same-eye checks from the full project, offline.

Default checks use packaged observations, a fictional pilot and stored timings
with a live digest check. --node adds four dependency-free JS checks and
compares the packaged SameEye.html with a fresh in-memory build. No browser,
new benchmarks, optional source files, network access or generated files.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
from shutil import which
import subprocess
import sys


# Relative to validation/next/. Each command runs in its own script directory.
# Exclude shayan/figure.py, which requires external source material.
EXAMPLE = "pilot/pilot.py synthetic.csv --days 14,21 --json"
CORE = (
    "pig/session/session.py", "pig/smooth/exact.py", "pig/reference/reference.py",
    "pig/check.py", "pig/joint_check.py", "pig/smooth/projection.py", "pig/shape.py",
    "pig/joint.py", "pig/extract.py", "pig/audit/geometry.py", "pig/light.py",
    "pig/check_light.py", "pig/paper.py",
    "selection/select_eyes.py", "selection/check.py", "selection/reference/reference.py",
    "selection/reference/sharp.py",
    "linkage/relink.py", "linkage/tang.py", "linkage/rabbit.py", "linkage/check.py",
    "tang/markers.py", "repeat/perturb.py", "repeat/check.py",
    "shayan/trough.py", "shayan/check.py", "eyes/eyes.py", "eyes/detection.py",
    "eyes/leverage.py", "planes/planes.py", "equine/check.py", "primate/check.py",
    "view/check.py", "vet/check.py", "repositories/clinical.py", "repositories/trough.py",
    "search/check.py", "../register.py", "pilot/test_pilot.py", EXAMPLE,
    "parallel/schedule.py", "parallel/draw.py", "parallel/bench.py",
)
TOOL = ("tool/curves-test.cjs", "tool/bounds-test.cjs", "tool/spatial-test.cjs", "pilot/review-test.cjs", "tool/build.py")


def pilot_check(text):
    report = json.loads(text)
    for group, key, eyes, mice in (
        ("coverage", "roster", 12, 6), ("horizontal", "visible_to_absent", 8, 4),
        ("late_V_after_H_loss", "visible", 3, 2), ("prior_among_exceptions", "missed", 1, 1)
    ):
        if report[group][key] != {"eyes": eyes, "mice": mice}:
            raise ValueError("Fictional pilot aggregate differs")


def main():
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2],
                     help="Project root containing validation/, tasks.csv and SameEye.svg")
    cli.add_argument("--jobs", type=int, choices=range(1, 5), default=4)
    cli.add_argument("--node", action="store_true", help="Also check JS and SameEye.html")
    cli.add_argument("--list", action="store_true", help="List commands without executing them")
    args = cli.parse_args()
    base = args.root.resolve() / "validation" / "next"
    commands = CORE + (TOOL if args.node else ())
    if args.list:
        for command in commands:
            path, *extra = command.split()
            engine = "node" if path.endswith(".cjs") else "python -B -S"
            print(f"[{Path(path).parent.as_posix()}]", engine, Path(path).name, *extra)
        return 0
    if not base.is_dir():
        cli.error("Project must contain validation/next/. Supply the full project with --root.")
    node = which("node") if args.node else None
    if args.node and not node:
        cli.error("Node.js must be on PATH for --node. Omit the flag for Python alone.")
    env = os.environ.copy()
    for key in ("PYTHONPATH", "PYTHONOPTIMIZE", "PYTHONINSPECT", "PYTHONSAFEPATH",
                "NODE_OPTIONS", "NODE_COMPILE_CACHE"):
        env.pop(key, None)
    env.update(PYTHON=sys.executable, PYTHONUTF8="1", PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")

    def run(command):
        name, *extra = command.split()
        script = base / name
        if not script.is_file():
            return "missing script"
        engine = [node] if name.endswith(".cjs") else [sys.executable, "-B", "-S"]
        try:
            proc = subprocess.run(engine + [script.name, *extra], cwd=script.parent,
                                  stdin=subprocess.DEVNULL, env=env, capture_output=True,
                                  encoding="utf-8", errors="replace")
            text = (proc.stdout + proc.stderr).strip()
            if proc.returncode:
                return f"exit {proc.returncode}\n{text[-1600:]}"
            if not text:
                return "no verification output"
            if command == EXAMPLE:
                pilot_check(proc.stdout)
            if name == "pilot/test_pilot.py" and not (
                re.search(r"^Ran [1-9]\d* tests? in ", text, re.M) and text.endswith("OK")
            ):
                return "unconfirmed test result\n" + text[-800:]
        except (OSError, ValueError, TypeError, KeyError) as exc:
            return str(exc) or type(exc).__name__
        return None

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        results = list(pool.map(run, commands))
    for command, error in zip(commands, results):
        if error:
            print(f"FAIL {command}\n{error}", file=sys.stderr)
    passed = results.count(None)
    print(f"{passed}/{len(commands)} offline commands passed. " +
          ("JavaScript and HTML included." if args.node else "JavaScript and HTML skipped (--node)."))
    return int(passed != len(commands))


if __name__ == "__main__":
    sys.exit(main())
