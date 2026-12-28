"""Verify the calibration package using the complete project, offline.

Run the Python checks, including the fictional CSV suite and the in-memory
HTML comparison. --node adds four JavaScript parity checks. No browser,
downloads, output regeneration, local lab files or timing trials.
"""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import re
from shutil import which
import subprocess
import sys


CHECKS = (
    "check_grid.py", "solve.py", "timing.py", "floors.py",
    "observed/observed.py", "observed/test_observed.py",
    "observed/difference.py", "observed/steps.py", "records/test_local.py", "records/guardrails.py",
    "records/test_joint.py", "records/free.py",
    "verify.py", "contrast.py", "bands.py", "loss.py", "ratios.py",
    "bridge/unchanged.py", "bridge/fixed.py", "bridge/brighter.py", "bridge/dimmer.py",
    "schedule.py", "draw.py", "build.py",
)
JAVASCRIPT = ("fit-test.cjs", "intake-test.cjs", "joint-test.cjs", "combined-test.cjs")


def main():
    parser = ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[3],
                        help="Full project directory containing validation/ and tasks.csv")
    parser.add_argument("--node", action="store_true", help="Also test the JS engines with Node.js")
    parser.add_argument("--jobs", type=int, choices=range(1,5), default=4)
    parser.add_argument("--list", action="store_true", help="List programs without executing them")
    args = parser.parse_args()
    base = args.root.resolve() / "validation" / "next" / "calibration"
    scripts = CHECKS + (JAVASCRIPT if args.node else ())
    if args.list:
        for name in scripts:
            print("node " + name + " --python PATH" if name in JAVASCRIPT else "python -B -S " + name)
        return 0
    if not base.is_dir():
        parser.error("Missing validation/next/calibration/. Supply the project with --root.")
    node = which("node") if args.node else None
    env = os.environ.copy()
    for name in ("PYTHONOPTIMIZE", "PYTHONINSPECT", "PYTHONSAFEPATH", "PYTHONPATH",
                 "NODE_OPTIONS", "NODE_COMPILE_CACHE"):
        env.pop(name, None)
    env.update(PYTHON=sys.executable, PYTHONUTF8="1", PYTHONIOENCODING="utf-8",
               PYTHONDONTWRITEBYTECODE="1")

    def run(name):
        script = base / name
        if not script.is_file():
            return "missing script"
        if name in JAVASCRIPT:
            if not node:
                return "Node.js was not found on PATH"
            command = [node, script.name, "--python", sys.executable]
        else:
            command = [sys.executable, "-B", "-S", script.name]
        try:
            proc = subprocess.run(command, cwd=script.parent, stdin=subprocess.DEVNULL,
                                  env=env, capture_output=True, encoding="utf-8", errors="replace")
        except OSError as exc:
            return f"Could not launch ({type(exc).__name__})"
        text = (proc.stdout + proc.stderr).strip()
        if proc.returncode:
            return f"exit {proc.returncode}\n{text[-1600:]}"
        if not text:
            return "no verification output"
        if script.name.startswith("test_"):
            if not (re.search(r"^Ran [1-9]\d* tests? in ", text, re.M) and text.endswith("OK")):
                return "test completion unconfirmed\n" + text[-800:]
        return None

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        results = list(pool.map(run, scripts))
    for name, error in zip(scripts, results):
        if error:
            print(f"FAIL {name}\n{error}", file=sys.stderr)
    passed = results.count(None)
    print(f"{passed}/{len(scripts)} calibration commands passed. " +
          ("Node checks included." if args.node else "Node checks skipped (use --node)."))
    return int(passed != len(scripts))


if __name__ == "__main__":
    sys.exit(main())
