"""Benchmark a frozen 56-command numerical queue on one local machine."""
from hashlib import sha256
from pathlib import Path
from statistics import median
from time import perf_counter_ns
import argparse
import json
import platform
import re
import subprocess
import sys
import replay

HERE=Path(__file__).resolve().parent
ORDER=(1,4,0,2,3, 0,4,3,1,2, 2,1,3,4,0)  # 0 is the staged four-worker comparison


def need(ok,msg):
    if not ok:raise ValueError(msg)


def roster(n):
    commands=replay.queue(True)
    if not n:commands=[j.replace("--workers 1","--workers 4") for j in commands]
    return sorted(commands)


def digest():
    return sha256((HERE/'replay.py').read_bytes()).hexdigest()


def measure(commit):
    need(re.fullmatch('[0-9a-f]{40}',commit),'Expected the archived commit')
    results=dict(commit=commit,runner=digest(),python=platform.python_version(),
                 node=subprocess.check_output(['node','--version'],text=True).strip(),runs=[])
    for i,n in enumerate((4,)+ORDER):
        cmd=[sys.executable,'-B','-S','replay.py','--workers',str(n or 4),'--full','--json']
        if not n:cmd.append('--staged')
        t=perf_counter_ns()
        raw=subprocess.check_output(cmd,cwd=HERE)
        dt=perf_counter_ns()-t
        obs=json.loads(raw)
        print('queue',i,n or 'staged',round(dt/1e9,3),'seconds',file=sys.stderr,flush=True)
        if i:results["runs"].append(dict(wall_ns=dt,**obs))
    return results


def verify(d):
    need(re.fullmatch('[a-f0-9]{40}',d['commit']),'Commit')
    need(len(d['runs'])==len(ORDER) and digest()==d['runner'],'Queue identity')
    ms={i:[] for i in range(5)}
    longs=[];work=[];busy=[]
    for n,r in zip(ORDER,d['runs']):
        p=n or 4
        need(r['workers']==p and r['staged']==(n==0),'Order')
        need(0<r['ns']<=r['wall_ns'],'Timing')
        need(sorted(k for k,a,b in r['jobs'])==roster(n) and len(r['jobs'])==56,'Jobs')
        delta=[];dur=[]
        for k,a,b in r['jobs']:
            need(0<=a<b<=r['ns'],'Clock')
            cost=p if not n and '--workers 4' in k else 1
            delta += [(a,cost),(b,-cost)]
            dur.append(b-a)
        peak=used=0
        for _,v in sorted(delta):
            used+=v
            peak=max(peak,used)
        need(used==0 and peak==p,'Concurrency')
        ms[n].append(r['wall_ns']/1e9)
        if n==1:
            work.append(sum(dur)/1e9);longs.append(max(dur)/1e9)
        if n==4:busy.append(sum(dur)/(4*r['wall_ns']))
    t={i:median(ms[i]) for i in ms}
    f=2*t[2]/t[1]-1
    for p in range(1,5):
        pred=t[1]*(f+(1-f)/p)
        print(p,'min median max speed efficiency prediction error',
              *(round(x,6) for x in (min(ms[p]),t[p],max(ms[p]),t[1]/t[p],t[1]/(t[p]*p),
                                      pred,abs(pred-t[p])/t[p])))
    print('Amdahl effective fraction',f,'staged',ms[0],t[0],'reduction',1-t[4]/t[0])
    print('one-worker job time',median(work),'longest',median(longs),
          'four-slot utilization',median(busy))
    print('smallest within 5 percent',min(p for p in range(1,5) if t[p]<=1.05*min(t[i] for i in range(1,5))))
    print('PASS 15 measurements of 56 checks. These timings cover local software only.')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--measure',metavar='COMMIT')
    ap.add_argument('--report',type=Path,default=HERE/'queue.json')
    args=ap.parse_args()
    if args.measure:
        result=measure(args.measure)
        print(json.dumps(result,separators=(',',':')))
    else:
        verify(json.loads(args.report.read_text(encoding='utf-8-sig')))
