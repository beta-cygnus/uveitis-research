"""Offline supplement for the full repository. Use --list for the exact commands.

38 Python commands cover nine evidence checks, 25 profile checks and four
graph/review checks. The review command runs its own eight checks separately.
The default adds two Node parity checks (40 total). --browser adds the local
Profile.html and Mouse.html tests (42 total) using installed Playwright and Chromium.
Uses packaged inputs, the fictional archive and serial digest replays.
Excludes original source files, timing trials and the historical verify.py.
"""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
from shutil import which
import subprocess
import sys


LEADS = (
    "chu/order.py", "crab/readers.py", "harvard/constraints.py", "harvard/hetero.py",
    "primate/terminal.py", "provenance/check.py", "shayan/check.py",
    "shayan/intervals.py", "zhang/yang.py",
)
PROFILES = (
    "mouse/source.py", "mouse/cross.py", "mouse/transfer.py", "mouse/threshold.py",
    "mouse/stability.py", "mouse/frontier.py", "mouse/curve.py", "mouse/build.py",
    "mouse/timing.py",
    "independent.py", "replay_joint.py", "selection/verify_tables.py",
    "simulate.py", "slope.py", "coupled/reverse.py --rabbit", "control.py",
    "direction/direction.py", "frontier/frontier.py", "coupled/rabbit.py",
    "selection/ambiguity.py", "parallel/batch.py --replay", "archive/test_archive.py",
    "coupled/test_pair.py", "build.py",
    "archive/check_profiles.py window/fictional validation/profiles/archive/fictional.csv "
    "--days 7,14 --endpoint DARK_B --strengths 0.1,1,10 --reference 1 --qmin 1 --qmax 1 --error 0",
)
SUITES = ("independent.py", "test_archive.py", "test_pair.py")


def check_example(text):
    result = json.loads(text)
    a, b = result["all"], result["corroborated_fall"]
    if (result["schema"] != "archive-profiles-v1" or
            [a["roster"], a["tested"], b["roster"], b["tested"]] !=
            [[16, 8], [4, 3], [4, 4], [1, 1]] or
            b["other_scale_directions"]["all_below_one"] != [1, 1]):
        raise ValueError("Fictional archive discrepancy")


def main():
    cli = ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2],
                     help="Full project root containing validation/ and parallel/")
    cli.add_argument("--jobs", type=int, default=4, choices=range(1, 5))
    cli.add_argument("--list", action="store_true", help="Show commands without running them")
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--python-only", action="store_true", help="Skip Node checks")
    mode.add_argument("--browser", action="store_true", help="Also run offline Chromium checks")
    args = cli.parse_args()
    root = args.root.resolve()
    commands = ["validation/leads/" + x for x in LEADS]
    commands.extend("validation/profiles/" + x for x in PROFILES)
    if not args.python_only:
        commands.extend(["validation/profiles/parity.cjs", "validation/profiles/coupled/parity.cjs"])
    if args.browser:
        commands.extend(["validation/profiles/test-page.cjs", "validation/profiles/mouse/browser_check.cjs"])
    commands.extend(["parallel/lead_graph.py", "parallel/lead_schedule.py", "parallel/mouse_graph.py", f"parallel/review_checks.py --jobs {args.jobs}"])
    if args.list:
        for cmd in commands:
            print(("node " if cmd.endswith(".cjs") else "python -B -S ") + cmd)
        return 0
    node = None if args.python_only else which("node")
    if not args.python_only and not node:
        cli.error("Node is required for parity checks. Use --python-only for Python checks.")
    env = os.environ.copy()
    for key in ("PYTHONOPTIMIZE", "PYTHONINSPECT", "PYTHONPATH", "PYTHONSAFEPATH",
                "NODE_OPTIONS", "REPORT_SCREENSHOTS"):
        env.pop(key, None)
    env.update(PYTHON=sys.executable, PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1",
               PYTHONIOENCODING="utf-8", PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD="1")

    def run(cmd):
        prefix = [node] if cmd.endswith(".cjs") else [sys.executable, "-B", "-S"]
        p = subprocess.run(prefix + cmd.split(), cwd=root, env=env, stdin=subprocess.DEVNULL,
                           capture_output=True, encoding="utf-8", errors="replace")
        text = (p.stdout + p.stderr).strip()
        if p.returncode or not text:
            return f"exit {p.returncode}\n{text}", 0
        if cmd.endswith(SUITES):
            found = re.search(r"^Ran (\d+) tests? in ", text, re.M)
            if not found or not int(found[1]) or not text.endswith("OK"):
                return text, 0
            return "", int(found[1])
        if "archive/check_profiles.py " in cmd:
            try:
                check_example(p.stdout)
            except (KeyError, ValueError, TypeError) as exc:
                return str(exc), 0
        return "", 0

    # The last command manages its own pool. Do not overlap it with the others.
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        results = list(pool.map(run, commands[:-1]))
    results.append(run(commands[-1]))
    failures = 0
    for cmd, (error, tests) in zip(commands, results):
        if error:
            print(f"FAILED {cmd}\n{error}", file=sys.stderr)
            failures += 1
        else:
            print("PASS", cmd.split()[0], f"({tests} tests)" if tests else "")
    total = len(commands)
    print(f"{total-failures}/{total} top-level commands passed, "
          f"{sum(n for _, n in results)} tests in the three direct Python suites.")
    return int(bool(failures))


if __name__ == "__main__":
    sys.exit(main())
