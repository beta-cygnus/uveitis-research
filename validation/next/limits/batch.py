"""Time the completed two-wave enumeration only. No third-party dependencies."""
import argparse,hashlib,io,csv,platform
from statistics import median
from time import perf_counter_ns as ns
from population import *
from joint import domains

SOURCE = ("population.py","joint.py","contrast.py","scales/scales.csv",
          "population.csv","batch.py","scan.cjs")


def hashes(names):
    return {f:hashlib.sha256((HERE/f).read_bytes()).hexdigest() for f in names}


def trial(workers,kernel):
    domains.cache_clear()
    points.cache_clear()
    t0=ns()
    groups=panels("0.3")
    specs=list(product((1,2),(0,4),(F("1.10"),F("1.15"),F("1.20"))))
    cases=[dict(g=float(g),px=px,w=[case(w,j,px,g) for w in DAYS]) for j,px,g in specs]
    inputs={name:dict(a=[float(a) for r,a,b in panel],b=[float(b) for r,a,b in panel])
            for name,panel in groups.items()}
    params=[json.dumps(dict(index=i,workers=workers,errors=ERRORS,cases=cases,panels=inputs)) for i in range(workers)]
    def worker(arg):
        child=subprocess.run(["node",str(HERE/kernel)],input=arg,encoding="utf8",
                             stdout=subprocess.PIPE,check=True)
        return json.loads(child.stdout)
    t1=ns()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results=list(pool.map(worker,params))
    t2=ns()
    target=(HERE/"population.csv").read_text(encoding="utf8")
    buf=io.StringIO()
    out=csv.writer(buf,lineterminator="\n")
    out.writerow(target.splitlines()[0].split(","))
    for name in groups:
        for i,(j,px,g) in enumerate(specs):
            items=[res[name][i] for res in results]
            total=sum(r["n"] for r in items)
            for k,week in enumerate(("8","12","both")):
                counts=[sum(v) for v in zip(*(r["rows"][k] for r in items))]
                out.writerow((name,j,px,f"{float(g):.2f}",week,total,*counts))
    need(buf.getvalue()==target,"Table changed")
    digest=hashlib.sha256(buf.getvalue().encode()).hexdigest()
    end=ns()
    return dict(p=workers,ns=end-t0,serial_ns=t1-t0+end-t2,sha=digest)


def measure(opt):
    trials=[]
    kernels=SOURCE+(("quick.cjs",) if opt else ())
    plan=([("quick.cjs",4),("scan.cjs",4),("scan.cjs",4),("quick.cjs",4)]*2 if opt else
          [("scan.cjs",n) for n in (1,2,3,4, 2,3,4,1, 3,4,1,2)])
    for k in sorted(set(k for k,p in plan)):
        trial(4,k)
    for k,n in plan:
        r=dict(kernel=k,**trial(n,k))
        trials.append(r)
        print(k,n,round(r["ns"]/1e9,4),flush=True)
    return dict(files=hashes(kernels),python=platform.python_version(),
                node=subprocess.check_output(["node","--version"],encoding="utf8").strip(),runs=trials)


def report(data,opt):
    need(hashes(SOURCE+(("quick.cjs",) if opt else ()))==data["files"],"Inputs changed")
    rows=data["runs"]
    need(all(row["sha"]==data["files"]["population.csv"] and 0<row["serial_ns"]<row["ns"]
             for row in rows),"Incorrect output or time")
    if opt:
        need([r["kernel"] for r in rows]==["quick.cjs","scan.cjs","scan.cjs","quick.cjs"]*2,"Order")
        need(all(r["p"]==4 for r in rows),"Workers")
        a,b=[median(r["ns"] for r in rows if r["kernel"]==k)/1e9 for k in ("scan.cjs","quick.cjs")]
        print("4 workers, original, revised, ratio, saved",a,b,a/b,1-b/a)
        return
    need([r["p"] for r in rows]==[1,2,3,4,2,3,4,1,3,4,1,2],"Trial order")
    times={n:[r["ns"]/1e9 for r in rows if r["p"]==n] for n in range(1,5)}
    m={k:median(v) for k,v in times.items()}
    s=median(r["serial_ns"] for r in rows if r["p"]==1)/1e9/m[1]
    for n,t in m.items():
        print(n,"seconds",min(times[n]),t,max(times[n]),"ideal",1/(s+(1-s)/n),"actual",m[1]/t,"eff",m[1]/t/n)
    eff=2*m[2]/m[1]-1
    pred=m[1]*(eff+(1-eff)/4)
    print("s",s,"f2",eff,"prediction",pred,"relative error",abs(pred-m[4])/m[4],
          "use",min(n for n in m if m[n]<=min(m.values())*1.05))


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--measure",action="store_true")
    ap.add_argument("--compare",action="store_true")
    a=ap.parse_args()
    file=HERE/("compare.json" if a.compare else "batch.json")
    data=measure(a.compare) if a.measure else json.loads(file.read_text(encoding="utf8"))
    report(data,a.compare)
    if a.measure:print(json.dumps(data))
