"""Optional constructive search with HiGHS. Replay needs only solve.py.

Tested with Python 3.12, numpy, highspy 1.12.0. Use --out NEW.csv.
Only positive solutions are used. They must pass verify.py exactly.
"""
from argparse import ArgumentParser
from pathlib import Path
import csv
import highspy as h
from solve import (ROOT, PANEL, WEEKS, as_csv, measurements, grid, prune, atoms, readings, boxes)
from verify import verify, HEADER

def reduce(ds,ts):
    # Pareto maximal ratio neighborhoods suffice to find an assignment.
    masks=[]
    rows=[v for d in ds for v in d.values()]
    for t in range(len(ts)):
        mask=sum(1<<j for j,v in enumerate(rows) if v>>t&1)
        if any((x&mask)==mask for _,x in masks):
            continue
        masks=[(i,x) for i,x in masks if (x&mask)!=x]+[(t,mask)]
    return [i for i,m in masks if m]


def lp_solver():
    s=h.Highs()
    s.setOptionValue("output_flag",False)
    s.setOptionValue("threads",1)
    s.setOptionValue("random_seed",19)
    s.setOptionValue("time_limit",4.0)
    return s


def rowadd(s,rowdata):
    lo=[];hi=[];starts=[0];index=[];val=[]
    for lower,coeff,higher in rowdata:
        lo.append(lower);hi.append(higher)
        for j,v in coeff:
            index.append(j);val.append(v)
        starts.append(len(index))
    assert s.addRows(len(lo),lo,hi,len(index),starts,index,val)==h.HighsStatus.kOk



def assignment(ds,ts,idx):
    solver=lp_solver()
    rows=[[] for _ in range(60+len(idx)*2)]
    columns=[]
    for w,d in enumerate(ds):
        for (a,b),m in d.items():
            for q,t in enumerate(idx):
                if not m>>t&1:continue
                j=len(columns)
                columns.append((w,a,b,t))
                rows[20*w+a].append((j,1))
                rows[20*w+10+b].append((j,1))
                if w<2: rows[60+2*q+w].append((j,1))
                else:
                    rows[60+2*q].append((j,-1))
                    rows[60+2*q+1].append((j,-1))
    n=len(columns)
    solver.addVars(n,[0.]*n,[1.]*n)
    rowadd(solver,[(1 if j<60 else 0,v,1 if j<60 else 0) for j,v in enumerate(rows)])
    solver.changeColsIntegrality(n, list(range(n)), [h.HighsVarType.kInteger]*n)
    solver.run()
    if solver.getModelStatus()!=h.HighsModelStatus.kOptimal:
        return str(solver.getModelStatus())
    pairs={}
    for (w,a,b,t),v in zip(columns,solver.getSolution().col_value):
        if v>.5:
            pairs.setdefault(t,[[],[],[]])[w].append((a,b))
    sol=[(str(ts[t]),list(trip)) for t,byweek in pairs.items() for trip in zip(*byweek,strict=True)]
    assert len(sol)==10
    return sol




def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    path=parser.parse_args().out
    if path.exists():
        raise ValueError("Use a new output file")
    _,needed=grid()
    rows=[]
    source=measurements(ROOT)
    for *key,c,u in needed:
        unit,xy=boxes(key,source)
        higher=key[-1]=='higher'
        ts,net=atoms(readings(xy,c*unit,u*unit,higher),higher)
        ds=prune(net)
        idx=reduce(ds,ts)
        sol=assignment(ds,ts,idx)
        if isinstance(sol,str):
            raise RuntimeError((key,c,u,sol))
        for tr,(t,trip) in enumerate(sol,1):
            for week,(a,b) in zip(WEEKS,trip,strict=True):
                rows.append((*key,c,u,tr,week,a+1,b+1,t))
    text=as_csv(PANEL+",trajectory,week,a,b,t",rows)
    n=verify(csv.DictReader(text.splitlines()),source)
    assert n==len(needed)
    with path.open('x',encoding='ascii',newline='') as stream:
        stream.write(text)
    print("PASS",n,"independently verified assignments")


if __name__=="__main__":
    main()
