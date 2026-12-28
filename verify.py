"""Replay the trusted project offline, without rebuilding files or retiming the benchmark."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from threading import Lock

HERE = Path(__file__).resolve().parent

# Commands are an explicit allowlist, never assembled from user CSVs or directory scans.
# Each entry is a replay command. Unit tests inside each are counted separately.
CORE = (
    "model/simulate.py", "model/placement.py", "model/exact.py", "model/check.py",
    "model/focal.py", "model/chance.py", "model/test_chance.py",
    "proof/proof.py", "proof/test_proof.py",
    "sensitivity/sensitivity.py --model model", "sensitivity/test_sensitivity.py",
    "pairing/compare.py", "pairing/independent.py", "pairing/test_compare.py",
    "pairing/relink.py", "pairing/coupling.py", "pairing/fellow.py", "pairing/test_fellow.py",
    "joint/joint.py", "joint/test_joint.py", "read/check.py",
    "fields/fields.py", "fields/test_fields.py",
    "mouse/means.py", "mouse/panels.py", "mouse/test_means.py",
    "errors/errors.py", "errors/test_errors.py",
    "thickness/bounds.py", "thickness/test_bounds.py",
    "thickqa/replay.py", "thickqa/test_thickqa.py",
    "critique/check.py --base .", "anchors/check.py", "clarity/check.py",
    "human/overlap.py", "human/test_overlap.py", "ledger/traces.py", "zhu/zhu.py",
    "adjacent/adjacent.py", "adjacent/test_adjacent.py",
    "side/side.py", "side/test_side.py", "reread/reread.py", "reread/test_reread.py",
    "vet/vet.py", "vet/test_vet.py",
    "optics/optics.py --vet vet/ratios.csv", "optics/test_optics.py",
    "archive/test_archive.py", "intervals/test_linked.py", "persistence/test_persist.py",
    "missing/test_missing.py", "denominator/test_denominator.py",
    "replay/test_timing.py", "replay/timing.py", "replay/diagnose.py", "app/build.py",
    "spatial/response.py", "spatial/challenge.py", "spatial/test_response.py",
    "spatial/decimal_check.py", "source/check_paths.py", "evidence/identification.py",
    "parallel/check.py", "parallel/test_bench.py", "rodent/read.py",
    "animal/animal.py", "animal/test_animal.py", "human-link/check.py",
    "human-link/qualification.py", "human-link/serial_grades.py", "human-link/test_check.py",
    "control/compare.py", "control/heldout.py", "control/test_cases.py",
    "control/scenario.py", "control/test_scenario.py", "validation/six_dates.py control/mice.csv",
    "side-check/side_check.py", "side-check/six.py", "order-check/order.py",
    "validation/check.py", "rat-link/limits.py", "rat-link/test_limits.py",
    "fields-link/quality.py", "fields-link/readers.py", "fields-link/test_checks.py",
    "outside/outside.py", "outside/test_outside.py", "partial-link/check.py",
    "theses/vectors.py", "components/input.py",
    "components/summary.py", "components/limits.py", "components/test_limits.py",
    "components/independent/test_graph.py", "components/visibility.py", "components/vcheck/check.py",
    "outside-transfer/transfer.py",
    "outside-transfer/test_transfer.py", "outside-transfer/matched/matched.py",
    "outside-transfer/matched/test_matched.py", "flip/check.py",
    "decision/fixtures.py --full", "parallel/efficiency.py", "bridge/tie_check.py", "bridge/possible.py", "bridge/screen.py",
    "parallel/schedule/schedule.py check parallel/schedule/fullqueue.json",
    "validation/crab/change/audit/witness.py", "validation/attempt/verify.py",
    "validation/crab/change/changes.py", "validation/yield/coverage_bound.py",
    "parallel/schedule/audit/audit.py", "window/independent.py", "parallel/dag.py", "parallel/kernels/audit.py",
    "parallel/kernels/experiment.py check parallel/kernels/metrics.json",
    "parallel/kernels/packing.py", "parallel/kernels/order.py parallel/kernels/order.json",
    "parallel/kernels/test_dispatch.py",
    "parallel/kernels/test_exact.py", "parallel/kernels/test_paths.py",
    "validation/ward/verify.py", "validation/ward/alt/verify.py", "validation/ward/alt/demo.py",
    "validation/ward/lattice/lattice.py",
    "window/test_report.py", "window/test_visibility.py", "window/test_status.py", "validation/pairs/pairs.py",
    "parallel/schedule/test_schedule.py", "validation/crab/crab.py", "validation/crab/audit/moments.py",
    "decision/build.py", "validation/register.py", "bridge/test_bridge.py", "bridge/value/verify.py",
    "bridge/adaptive/stress.py", "bridge/cost.py", "bridge/proof/replay.py", "bridge/quality/quality.py",
    "bridge/adaptive/certificate.py", "bridge/budget/budget.py", "repeat/compare.py", "repeat/test_compare.py", "function-check/audit.py", "exposure/verify.py",
)
EXAMPLES = {
    "archive/archive.py": ("same-eye-v1", {"all.joint": [2, 1], "all.joint_upper": [5, 3]}),
    "intervals/linked.py": ("same-eye-uncertainty-v1", {"counts.any_rise.min_windows": 2,
                                                        "counts.retained_rise.min_windows": 1}),
    "persistence/persist.py": ("same-eye-persistence-v1", {"all.retained": [1, 1],
                                                            "all.retained_upper": [2, 2]}),
    "missing/missing.py": ("same-eye-missing-v1", {"all.v_drop": [5, 3],
                                                   "bounds.rise.min_windows": 1,
                                                   "bounds.rise.max_windows": 2}),
    "denominator/denominator.py": ("same-eye-denominator-v1", {"hypothetical.lower.fraction": "1/2",
                                                              "hypothetical.upper.fraction": "2/3"}),
}
NODE = ("webcheck/parity.py --page Explore.html", "webcheck/extended.py", "app/display.cjs", "webcheck/boundary.cjs", "serial/check.cjs", "decision/exhaust.cjs", "window/engine-check.cjs", "window/parity.cjs")


def commands(python_only, browser):
    selected = list(CORE)
    selected += [f"{key} {key.split('/')[0]}/synthetic.csv --schedule 0,7,14" for key in EXAMPLES]
    if not python_only:
        selected.extend(NODE)
        if browser:
            selected.extend(("app/test-page.cjs","decision/test-page.cjs","decision/test-conditional.cjs","decision/test-report.cjs"))
    return [s.split() for s in selected]


def environment():
    env = os.environ.copy()
    for key in ("PYTHONOPTIMIZE", "PYTHONPATH", "PYTHONINSPECT", "PYTHONSAFEPATH",
                "PYTHONVERBOSE", "PYTHONWARNINGS", "NODE_OPTIONS", "REPORT_SCREENSHOTS"):
        env.pop(key, None)
    env.update(PYTHON=sys.executable, PYTHONDONTWRITEBYTECODE="1", PYTHONNOUSERSITE="1", PYTHONUTF8="1",
               PYTHONIOENCODING="utf-8", PYTHONHASHSEED="0", PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD="1")
    env["VECLIB_MAXIMUM_THREADS"] = "1"
    for name in ("OMP", "OPENBLAS", "MKL", "NUMEXPR", "BLIS"):
        env[name + "_NUM_THREADS"] = "1"
    return env


def check_output(script, stdout, stderr):
    if script == "model/check.py" or Path(script).name.startswith("test_"):
        match = re.search(r"^Ran ([1-9][0-9]*) tests? in ", stderr, re.MULTILINE)
        if not match or stderr.strip().splitlines()[-1] != "OK":
            raise ValueError("No successful unskipped unit-test suite.")
        return int(match.group(1))
    if not stdout.strip():
        raise ValueError("Empty result.")
    if script in EXAMPLES:
        result = json.loads(stdout)
        schema, keys = EXAMPLES[script]
        if result["schema"] != schema or result["schedule"] != [0, 7, 14]:
            raise ValueError("Unexpected fictional report schema or schedule.")
        for field, expected in keys.items():
            current = result
            for part in field.split("."):
                current = current[part]
            if current != expected:
                raise ValueError("Fictional report mismatch at " + field)
    if script.endswith(".cjs") or script.startswith("webcheck/"):
        if not stdout.startswith("PASS"):
            raise ValueError("Expected a successful JavaScript check.")
    return 0


def execute(task, root, node, env):
    js = task[0].endswith(".cjs")
    cmd = [node, *task] if js else [sys.executable, "-B", "-S", *task]
    if not js and task[0].startswith("webcheck/"):
        cmd.extend(("--node", node))
    try:
        proc = subprocess.run(cmd, cwd=root, env=env, stdin=subprocess.DEVNULL,
                              capture_output=True, text=True, encoding="utf-8", errors="replace")
        if proc.returncode:
            detail = (proc.stderr or proc.stdout).strip().splitlines()
            hint = next((line for line in detail if "Error:" in line or "AssertionError" in line), detail[-1] if detail else "No diagnostic.")
            return 0, f"exit {proc.returncode}. " + hint[:240]
        return check_output(task[0], proc.stdout, proc.stderr), None
    except (OSError, ValueError, KeyError, IndexError, TypeError) as exc:
        return 0, str(exc)[:240]


def submit_checks(pool, tasks, root, node, env, interleave):
    if not interleave:
        return [pool.submit(execute, task, root, node, env) for task in tasks]
    # Schedule B from parallel/schedule/schedule.py. Keep the inventory and
    # reporting order. Interleave submissions and serialize browser checks.
    p, n = len(CORE)+len(EXAMPLES), len(NODE)
    c = len(tasks)-p-n
    slots = [(i, 2, i) for i in range(p)]
    slots += [((2*j+1)*p//(4*n), 1, p+j) for j in range(n)]
    slots += [(j*p//(2*max(1, c-1)), 0, p+n+j) for j in range(c)]
    gate = Lock()

    def browser_check(task):
        with gate:
            return execute(task, root, node, env)

    futures = [None]*len(tasks)
    for _, _, i in sorted(slots):
        if i >= p+n:
            futures[i] = pool.submit(browser_check, tasks[i])
        else:
            futures[i] = pool.submit(execute, tasks[i], root, node, env)
    return futures


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--root", type=Path, default=HERE, help="trusted project root")
    p.add_argument("--jobs", type=int, choices=(1, 2, 3, 4), default=4, help="concurrent checks")
    p.add_argument("--list", action="store_true", help="list the selected checks without running them")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--python-only", action="store_true", help="exclude all Node checks")
    mode.add_argument("--browser", action="store_true", help="also run installed Playwright and local Chromium")
    args = p.parse_args()
    root = args.root.resolve()
    tasks = commands(args.python_only, args.browser)
    node = None
    if not args.python_only and not args.list:
        node = shutil.which("node")
        if not node:
            p.error("Node is required unless --python-only is selected.")
    if len({t[0] for t in tasks}) != len(tasks):
        p.error("Duplicate check in the command inventory.")
    absent = [task[0] for task in tasks if not (root / task[0]).is_file()]
    if absent:
        p.error("Missing required checks " + ", ".join(absent))
    if args.list:
        for task in tasks:
            print(("node " if task[0].endswith(".cjs") else "python -B -S ") + " ".join(task))
        print(f"{len(tasks)} selected commands.")
        return 0

    env = environment()
    failed, tests = 0, 0
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futures = submit_checks(pool, tasks, root, node, env, args.browser and args.jobs == 4)
        for task, future in zip(tasks, futures):
            n, error = future.result()
            tests += n
            if error is not None:
                failed += 1
                print("FAIL", task[0], error, flush=True)
            else:
                print("PASS " + task[0] + (f" ({n} unit tests)" if n else ""), flush=True)
    print(f"{len(tasks)-failed}/{len(tasks)} commands passed, {tests} unit tests, {failed} failures.")
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())
