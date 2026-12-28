"""Measure a trusted full offline verification queue, including installed browsers."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext
from datetime import datetime, timezone
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import platform
import re
import shutil
from statistics import median
import subprocess
import sys
from threading import Lock
from time import perf_counter_ns

HERE = Path(__file__).resolve().parent
BLOCKS = ("1243", "2314", "3421", "4132")
PAIRS = ("AB", "BA", "BA", "AB")
PLAN = [["warm", 0, 2, "B"]]
PLAN += [["main", b, int(n), "B"] for b, row in enumerate(BLOCKS, 1) for n in row]
PLAN += [["pair", b, 4, label] for b, row in enumerate(PAIRS, 1) for label in row]


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def digest(x):
    return sha256(json.dumps(x, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def pin(root):
    total = sha256()
    files = []
    for p in root.rglob("*"):
        rel = p.relative_to(root).as_posix()
        if rel.split("/")[0] == ".git":
            continue
        require(not p.is_symlink() and "__pycache__" not in p.parts, "Expected clean ordinary files")
        if p.is_file():
            files.append(rel)
    for name in sorted(files, key=str.lower):
        total.update(name.encode() + b"\0" + sha256((root/name).read_bytes()).digest())
    return {"fingerprint": total.hexdigest(), "files": len(files)}


def orders(p, n, c):
    require(all(type(x) is int and x > 0 for x in (p, n, c)), "Missing command class")
    slots = [(j, 2, j) for j in range(p)]
    slots += [((2*j+1)*p//(4*n), 1, p+j) for j in range(n)]
    slots += [(j*p//(2*max(1, c-1)), 0, p+n+j) for j in range(c)]
    return {"A": list(range(p+n+c)), "B": [i for _, _, i in sorted(slots)]}


def inventory(root):
    spec = spec_from_file_location("snapshot", root/"verify.py")
    verify = module_from_spec(spec)
    spec.loader.exec_module(verify)
    py, plus, tasks = [verify.commands(*flags) for flags in ((True, False), (False, False), (False, True))]
    require(tasks[:len(plus)] == plus and plus[:len(py)] == py, "Expected original tail-order verifier")
    require(len({t[0] for t in tasks}) == len(tasks), "Repeated command")
    for task in tasks:
        for token in task:
            require(re.fullmatch(r"[A-Za-z0-9_.,-][A-Za-z0-9_.,/-]*", token)
                    and ".." not in token.split("/"), "Expected public relative tokens only")
        require((root/task[0]).is_file(), "Missing task")
    sizes = [len(py), len(plus)-len(py), len(tasks)-len(plus)]
    return verify, dict(commands=tasks, count=len(tasks), commands_sha256=digest(tasks),
                        classes=sizes, orders=orders(*sizes))


def versions(node, root, v, info):
    js = r"""
const {chromium} = require("playwright");
(async()=>{
 const b = await chromium.launch({headless:true, executablePath:process.env.CHROME_PATH||undefined,
  args:["--disable-background-networking","--disable-gpu","--disable-sync"]});
 try {console.log(JSON.stringify([process.versions.node, require("playwright/package.json").version,
                                 b.version(), Boolean(process.env.CHROME_PATH)]))}
 finally {await b.close()}
})().catch(()=>process.exitCode=1)
"""
    seen = []
    for folder in sorted({(root/t[0]).parent for t in info["commands"][-info["classes"][2]:]}):
        proc = subprocess.run([node, "-e", js], cwd=folder, env=v.environment(),
                              capture_output=True, timeout=60)
        require(proc.returncode == 0, "Check local Node, Playwright and CHROME_PATH")
        seen.append(json.loads(proc.stdout))
    require(all(row == seen[0] for row in seen), "Different browser environments")
    a, b, c, explicit = seen[0]
    require(all(re.fullmatch(r"[0-9]+(?:\.[0-9]+){1,4}", x) for x in (a, b, c)), "Version format")
    return dict(python=platform.python_version(), system=platform.system(), node=a, playwright=b,
                chromium=c, explicit_chromium=explicit)


def trial(root, v, node, info, design):
    phase, block, n, label = design
    env = v.environment()
    lock = Lock()

    def launch(j):
        browser = j >= sum(info["classes"][:2])
        with lock if browser and label == "B" else nullcontext():
            begin = perf_counter_ns()-start
            count, error = v.execute(info["commands"][j], root, node, env)
            end = perf_counter_ns()-start
            require(error is None, "Failed check " + info["commands"][j][0])
            return [begin, end, count]

    start = perf_counter_ns()
    with ThreadPoolExecutor(max_workers=n) as pool:
        futures = {j: pool.submit(launch, j) for j in info["orders"][label]}
        jobs = [futures[j].result() for j in range(info["count"])]
    elapsed = perf_counter_ns()-start
    return dict(phase=phase, block=block, n=n, label=label, jobs=jobs, elapsed=elapsed)


def overlap(jobs):
    level = high = 0
    for _, diff in sorted(t for a, b, _ in jobs for t in ((a, 1), (b, -1))):
        level += diff
        high = max(high, level)
    return high


def validate(data):
    require(data.get("digest") == digest({k: v for k, v in data.items() if k != "digest"}), "Changed log")
    require(data["format"] == "full-queue-v1" and data["design"] == PLAN, "Design mismatch")
    require(data["orders"] == orders(*data["classes"]), "Changed job order")
    require(sum(data["classes"]) == data["count"] == len(data["commands"])
            and digest(data["commands"]) == data["commands_sha256"], "Inventory mismatch")
    require(data["files"] > 0 and all(re.fullmatch("[a-f0-9]{64}", data[k])
            for k in ("fingerprint", "plan_sha256", "runner_sha256")), "Fingerprint")
    require(len(data["runs"]) == len(PLAN) and data.get("end_utc"), "Incomplete experiment")
    require(datetime.fromisoformat(data["end_utc"]) > datetime.fromisoformat(data["start_utc"]), "Dates")
    for r, spec in zip(data["runs"], PLAN):
        require([r[k] for k in ("phase", "block", "n", "label")] == spec, "Changed run order")
        jobs = r["jobs"]
        require(len(jobs) == data["count"] and type(r["elapsed"]) is int, "Run size")
        for a, b, tests in jobs:
            require(all(type(x) is int for x in (a, b, tests))
                    and 0 <= a < b <= r["elapsed"] and tests >= 0, "Job interval")
        require([j[2] for j in jobs] == data["tests"], "Test counts")
        require(overlap(jobs) <= r["n"], "Worker limit")
        if r["label"] == "B":
            require(overlap(jobs[-data["classes"][2]:]) == 1, "Browser overlap")


def report(data):
    validate(data)
    print("Commands, tests, executions:", data["count"], sum(data["tests"]), len(PLAN)*data["count"])
    print("Versions", data["runtime"])
    main = {(r["block"], r["n"]):r for r in data["runs"] if r["phase"] == "main"}
    series = {n:[main[b,n]["elapsed"]/1e9 for b in range(1,5)] for n in range(1,5)}
    times = {n:median(arr) for n, arr in series.items()}
    f = 2*times[2]/times[1]-1
    print(f"Effective f {f:.6f}", "nonphysical" if not 0 <= f <= 1 else "")
    for n, arr in series.items():
        t = times[n]
        ratio = times[1]/t
        speed = [round(x/y, 4) for x, y in zip(series[1], arr)]
        load = median(sum(e-s for s,e,_ in r["jobs"])/(n*r["elapsed"])
                      for (b,m),r in main.items() if n == m)
        print(f"B {n} workers {t:.4f}s [{min(arr):.4f},{max(arr):.4f}] {ratio:.4f}x "
              f"efficiency {ratio/n:.2%} occupied {load:.2%} block speedups {speed}")
        if n > 2:
            pred = times[1]*(f+(1-f)/n)
            print(f"Forecast {pred:.4f}s {pred/t-1:+.2%} within 10% {abs(pred/t-1)<=.1}")
    print("Fastest B median workers:", min(times, key=times.get))
    values = {(r["block"],r["label"]):r["elapsed"] for r in data["runs"] if r["phase"] == "pair"}
    gaps = []
    for i, seq in enumerate(PAIRS, 1):
        a, b = values[i,"A"], values[i,"B"]
        gaps.append((a-b)/a)
        print(f"Pair {i} {seq} A {a/1e9:.4f}s B {b/1e9:.4f}s reduction {gaps[-1]:+.2%}")
    strata = [median(x for x,order in zip(gaps, PAIRS) if order == seq) for seq in ("AB", "BA")]
    wins = sum(x > 0 for x in gaps)
    adopt = median(gaps) >= .05 and wins >= 3 and min(strata) > 0
    print(f"Paired median {median(gaps):+.2%} wins {wins}/4 AB {strata[0]:+.2%} BA {strata[1]:+.2%}")
    print("Adopt B at four workers" if adopt else "Retain A at four workers")


def stamp(name):
    return sha256((HERE/name).read_text(encoding="utf8").encode()).hexdigest()


def utc():
    return datetime.now(timezone.utc).isoformat()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    modes = p.add_subparsers(dest="action", required=True)
    modes.add_parser("dry").add_argument("root", type=Path)
    run = modes.add_parser("run")
    run.add_argument("root", type=Path)
    run.add_argument("log", type=Path)
    run.add_argument("--expect")
    read = modes.add_parser("check")
    read.add_argument("log", type=Path)
    read.add_argument("--root", type=Path)
    args = p.parse_args()
    require(sys.dont_write_bytecode and sys.flags.no_site and not sys.flags.optimize, "Use -B -S without -O")
    if args.action == "check":
        data = json.loads(args.log.read_text(encoding="utf8"))
        if args.root:
            root = args.root.resolve()
            require(all(data[k] == x for k,x in {**pin(root), **inventory(root)[1]}.items()), "Snapshot mismatch")
        report(data)
        return
    root = args.root.resolve()
    tree = pin(root)
    if args.action == "run":
        require(not (root/".git").exists() and not args.log.exists() and
                not args.log.resolve().is_relative_to(root), "Use a clean export and fresh external log")
        require(not args.expect or args.expect.lower() == tree["fingerprint"], "Unexpected snapshot")
    v, info = inventory(root)
    print(tree, "commands", info["count"], info["classes"], info["commands_sha256"], flush=True)
    if args.action == "dry":
        for i, j in enumerate(info["orders"]["B"]):
            if j >= info["classes"][0]:
                print(i+1, info["commands"][j][0])
        return
    node = shutil.which("node")
    require(node, "Node unavailable")
    env = versions(node, root, v, info)
    data = dict(**tree, **info, format="full-queue-v1", design=PLAN, start_utc=utc(), runtime=env,
                plan_sha256=stamp("PLAN.md"), runner_sha256=stamp("schedule.py"), runs=[])
    with args.log.open("x", encoding="utf8") as f:
        json.dump(data, f, separators=(",", ":"))

    def save():
        args.log.write_text(json.dumps(data, separators=(",", ":"))+"\n", encoding="utf8", newline="\n")

    for spec in PLAN:
        r = trial(root, v, node, info, spec)
        tests = [j[2] for j in r["jobs"]]
        require(data.setdefault("tests", tests) == tests, "Changed test counts")
        data["runs"].append(r)
        save()
        print(*spec, round(r["elapsed"]/1e9, 4), flush=True)
    data["end_utc"] = utc()
    require(tree == pin(root) and env == versions(node, root, v, info), "Inputs changed")
    require(data["plan_sha256"] == stamp("PLAN.md") and data["runner_sha256"] == stamp("schedule.py"),
            "Protocol changed")
    data["digest"] = digest(data)
    validate(data)
    save()
    report(data)


if __name__ == "__main__":
    main()
