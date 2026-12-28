"""Retiming a pinned verification snapshot. No network access."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import platform
import sys
from time import perf_counter_ns
from bench import fingerprint

PIN = "d805ed4d9482fdc99ef88a3e79c7b82c54c961e757dd3f6a6237ce6532cb597a"
DESIGN = ("1243", "2314", "3421", "4132")


def main(root, out):
    if out.exists() or out.resolve().is_relative_to(root.resolve()) or not sys.dont_write_bytecode:
        raise ValueError("Use -B and a new output path outside the frozen snapshot")
    if sys.flags.optimize or fingerprint(root) != PIN:
        raise ValueError("Unexpected snapshot or optimized environment")
    spec = spec_from_file_location("frozen", root / "verify.py")
    v = module_from_spec(spec)
    spec.loader.exec_module(v)
    commands = v.commands(True, False)
    if len(commands) != 109:
        raise ValueError("Expected 109 commands")
    report = dict(start_utc=datetime.now(timezone.utc).isoformat(), python=platform.python_version(),
                  system=platform.system(), fingerprint=PIN, commands=commands, runs=[])
    for block, order in enumerate(("2", *DESIGN)):
        for number in order:
            env = v.environment()
            n = int(number)

            def timed(job):
                begin = perf_counter_ns()-start
                count, error = v.execute(job, root, None, env)
                end = perf_counter_ns()-start
                if error is not None:
                    raise RuntimeError(job[0] + " " + error)
                return begin, end, count

            start = perf_counter_ns()
            with ThreadPoolExecutor(max_workers=n) as pool:
                futures = [pool.submit(timed, task) for task in commands]
                jobs = [f.result() for f in futures]
            elapsed = perf_counter_ns()-start
            if sum(x[2] for x in jobs) != 201:
                raise ValueError("Test inventory changed")
            print(block, n, round(elapsed/1e9, 4), flush=True)
            report["runs"].append(dict(phase="main" if block else "warm", block=block,
                                       n=n, elapsed=elapsed, jobs=jobs))
            out.write_text(json.dumps(report, separators=(",", ":"))+"\n", encoding="utf8", newline="\n")
    if fingerprint(root) != PIN:
        raise ValueError("Target changed")
    report["end_utc"] = datetime.now(timezone.utc).isoformat()
    out.write_text(json.dumps(report, separators=(",", ":"))+"\n", encoding="utf8", newline="\n")


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    main(args.root.resolve(), args.output)
