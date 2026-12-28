"""Independent Shome A3a/A2d/A3b sensitivity. Reads sibling source/ only."""
from argparse import ArgumentParser
from functools import lru_cache
from itertools import product
from pathlib import Path
import csv

HERE = Path(__file__).resolve().parent
MICE = (1,2,3,4,5,6)
PANELS = ("A3a","A2d","A3b")
ZERO = (0,0,0,0)  # negative successes, changed eye-visits, changed cells, grade points


def read(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def data(base):
    folder = base/"source"
    paths = {(v["panel"],int(v["mouse"][1:]),int(v["path"])):
             tuple(int(v[f"w{j}"]) for j in range(1,13)) for v in read(folder/"paths.csv")}
    versions = {(v["panel"],int(v["reading"])): tuple(map(int,v["paths"].split("|")))
                for v in read(folder/"readings.csv")}
    def series(s=4,r=10):
        return {m: tuple(zip(*(paths[p,m,versions[p,k][m-1]] for p,k in zip(PANELS,(1,s,r)))))
                for m in MICE}
    return series


def split(n,cap):
    return tuple((a,n-a) for a in range(max(0,n-cap),min(n,cap)+1))


def terminal(n):
    return min(p.count(3) for p in split(n,3))


def admissible(paths):
    k = sum(terminal(p[-1][1]) for p in paths.values())
    if k<6:
        raise ValueError("Would require joint terminal count matching.")
    return k==6


def offsets(v,s,r,mode,cap,cut,clean):
    h = cap if v>=cut else 0
    limit = 3 if mode in ("clip3","free3") else 4
    a,b = min(h,limit-s), min(h,4-r)
    if mode in ("clip3","clip4"):
        out = {(min(a,d), min(b,d)) for d in range(h+1)}
    elif mode=="equal":
        out = {(i,i) for i in range(min(a,b)+1)}
    elif mode=="both":
        out = {(i,j) for i in range(a+1) for j in range(b+1) if bool(i)==bool(j)}
    elif mode in ("free","free3"):
        out = set(product(range(a+1),range(b+1)))
    else:
        raise ValueError(mode)
    return tuple(sorted(p for p in out if not clean or not p[1]))


@lru_cache(None)
def vertices(row,mode,cap,cut):
    v,s,r,last,anchor = row
    out = []
    for a,b,c in product(split(v,4),split(s,3),split(r,4)):
        if last and b.count(3)!=terminal(s):
            continue
        opts = [offsets(a[i],b[i],c[i],mode,cap,cut, i<anchor) for i in (0,1)]
        for (dl,el),(dr,er) in product(*opts):
            pt = a+b+c+(b[0]+dl,b[1]+dr,c[0]+el,c[1]+er)
            cost = (0,int(dl+el>0)+int(dr+er>0),
                    int(dl>0)+int(dr>0)+int(el>0)+int(er>0),dl+dr+el+er)
            out.append((pt,cost))
    return tuple(out)


def passes(x,y,rule):
    if rule in ("flat","clear"):
        if x[6:]!=y[6:] or x[2]>y[2] or x[3]>y[3] or x[4]>y[4] or x[5]>y[5]:
            return False
        if rule=="clear" and any((x[i+2]<y[i+2] or x[i+4]<y[i+4])
                                  and (y[i+6]!=y[i+2] or y[i+8]!=y[i+4]) for i in (0,1)):
            return False
    elif rule not in ("allow","weak"):
        raise ValueError(rule)
    elif x[6]<y[6] or x[7]<y[7] or x[8]<y[8] or x[9]<y[9]:
        return False
    if rule=="weak":
        return True
    return ((x[0]>y[0] or (x[2]>=y[2] and x[4]>=y[4])) and
            (x[1]>y[1] or (x[3]>=y[3] and x[5]>=y[5])))


def add(a,b,yes=0):
    return (a[0]+b[0]-yes,a[1]+b[1],a[2]+b[2],a[3]+b[3])


def balanced(row):
    v,s,r = row[:3]
    a = lambda n: (n//2,(n+1)//2)
    return a(v)+a(s)+a(r)+a(s)+a(r)


@lru_cache(None)
def block(rows,marks,mode,cap,cut,rule):
    """One maximal connected run of target and guarded transitions."""
    if not any(marks):
        # Both component sums only tie or fall. Balanced splits cost zero.
        return ZERO,tuple(map(balanced,rows))
    dp = [(fee,(x,)) for x,fee in vertices(rows[0],mode,cap,cut)]
    for selected,row in zip(marks,rows[1:]):
        previous = sorted(dp)
        dp = []
        index = {}
        if selected and rule in ("flat","clear"):
            for cost,h in previous:
                index.setdefault(h[-1][6:],[]).append((cost,h))
        for y,fee in vertices(row,mode,cap,cut):
            eligible = index.get(y[6:],()) if index else previous
            old = previous[0] if selected else None
            good = 0
            for c,h in eligible:
                if passes(h[-1],y,rule if selected else "weak"):
                    if old is None or add(c,ZERO,int(selected))<old[0]:
                        old = c,h
                        good = int(selected)
                    break
            if old is not None:
                dp.append((add(old[0],fee,good),old[1]+(y,)))
        if not dp:
            raise ValueError("Infeasible guarded path.")
    return min(dp)


def mark(x,y):
    return x[0]>y[0] and (x[1]<y[1] or x[2]<y[2])


def aligned(x,y):
    # In a recorded component reject upward movement in one eye with
    # downward movement in its fellow, anywhere in the 12-week path.
    return all((x[i]-y[i])*(x[i+1]-y[i+1])>=0 for i in (0,2,4))


@lru_cache(None)
def whole(path,mode,rule):
    """Added sensitivity. Keep the no-opposing-movement restriction on all edges."""
    def options(i):
        return vertices((*path[i],i==11,0),mode,1,2)
    dp = [(fee,(x,)) for x,fee in options(0)]
    for j,(a,b) in enumerate(zip(path,path[1:]),1):
        selected = mark(a,b)
        guard = not selected and a[0]>b[0]
        prior = sorted(dp)
        dp = []
        for y,fee in options(j):
            best = None
            for c,h in prior:
                if best is not None and add(c,fee,int(selected))>=best[0]:
                    break
                x = h[-1]
                if not aligned(x,y) or (guard and not passes(x,y,"weak")):
                    continue
                gain = int(selected and passes(x,y,rule))
                score = add(c,fee,gain)
                if best is None or score<best[0]:
                    best = score,h+(y,)
            if best is not None:
                dp.append(best)
    return min(dp)


def solve(paths, mode="free",cap=1,cut=2,rule="flat",guard=True,
          omit=0,skip_early=False,anchor=0,nocross=False):
    if not admissible(paths):
        raise ValueError("Recorded S terminal count fails.")
    value,count,hist = ZERO,0,{}
    for m,path in paths.items():
        if m==omit:
            continue
        rows = tuple((*v,i==12,anchor if m==2 and i==6 else 0)
                     for i,v in enumerate(path,1))
        marked,active = [],[]
        for j,(x,y) in enumerate(zip(rows,rows[1:]),1):
            use = not (skip_early and m==6 and j in (4,5,6))
            target = use and mark(x,y)
            marked.append(target)
            tied = guard==2 and x[0]==y[0] and x[1]>=y[1] and x[2]>=y[2]
            active.append(target or (use and ((guard and x[0]>y[0]) or tied)))
        count += sum(marked)
        if nocross:
            if (cap,cut,guard,anchor,skip_early)!=(1,2,1,0,False):
                raise ValueError("The aligned-path check uses primary settings.")
            cost,hist[m] = whole(path,mode,rule)
            value = add(value,cost)
            continue
        i = 0
        witness = []
        while i<len(rows):
            j = i
            while j<len(active) and active[j]:
                j += 1
            score,states = block(rows[i:j+1],tuple(marked[i:j]),mode,cap,cut,rule)
            value = add(value,score)
            witness.extend(states)
            i = j+1
        hist[m] = tuple(witness)
    return (count,-value[0],*value[1:]),hist


def designs():
    for cap,cut in [(0,2),*product((1,2),range(1,5))]:
        for rule in ("flat","allow","weak"):
            yield ("threshold",dict(rule=rule,cap=cap,cut=cut))
    for mode,rule,cap in product(("free3","both","equal","clip4","clip3"),
                                 ("flat","allow","clear"),(1,2)):
        yield ("coupling",dict(mode=mode,rule=rule,cap=cap))
    for rule in ("flat","allow"):
        for name,extra in (
            ("drop_M4",dict(omit=4)), ("drop_M6",dict(omit=6)),
            ("skip_M6_early",dict(skip_early=True)),
            ("no_guard",dict(guard=0)), ("ties_guard",dict(guard=2)),
            ("M2_w6_one_clear",dict(anchor=1)), ("M2_w6_both_clear",dict(anchor=2))):
            yield name,dict(rule=rule,**extra)
        for mode in ("free","clip4","clip3","equal"):
            yield "no_opposing",dict(rule=rule,mode=mode,nocross=True)
    yield "coupling",dict(rule="clear")


def scenarios(series):
    p = series()
    yield "case,mode,rule,cap,min_v,marked,maximum,eye_visits,cells,points".split(",")
    for name,opt in designs():
        result,_ = solve(p,**opt)
        yield [name,opt.get("mode","free"),opt["rule"],opt.get("cap",1),
               opt.get("cut",2),*result]


def readings(series):
    yield "a2d,a3b,marked,flat,visits_flat,cells_flat,allow,visits_allow,cells_allow".split(",")
    for s,r in product(range(1,9),range(1,17)):
        p = series(s,r)
        if admissible(p):
            flat = solve(p)[0]
            allow = solve(p,rule="allow")[0]
            yield [s,r,*flat[:4],*allow[1:4]]


def example(series):
    yield "mouse,week,v_a,v_b,s_a,s_b,r_a,r_b,ts_a,ts_b,tr_a,tr_b".split(",")
    _,hist = solve(series(),rule="allow",nocross=True)
    for m,path in hist.items():
        for i,v in enumerate(path,1):
            yield [f"M{m}",i,*v]


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--base",type=Path,default=HERE.parent,help="Folder containing source/.")
    db = data(cli.parse_args().base)
    for func in (scenarios,readings,example):
        table = [list(map(str,row)) for row in func(db)]
        with (HERE/(func.__name__+".csv")).open(encoding="utf-8",newline="") as file:
            if list(csv.reader(file))!=table:
                raise SystemExit("Table mismatch in "+func.__name__)
        print("PASS.",func.__name__,len(table)-1,"rows")
