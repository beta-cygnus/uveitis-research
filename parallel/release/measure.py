"""Time the unmodified, trusted public ZIP. Run with -B -S, no optimization."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from time import perf_counter_ns

HERE = Path(__file__).resolve().parent
PIN = "d3ad9768fef909c55035add9fa708bc537fc41c7f7e0b4089940f34c0a597026"
PLAN = [(0,4)] + [(i,int(n)) for i,row in enumerate(("1243","2314","3421","4132"),1) for n in row]


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def stamp(path):
    return sha256(path.read_bytes()).hexdigest()


def utc():
    return datetime.now(timezone.utc).isoformat()


def validate(root):
    manifest = root/"SHA256SUMS.txt"
    require(stamp(manifest)==PIN, "Expected the 557-file release manifest")
    names = set()
    for line in manifest.read_text(encoding="utf8").splitlines():
        digest, name = line.split("  ",1)
        p = root/name
        require(name not in names and p.resolve().is_relative_to(root) and not p.is_symlink()
                and stamp(p)==digest,"Unexpected or changed archive file")
        names.add(name)
    files = {f.relative_to(root).as_posix() for f in root.rglob("*") if f.is_file()}
    require(len(names)==557 and names|{"SHA256SUMS.txt"}==files,"Changed file inventory")


def environment(root):
    sys.path.insert(0,str(root))
    try:
        import verify
    finally:
        sys.path.pop(0)
    sys.path.insert(0,str(root/"parallel"/"schedule"))
    try:
        import schedule
    finally:
        sys.path.pop(0)
    require(Path(verify.__file__).resolve()==root/"verify.py" and
            Path(schedule.__file__).resolve()==root/"parallel"/"schedule"/"schedule.py","Wrong imports")
    _, info = schedule.inventory(root)
    runtime = schedule.versions(shutil.which("node"),root,verify,info)
    require(runtime["python"]=="3.12.14" and runtime["system"]=="Windows" and
            runtime["node"]=="24.15.0" and runtime["playwright"]=="1.62.1" and
            runtime["chromium"]=="159.0.8154.113","Unexpected versions for this replication")
    return verify.environment(),runtime,[x[0] for x in info["commands"]]


def run(root, dest):
    require(not dest.exists() and not dest.is_relative_to(root),"Use a fresh external log")
    validate(root)
    env,runtime,expected = environment(root)
    require(len(expected)==len(set(expected))==166,"Unexpected commands")
    data = dict(format="shipping-1",plan_sha256=stamp(HERE/"Plan.md"),runner_sha256=stamp(Path(__file__)),
                manifest_sha256=PIN,runtime=runtime,start=utc(),runs=[])
    def save():
        dest.write_text(json.dumps(data,indent=2)+"\n",encoding="utf8",newline="\n")

    dest.touch(exist_ok=False)
    save()
    for block,n in PLAN:
        cmd = [sys.executable,"-B","-S","verify.py","--browser","--jobs",str(n)]
        start = perf_counter_ns()
        job = subprocess.run(cmd,cwd=root,env=env,stdin=subprocess.DEVNULL,capture_output=True)
        duration = perf_counter_ns()-start
        output = job.stdout.replace(b"\r\n",b"\n")
        lines = output.decode("utf8").splitlines()
        result = dict(block=block,workers=n,elapsed_ns=duration,output_sha256=sha256(output).hexdigest())
        data["runs"].append(result)
        save()
        require(job.returncode==0 and not job.stderr and len(lines)==167,"Verifier failure")
        tests=0
        for line,name in zip(lines[:-1],expected,strict=True):
            match = re.fullmatch(r"PASS "+re.escape(name)+r"(?: \(([0-9]+) unit tests\))?",line)
            require(match,"Unexpected command result")
            tests+=int(match[1] or 0)
        require(lines[-1]=="166/166 commands passed, 256 unit tests, 0 failures." and tests==256,
                "Unexpected aggregate result")
        require(result["output_sha256"]==data["runs"][0]["output_sha256"],"Changed normalized result")
        result.update(commands=len(expected),tests=tests)
        save()
        print(block,n,duration/1e9,flush=True)
    data["end"]=utc()
    validate(root)
    require(runtime==environment(root)[1] and stamp(HERE/"Plan.md")==data["plan_sha256"]
            and stamp(Path(__file__))==data["runner_sha256"],"Inputs changed")
    data["digest"]=sha256(json.dumps(data,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    save()


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("extracted",type=Path,help="Trusted uveitis-research directory in the full release ZIP")
    parser.add_argument("new_log",type=Path)
    args=parser.parse_args()
    require(sys.dont_write_bytecode and sys.flags.no_site and not sys.flags.optimize,"Use -B -S without -O")
    run(args.extracted.resolve(),args.new_log.resolve())
