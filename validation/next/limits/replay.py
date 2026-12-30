"""Check the published wave analysis offline in a full repository copy, without writing files."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import os
import subprocess
import sys
import time
from shutil import which

HERE=Path(__file__).resolve().parent
GROUPS="""popreview/count.py differential/check.py alloccheck/check.py reference.py
distances/distances.py alloc.py jointcheck/check_joint.py joint.py bounds.py
profilecheck/compare.py mixing/support.py popreview/proof.py popreview/equal.py
profilecheck/oracle.py test-profiles.cjs handoff/check.py mixingproof/mix.py
mixedwitness/dots.py mixedwitness/witness.py
drift/drift.py drift/caps.py fit/positions.py clinic/ou.py verify/means.py
shayan/representative.py markers/markers.py evidence/curves.py scales/scales.py
pig/mobility.py comparable/scale.py repeat/size.py contrast.py sign/signed.py
testdata/generate.py test-core.cjs build.py clockwork.py schedule.py draw.py
speedreview/check.py recheck/screen.py recheck/ratings.py recheck/control.py
recheck/display.py recheck/assignment.py recheck/confirm.py recheck/standalone.py
intraday/repeat.py intraday/trough.py intraday/bird.py"""


def job(args):
    task,*opts=args.split()
    file=HERE/task
    cmd=([sys.executable,"-B","-S"] if file.suffix==".py" else ["node"])+[file.name]+opts
    tic=time.perf_counter()
    out=subprocess.run(cmd,cwd=file.parent,capture_output=True,timeout=300,
                       encoding="utf8",errors="replace",env=dict(os.environ,
                       PYTHONUTF8="1",PYTHONDONTWRITEBYTECODE="1",OMP_NUM_THREADS="1",
                       OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1"))
    if out.returncode:
        raise RuntimeError(args+" failed\n"+out.stdout[-1500:]+"\n"+out.stderr[-2000:])
    return args,time.perf_counter()-tic


def queue(full,browser=False):
    # Independent commands each get one computation slot. Order the large
    # jobs first so other slots can process short checks as soon as they finish.
    checks=["population.py --workers 1","population.py --lower --workers 1"] if full else []
    checks+=["fast.py --workers 1"]+GROUPS.split()+["batch.py","batch.py --compare","fast.py --report"]
    if browser:checks.insert(4,"browser.cjs")
    if len(set(checks))!=len(checks):
        raise ValueError('Duplicate check')
    return checks


def execute(count,full=False,browser=False,staged=False):
    start=time.perf_counter_ns()
    checks=queue(full,browser)
    heavy=[a for a in checks if "--workers 1" in a]
    if staged:checks=[a for a in checks if a not in heavy]
    def timed(key):
        t0=time.perf_counter_ns()-start
        job(key)
        return key,t0,time.perf_counter_ns()-start
    prep=time.perf_counter_ns()-start
    with ThreadPoolExecutor(max_workers=count) as pool:
        results=list(pool.map(timed,checks))
    if staged:
        for task in heavy:
            results.append(timed(task.replace("--workers 1","--workers "+str(count))))
    t1=time.perf_counter_ns()-start
    if len(results)!=len(queue(full,browser)):
        raise ValueError("Missing check")
    return dict(workers=count,staged=staged,ns=time.perf_counter_ns()-start,
                setup_check_ns=prep+time.perf_counter_ns()-start-t1,jobs=results)


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--workers',type=int,choices=(1,2,3,4),default=4)
    parser.add_argument('--full',action='store_true',help='Replay both original population scans too.')
    parser.add_argument('--browser',action='store_true',help='Also use Playwright and local Chromium.')
    parser.add_argument('--verbose',action='store_true')
    parser.add_argument('--staged',action='store_true',help='Compare the earlier separate-worker-pool schedule.')
    parser.add_argument('--json',action='store_true',help='Write the elapsed times to standard output.')
    args=parser.parse_args()
    if not which("node"):
        parser.error('Node is required on PATH')
    data=execute(args.workers,args.full,args.browser,args.staged)
    if args.json:
        print(json.dumps(data))
        return
    results=[(key,(end-begin)/1e9) for key,begin,end in data['jobs']]
    if args.verbose:
        for key,dt in sorted(results,key=lambda r:-r[1]):
            print(f'{dt:>7.3f}  {key}')
    print("PASS",len(results),"commands,",args.workers,"worker slots,",
          f"{data['ns']/1e9:.3f} s","(includes original scans)" if args.full else "")
    print("No remote source verification. Inherited suites are separate.")


if __name__=="__main__":
    main()
