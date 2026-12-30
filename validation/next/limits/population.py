"""Common-gain/offset constraints on the two waves for every control split."""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from math import comb
from pathlib import Path
import argparse,json,subprocess

from joint import F,HERE,clip,domains,fit,points,need,read,save
DAYS = (8,12)
ERRORS = [0,5,15,20,40]
NONE = 1e15


def panels(level):
    data = defaultdict(list)
    for r in read(HERE/"scales/scales.csv"):
        if r["log_level"]==level and r["reused"]=="0":
            need(r["n_complete_eyes"]=="2","Incomplete")
            data[r["panel"]].append((int(r["rank"]),F(r["a_uv"]),F(r["b_uv"])))
    need(sorted(map(len,data.values()))==[12,16,16,16],"Panel sizes")
    return {name:sorted(xs) for name,xs in data.items()}


def case(w,j,px,g):
    h=F(1,2)
    start=[(h,h/g),(1/(1+g*g),g/(1+g*g)),(h,g*h),(g*g/(1+g*g),g/(1+g*g))]
    out={"bands":[]}
    for target in ("a","b"):
        xy=points(w,j,px,True,target)
        out[target]=[float(min(v/g-g*r for r,v in xy)),float(max(v*g-r/g for r,v in xy))]
        for r,v in xy:
            need(min(r,v)> (-50 if target=="a" else -120),"Insufficient amplitude margin")
    if not px:
        out["nom"]=[float(x) for target in ("peak","b") for x in points(w,j,px,True,target)[0]]
    else:
        for lo,hi,ext in domains(w,j,px):
            poly=clip(clip(start,(1,0,-lo)),(-1,0,hi))
            if not poly:
                continue
            vertices=[]
            for t,z in poly:
                vertices.extend([z+t-1,t-z])
                vertices.extend(t*v-(1-t)*r for limits in ext for r,v in limits)
            out["bands"].append(list(map(float,vertices)))
    return out


def masks(panel,pair):
    need(pair[0]&pair[1]==0,"Shared mouse")
    base=[]
    for mask in pair:
        rows=[r for k,r in enumerate(panel) if (mask>>k)&1]
        need(len(rows)==5,"Allocation size")
        base.append(tuple(sum(r[i] for r in rows)/5 for i in (1,2)))
    return tuple(base)


def check_pair(panel,ids,j,px,g):
    b=masks(panel,ids)
    pair=[fit(w,j,px,g,b) for w in DAYS]
    return [abs(x[0][2]) if x else None for x in pair]


def run(workers,level):
    groups=panels(level)
    specs=list(product((1,2),(0,4),(F("1.10"),F("1.15"),F("1.20"))))
    jobs=[dict(g=float(g),px=px,w=[case(w,j,px,g) for w in DAYS]) for j,px,g in specs]
    inputs={name:dict(a=[float(a) for r,a,b in panel],b=[float(b) for r,a,b in panel])
            for name,panel in groups.items()}
    def worker(i):
        params=dict(index=i,workers=workers,errors=ERRORS,cases=jobs,panels=inputs)
        child=subprocess.run(["node",str(HERE/"scan.cjs")],input=json.dumps(params),encoding="utf8",
                             stdout=subprocess.PIPE,check=True)
        return json.loads(child.stdout)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results=list(pool.map(worker,range(workers)))
    prior={(r["panel"],F(r["G"])):r for r in read(HERE/"allocations.csv")
           if r["log_level"]==level and r["wave"]=="peak" and r["px"]=="4"
           and r["net_U"]=="0" and r["per_date_E"]=="0"}
    header=("panel","reading","px","G","week","allocations","peak_only",
            "a_b_separate","all_separate",*("joint_"+str(u) for u in ERRORS))
    rows=[header]
    examples=[("panel","reading","px","G","R_ranks","V_ranks","week8_U","week12_U","both_U")]
    minedge=NONE
    ncheck=0
    for name,pan in groups.items():
        for i,(j,px,g) in enumerate(specs):
            items=[res[name][i] for res in results]
            total=sum(r["n"] for r in items)
            need(total==comb(len(pan),5)*comb(len(pan)-5,5),"Denominator")
            label=(name,j,px,f"{float(g):.2f}")
            for k,week in enumerate(("8","12","both")):
                counts=[sum(v) for v in zip(*(r["rows"][k] for r in items))]
                need(counts[2]<=min(counts[0:2]) and counts[3]<=counts[2] and
                     counts[3:]==sorted(counts[3:]) and counts[-1]<=counts[0]<=total,"Nesting")
                if px==4:
                    peer=prior[name,g]
                    if j==1:
                        need(counts[0]==int(peer["different_"+week]),"Peak mismatch with first reading")
                    else:
                        need(counts[0]<=int(peer["different_"+week]),"Peak mismatch with combined reading")
                rows.append((*label,week,total,*counts))
            # Verify selected examples, individual threshold neighbors and the
            # reported joint minimum using exact rational polygons.
            check={}
            for result in items:
                for x,y,u,v in result["samples"][:1]:
                    check[(x,y)]=("sample",u,v)
            for bound,neighbors in zip(ERRORS,zip(*(r["edge"] for r in items))):
                delta,pair=min(neighbors,key=lambda el:el[0])
                if pair:
                    minedge=min(minedge,delta)
                    check[tuple(pair)]=("edge",bound,delta)
            for pair,(mode,a,b) in check.items():
                exact=check_pair(pan,pair,j,px,g)
                ncheck+=1
                approx=[float(x) for x in exact if x is not None]
                if mode=="sample":
                    for v,y in zip(exact,(a,b)):
                        need(y==NONE if v is None else abs(float(v)-max(0,y))<1e-7,"Sample errors")
                elif a!=0 or min(approx)>0:
                    need(abs(min(abs(x-a) for x in approx)-b)<1e-7,"Threshold neighbor")
            best,ids=min((item["best"] for item in items),key=lambda r:r[0])
            if ids:
                exact=check_pair(pan,ids,j,px,g)
                need(None not in exact and abs(float(max(exact))-max(0,best))<1e-7,"Best witness")
                fmt=lambda m:" ".join(str(r[0]) for h,r in enumerate(pan) if m>>h&1)
                examples.append((*label,*map(fmt,ids),*[f"{float(d):.8f}" for d in (*exact,max(exact))]))
    need(minedge>1e-8,"Boundary case requires exact classification")
    print("Checked",ncheck,"splits exactly. Nearest signed boundary distance",minedge)
    return rows,examples


def summarize(rows):
    totals={}
    for row in rows[1:]:
        k=row[1:5]
        sums=totals.setdefault(k,[0]*len(row[5:]))
        for i,v in enumerate(row[5:]):
            sums[i]+=v
    return [rows[0][1:]]+[(*k,*v) for k,v in totals.items()]


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--workers",type=int,choices=(1,2,3,4),default=4)
    p.add_argument("--write",action="store_true")
    p.add_argument("--lower",action="store_true",help="Post hoc adjacent level, -0.7")
    args=p.parse_args()
    rows,examples=run(args.workers,"-0.7" if args.lower else "0.3")
    totals=summarize(rows)
    for f,tab in [("population",rows),("pooled",totals),("examples",examples)]:
        save(HERE/(f+("_lower" if args.lower else "")+".csv"),tab,args.write)
    for r in totals[1:]:
        if r[3]=="both": print(*r)
    print("PASS",len(rows)-1,"rows",len(examples)-1,"witnesses")


if __name__=="__main__":
    main()
