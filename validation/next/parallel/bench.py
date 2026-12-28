"""Time the identical independent exact calculation, with and without pool startup."""
import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as F
from hashlib import sha256
from statistics import median
from time import perf_counter_ns
import multiprocessing as mp
from pathlib import Path
import io
import json
import platform
import sys

HERE=Path(__file__).resolve().parent
SMOOTH=HERE.parent/'pig'/'smooth'
sys.path.insert(0,str(SMOOTH))
import exact

POOL=(1,2,3,4)


def solve(job):
    animal,curve,s=job
    return {(animal,s,g,p):spans for p in exact.PCTS
            for g,spans in exact.unions(curve,int(2*F(s)),int(p))}


def digest(output):
    def end(x):
        return (str(x.r),x.d)
    samples=[(key,[(end(x),end(y)) for x,y in vals]) for key,vals in sorted(output.items())]
    return sha256(json.dumps(samples,separators=(',',':')).encode('ascii')).hexdigest()


def pool(n):
    return ProcessPoolExecutor(max_workers=n,mp_context=mp.get_context('spawn'))


def once(p,session=None):
    start=perf_counter_ns()
    jobs=[(a,c,s) for a,c in exact.eligible(SMOOTH.parent) for s in exact.SLOPES]
    if len(jobs)!=55:
        raise ValueError('record count')
    ready=perf_counter_ns()
    if p==1:
        chunks=list(map(solve,jobs))
    elif session is not None:
        chunks=list(session.map(solve,jobs,chunksize=1))
    else:
        with pool(p) as ex:
            chunks=list(ex.map(solve,jobs,chunksize=1))
    end=perf_counter_ns()
    out={k:v for row in chunks for k,v in row.items()}
    if len(out)!=660:
        raise ValueError('result count')
    exact.nested(out)
    exact.compare(out,SMOOTH/'ranges.csv')
    token=digest(out)
    stop=perf_counter_ns()
    return {'pre_ns':ready-start,'solve_ns':end-ready,'post_ns':stop-end,
            'total_ns':stop-start,'exact_sha256':token}


def make_plan():
    runs=[once(1) for _ in range(5)]
    s=median((r['pre_ns']+r['post_ns'])/r['total_ns'] for r in runs)
    if len({r['exact_sha256'] for r in runs})!=1:
        raise ValueError('unstable calibration')
    return dict(python=platform.python_version(),system=platform.system(),
                serial_fraction=s,ideal={str(p):1/(s+(1-s)/p) for p in POOL},serial=runs)


def sample(plan):
    reference=plan['serial'][0]['exact_sha256']
    rows=[]
    for mode in ('fresh','reused'):
        held={}
        try:
            if mode=='reused':
                for n in POOL[1:]:
                    held[n]=pool(n)
                    if once(n,held[n])['exact_sha256']!=reference:
                        raise ValueError('warmup')
            for k in range(4):
                for place,n in enumerate(POOL[k:]+POOL[:k],1):
                    r=once(n,held.get(n))
                    if r['exact_sha256']!=reference:
                        raise ValueError('worker changed result')
                    rows.append(dict(mode=mode,round=k+1,position=place,workers=n,**r))
        finally:
            for p in held.values():
                p.shutdown()
    return rows


def summarize(plan,rows):
    s=median((r['pre_ns']+r['post_ns'])/r['total_ns'] for r in plan['serial'])
    if abs(s-plan['serial_fraction'])>1e-12:
        raise ValueError('serial fraction')
    checks={r['exact_sha256'] for r in rows+plan['serial']}
    if len(checks)!=1 or len(rows)!=32 or len(plan['serial'])!=5:
        raise ValueError('timing ledger')
    for r in rows+plan['serial']:
        if r['total_ns']!=r['pre_ns']+r['solve_ns']+r['post_ns'] or min(
                r[k] for k in ('pre_ns','solve_ns','post_ns'))<=0:
            raise ValueError('timing components')
    if once(1)['exact_sha256']!=checks.pop():
        raise ValueError('workload changed')
    for mode in ('fresh','reused'):
        times={}
        for n in POOL:
            key=[r for r in rows if (r['mode'],r['workers'])==(mode,n)]
            if sorted(r['position'] for r in key)!=list(POOL) or sorted(
                    r['round'] for r in key)!=list(POOL):
                raise ValueError('unbalanced timing')
            for r in key:
                if n!=1+(r['round']+r['position']-2)%4:
                    raise ValueError('worker order')
            t=[r['total_ns']/1e6 for r in sorted(key,key=lambda a:a['round'])]
            times[n]=t
            ideal=1/(s+(1-s)/n)
            if abs(ideal-plan['ideal'][str(n)])>1e-12:
                raise ValueError('predictions')
            ratios=[a/b for a,b in zip(times[1],t)]
            print('%s p=%d %.2f ms [%.2f, %.2f], %.3fx vs %.3fx, round range %.3f-%.3f'%
                  (mode,n,median(t),min(t),max(t),median(times[1])/median(t),ideal,min(ratios),max(ratios)))
    print('PASS 37 recorded passes and one live check, 660 cases each')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--run-into',type=Path,help='nonexisting directory for fresh timing')
    arg=parser.parse_args()
    if arg.run_into:
        path=arg.run_into
        path.mkdir(parents=True,exist_ok=False)
        plan=make_plan()
        (path/'prediction.json').write_text(json.dumps(plan,indent=2)+'\n',encoding='ascii',newline='\n')
        print('Prediction fixed',plan['serial_fraction'],plan['ideal'],flush=True)
        rows=sample(plan)
        with (path/'runs.csv').open('w',encoding='ascii',newline='') as f:
            w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
    else:
        plan=json.loads((HERE/'prediction.json').read_text(encoding='ascii'))
        with (HERE/'runs.csv').open(encoding='ascii',newline='') as f:
            rows=[{k:v if k in ('mode','exact_sha256') else int(v)
                   for k,v in r.items()} for r in csv.DictReader(f)]
    summarize(plan,rows)
