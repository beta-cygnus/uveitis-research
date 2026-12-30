"""Check the full wave analysis, including additions since the timed simulation."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
import json
from shutil import which
from time import perf_counter
from replay import job, queue

EXTRA = """queuebench.py recheck/near.py third/history.py third/movement.py
third/third.py intraday/matching.py test-four.cjs bristol/interaction_check.py
crosscheck/oracle.py third/fouraudit/peak.py third/fouraudit/both.py third/fouraudit/replay.py
third/sides.py third/peak_floor.py third/peak_fit.py""".split()


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--browser", action="store_true", help="Include Playwright with local Chromium.")
    parser.add_argument("--workers", type=int, default=4, choices=(1, 2, 3, 4))
    parser.add_argument("--json", action="store_true", help="List command names and elapsed seconds.")
    args = parser.parse_args()
    if not which("node"):
        parser.error("Node is required on PATH.")
    commands = queue(True, args.browser) + EXTRA
    if len(set(commands)) != len(commands):
        raise ValueError("Duplicate command")
    tic = perf_counter()
    with ThreadPoolExecutor(max_workers=args.workers) as workers:
        checks = list(workers.map(job, commands))
    elapsed = perf_counter() - tic
    if [name for name, _ in checks] != commands:
        raise RuntimeError("Incomplete replay")
    if args.json:
        print(json.dumps(dict(seconds=elapsed, workers=args.workers, browser=args.browser,
                              passed=len(checks), commands=checks), indent=2))
    else:
        print(f"PASS {len(checks)} checks in {elapsed:.2f} s with {args.workers} slots")
        print("Uses local extracts. Independent source downloads and previous releases are separate.")


if __name__ == "__main__":
    main()
