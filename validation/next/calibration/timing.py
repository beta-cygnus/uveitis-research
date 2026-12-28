"""Optional 1-4 worker grid replay and a checked, paired timing comparison."""
from argparse import ArgumentParser
from concurrent.futures import ProcessPoolExecutor
from contextlib import nullcontext
import csv
from hashlib import sha256
import json
from multiprocessing import get_context
from pathlib import Path
from statistics import median
from time import perf_counter_ns as clock

from solve import HERE, ROOT, GROUPS, PANEL, measurements, compute, as_csv
from verify import HEADER, verify, require

ORDERS = ((1,2,4,3),(2,3,1,4),(3,4,2,1),(4,1,3,2))
COLUMNS = "block,condition,workers,elapsed_ns,serial_ns,grid_sha256"
PRED = HERE/"forecast.json"
TRIAL = HERE/"times.csv"


def groups():
    data = measurements(ROOT)
    split = {k: [] for k in GROUPS}
    with (HERE/"certificates.csv").open(encoding="ascii", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        require(reader.fieldnames == HEADER, "certificate header")
        for r in reader:
            key = r["series"], int(r["reading"]), int(r["pixels"]), int(r["sign"]), r["order"]
            split[key].append(r)
    return [(key,data,split[key]) for key in GROUPS]


def one(job):
    key,data,records = job
    rows,need = compute(key,data)
    seen = {(*key,int(r["C"]),int(r["U"])) for r in records}
    require(seen == set(need), "missing or extra witnesses")
    n = verify(records,data)
    require(n == len(need), "witness count")
    return rows,n


def pool_for(p):
    return nullcontext(None) if p == 1 else ProcessPoolExecutor(p, mp_context=get_context("spawn"))


def run(p,existing=None):
    start = clock()
    jobs = groups()
    launch = clock()
    with (pool_for(p) if existing is None else nullcontext(existing)) as pool:
        use = map if pool is None else pool.map
        output = list(use(one,jobs))
    end = clock()
    rows = [row for lines,n in output for row in lines]
    require(len(rows)==448 and sum(n for _,n in output)==78, "incomplete replay")
    header = PANEL.rsplit(",",1)[0]+",visit_min_U,joint_min_U,last_failed_U,exclusion"
    content = as_csv(header,rows)
    require(content == (HERE/"grid.csv").read_text(encoding="ascii"), "grid differs")
    digest = sha256(content.encode("ascii")).hexdigest()
    stop = clock()
    return stop-start,launch-start+stop-end,digest


def fraction(records):
    return median(t[1]/t[0] for t in records)


def estimate(s):
    return [1/(s+(1-s)/p) for p in range(1,5)]


def freeze(directory):
    values = [run(1) for _ in range(5)]
    s = fraction(values)
    result = dict(calibration=values,s=s,ideal=estimate(s))
    with (directory/PRED.name).open("x",encoding="ascii",newline="\n") as f:
        f.write(json.dumps(result,indent=2)+"\n")
    print(f"Five passes, s={s:.8f}, ideal",*result["ideal"])


def sequence():
    for i,order in enumerate(ORDERS,1):
        for kind in (("fresh","reused") if i%2 else ("reused","fresh")):
            for p in order:
                yield i,kind,p


def read_plan(folder,expected):
    plan = json.loads((folder/PRED.name).read_text(encoding="ascii"))
    cal = plan["calibration"]
    require(len(cal)==5 and all(t>serial>0 and d==expected for t,serial,d in cal), "calibration")
    s = fraction(cal)
    require(s==plan["s"] and estimate(s)==plan["ideal"],"prediction mismatch")
    return s


def trials(directory):
    digest = sha256((HERE/"grid.csv").read_text(encoding="ascii").encode("ascii")).hexdigest()
    read_plan(directory,digest)
    with (directory/TRIAL.name).open("x",encoding="ascii",newline="") as f:
        out = csv.writer(f,lineterminator="\n")
        out.writerow(COLUMNS.split(","))
        for block,kind,p in sequence():
            if kind == "fresh":
                elapsed = run(p)
            else:
                with pool_for(p) as pool:
                    run(p,pool)
                    elapsed = run(p,pool)
            require(elapsed[-1]==digest,"result mismatch")
            out.writerow((block,kind,p,*elapsed))
            f.flush()
            print(block,kind,p,round(elapsed[0]/1e6,2),flush=True)


def summary(directory):
    digest = run(1)[-1]
    s = read_plan(directory,digest)
    with (directory/TRIAL.name).open(encoding="ascii",newline="") as f:
        rd = csv.reader(f,strict=True)
        require(next(rd)==COLUMNS.split(","),"trial header")
        rows = list(rd)
    times = {(k,p):[] for _,k,p in sequence()}
    for (b,k,p),row in zip(sequence(),rows,strict=True):
        i,kind,workers,elapsed,serial,got = row
        require((int(i),kind,int(workers))==(b,k,p) and got==digest,"trial order or result")
        require(int(elapsed)>int(serial)>0,"duration")
        times[k,p].append(int(elapsed)/1e6)
    print(f"PASS 5 calibration + {len(rows)} timed, s={s:.8f}, SHA-256 {digest}")
    for kind in ("fresh","reused"):
        base = times[kind,1]
        for p,ideal in enumerate(estimate(s),1):
            t = times[kind,p]
            ratios = [x/y for x,y in zip(base,t,strict=True)]
            print(f"{kind} {p} ideal {ideal:.4f} median {median(t):.2f} ms "
                  f"speed {median(base)/median(t):.4f} paired {min(ratios):.3f}-{max(ratios):.3f}")


def main():
    arg = ArgumentParser(description=__doc__)
    action = arg.add_mutually_exclusive_group()
    action.add_argument("--jobs",type=int,choices=range(1,5))
    action.add_argument("--calibrate",action="store_true")
    action.add_argument("--compare",action="store_true")
    arg.add_argument("--directory",type=Path,default=HERE)
    a = arg.parse_args()
    if a.jobs:
        ns,_,digest = run(a.jobs)
        print(f"PASS {a.jobs} worker(s), {ns/1e6:.1f} ms, SHA-256 {digest}")
    elif a.calibrate:
        freeze(a.directory)
    elif a.compare:
        trials(a.directory)
        summary(a.directory)
    else:
        summary(a.directory)


if __name__=="__main__":
    main()
