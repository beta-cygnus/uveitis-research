"""Time the 75-command frozen release replay or check a stored timing record."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
import platform
import re
from statistics import median
import subprocess
import sys
from time import perf_counter_ns
import check_all

HERE=Path(__file__).resolve().parent
ORDER=(1,4,0,2,3, 0,3,4,1,2, 2,1,3,0,4)
KEYS=('replay.py','check_all.py','measure_release.py','ReleaseTimingPlan.md')


def need(value,msg):
    if not value:
        raise RuntimeError(msg)


def digest():
    return {s:sha256((HERE/s).read_text(encoding='utf8').encode()).hexdigest() for s in KEYS}


def measure(sha):
    need(re.fullmatch('[0-9a-f]{40}',sha),'Supply the commit being measured')
    out=dict(commit=sha,files=digest(),python=platform.python_version(),
             node=subprocess.check_output(['node','--version'],text=True).strip(),
             names=check_all.roster(True),runs=[])
    print('Warm-up and 15 runs. Progress goes to stderr.',file=sys.stderr,flush=True)
    for i,condition in enumerate((4,)+ORDER):
        command=[sys.executable,'-B','-S','check_all.py','--browser','--json',
                 '--workers',str(condition or 4)]
        if not condition:
            command.append('--appended')
        tic=perf_counter_ns()
        raw=subprocess.check_output(command,cwd=HERE,timeout=600)
        wall=perf_counter_ns()-tic
        x=json.loads(raw)
        need(x['passed']==75 and x['browser'] and x['workers']==(condition or 4),'Run identity')
        need([k for k,t in x['commands']]==check_all.roster(True,not condition),'Order')
        print(i,condition or 'A',round(wall/1e9,3),'s',file=sys.stderr,flush=True)
        if i:
            times=[round(dict(x['commands'])[k]*1e9) for k in out['names']]
            out['runs'].append(dict(condition=condition,wall_ns=wall,
                                    driver_ns=round(x['seconds']*1e9),times_ns=times))
    return out


def report(data):
    need(re.fullmatch('[0-9a-f]{40}',data['commit']) and data['files']==digest(),'Version')
    names=data['names']
    need(names==check_all.roster(True) and len(set(names))==len(names)==75,'Roster')
    need(sorted(names)==sorted(check_all.roster(True,True)),'Comparison work')
    need(tuple(r['condition'] for r in data['runs'])==ORDER,'Rounds')
    series={n:[] for n in range(5)}
    for r in data['runs']:
        n=r['condition']
        t=r['times_ns']
        need(len(t)==75 and min(t)>0 and max(t)<=r['driver_ns']<=r['wall_ns'],'Timing')
        need(sum(t)<=(n or 4)*r['driver_ns'],'Slot limit')
        series[n].append(r['wall_ns']/1e9)
    med={n:median(times) for n,times in series.items()}
    f=2*med[2]/med[1]-1
    print("slot min median max speedup efficiency predicted error_percent")
    for n in [1,2,3,4,0]:
        p=n or 4
        target=med[1]*(f+(1-f)/p)
        print(n or 'A',*(round(x,6) for x in (min(series[n]),med[n],max(series[n]),
              med[1]/med[n],med[1]/med[n]/p,target,100*(target/med[n]-1))))
    print("Amdahl estimate",round(f,6))
    print("Relative time saved, percent",round(100*(1-med[4]/med[0]),4))
    print("Paired rounds, percent",*[round(100*(1-a/b),4) for a,b in zip(series[4],series[0])])
    print("Smallest within 5 percent",min(i for i in range(1,5)
          if med[i]<=1.05*min(med[j] for j in range(1,5))))
    for slot in (1,4,0):
        rows=[r for r in data['runs'] if r['condition']==slot]
        work=median(sum(r['times_ns']) for r in rows)/1e9
        longest=median(max(r['times_ns']) for r in rows)/1e9
        use=median(sum(r['times_ns'])/((slot or 4)*r['driver_ns']) for r in rows)
        print(slot or 'A',"aggregate, longest, occupied fraction",round(work,4),round(longest,4),round(use,4))
    print("PASS 15 runs, 1125 command observations")


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--measure',metavar='COMMIT',help='Run the suite and emit observations as JSON.')
    parser.add_argument('--record',type=Path,default=HERE/'release_times.json')
    args=parser.parse_args()
    if args.measure:
        print(json.dumps(measure(args.measure),separators=(',',':')))
    else:
        report(json.loads(args.record.read_text(encoding='utf-8-sig')))
