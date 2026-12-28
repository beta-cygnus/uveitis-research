"""Verify stored suite timing arithmetic. --record NEW.json repeats the local trial."""
from argparse import ArgumentParser
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
from shutil import which
from statistics import median
from subprocess import run, DEVNULL
import sys
from time import perf_counter_ns as clock

HERE = Path(__file__).resolve().parent
PIN = "8d3e4ca8e83fe141019e49192f5e5c90e2b3b192052c46bab2e8aace690d12d5"
ORDER = [1,4,4,1,1,4]
SUMMARY = "48/48 offline commands passed. JavaScript and HTML included."


def require(ok, message):
    if not ok:
        raise ValueError(message)


def checksum(data):
    return sha256(json.dumps(data, sort_keys=True, separators=(",",":")).encode()).hexdigest()


def source(path):
    return sha256(path.read_text(encoding="utf8").encode()).hexdigest()


def verify(log):
    require(log["runner"] == PIN and log["plan"] == source(HERE/"Batch-plan.md"), "Plan or runner")
    rows = log["trials"]
    require([r["jobs"] for r in rows] == ORDER, "Trial order")
    require(len(set(log["commands"])) == len(log["commands"]) == 48, "Command count")
    for r in rows:
        require(r["success"] == SUMMARY and type(r["ns"]) is int and r["ns"] > 0, "Trial")
    profile = log["profile_ns"]
    require(len(profile) in (0,48) and all(type(t) is int and t > 0 for t in profile), "Profile")
    require(sum(r["ns"] for r in rows)+sum(profile) <= log["elapsed_ns"] <= 180*10**9, "Budget")
    a,b = ([r["ns"] / 1e9 for r in rows if r["jobs"] == j] for j in [1,4])
    x,y = median(a),median(b)
    for i,(p,q) in enumerate(zip(a,b),1):
        print(f"Round {i}, 1 job {p:.4f} s, 4 jobs {q:.4f} s, {p/q:.3f}x")
    print(f"Medians {x:.4f} and {y:.4f} s, {x/y:.3f}x, {x-y:.4f} s saved, ideal {x/4:.4f} s")
    for t,name in sorted(zip(profile,log["commands"]),reverse=True)[:5]:
        print(f"Profile {t/1e9:.4f} s ({100*t/sum(profile):.1f}%) {name}")


def record(root):
    start = clock()
    folder = root/"validation"/"next"
    runner = folder/"replay.py"
    node = which("node")
    require(node and source(runner) == PIN, "Need Node on PATH and the specified replay version")
    py = [sys.executable, "-B", "-S"]
    suite = py + ["replay.py", "--node"]
    env = os.environ.copy()
    for k in ("PYTHONPATH","PYTHONOPTIMIZE","PYTHONINSPECT","PYTHONSAFEPATH",
              "NODE_OPTIONS","NODE_COMPILE_CACHE"):
        env.pop(k,None)
    env.update(PYTHON=sys.executable,PYTHONUTF8="1",PYTHONIOENCODING="utf-8",PYTHONDONTWRITEBYTECODE="1")

    def remaining():
        return 180 - (clock()-start)/1e9

    def timed(args,cwd=folder):
        budget = remaining()
        require(budget > 0, "Budget exhausted")
        t = clock()
        p = run(args,cwd=cwd,env=env,stdin=DEVNULL,capture_output=True,encoding="utf8",timeout=budget)
        ns = clock()-t
        require(p.returncode == 0 and (p.stdout+p.stderr).strip(), "Verification failed")
        return ns,p

    commands = timed(suite+["--list"])[1].stdout.splitlines()
    require(len(commands)==48, "Suite size")
    runs = []
    for command in commands:
        directory, invocation = command[1:].split("] ",1)
        engine, file = (py,invocation[13:]) if invocation.startswith("python -B -S ") else ([node],invocation[5:])
        runs.append((folder/directory,engine,file.split()))
    def fingerprint():
        files = [runner,root/"SameEye.html"] + [d/args[0] for d,_,args in runs]
        return checksum([source(f) for f in files])
    initial = fingerprint()
    log = dict(runner=PIN,plan=source(HERE/"Batch-plan.md"),source_digest=initial,commands=commands,
               platform=platform.system(),python=platform.python_version(),
               node=timed([node,"--version"])[1].stdout.strip(),trials=[],profile_ns=[])
    for j in ORDER:
        ns,p = timed(suite+["--jobs",str(j)])
        require(p.stdout.strip()==SUMMARY and not p.stderr, "Unexpected summary")
        log["trials"].append(dict(jobs=j,ns=ns,success=p.stdout.strip()))
        print(f"Verified {j} jobs, {ns/1e9:.4f} s",flush=True)
    if remaining() > 2*max(r["ns"] for r in log["trials"])/1e9:
        log["profile_ns"] = [timed(engine+args,d)[0] for d,engine,args in runs]
    require(initial==fingerprint() and timed(suite+["--list"])[1].stdout.splitlines()==commands,
            "Runner, commands or offline page changed")
    log["elapsed_ns"] = clock()-start
    return log


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--root",type=Path,default=HERE.parents[2])
    cli.add_argument("--record",type=Path,help="Run locally and save to a new file")
    args = cli.parse_args()
    if args.record:
        require(not args.record.exists(), "Choose a new file")
        log = record(args.root.resolve())
        verify(log)
        with args.record.open("x",encoding="utf8",newline="\n") as out:
            json.dump(dict(log,digest=checksum(log)),out,indent=2)
            out.write("\n")
    else:
        log = json.loads((HERE/"batch.json").read_text(encoding="utf8"))
        require(log.pop("digest")==checksum(log),"Timing log changed")
        verify(log)
