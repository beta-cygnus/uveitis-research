"""Exact conditional scenario masses, direct transfer over recorded grades and flags."""
import argparse
import csv
from fractions import Fraction as Q
from functools import lru_cache
from io import StringIO
from itertools import product
from math import isclose, lcm
from pathlib import Path

HERE = Path(__file__).resolve().parent
BITS = tuple(product((0,1), repeat=2))
STYLES = ("together","uniform","aligned","balanced")
RULES = ("free","no_new","never")
PROBS = (Q(1,10),Q(1,4),Q(1,2))


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def read(source):
    paths = {(r["panel"], r["mouse"], r["path"]): tuple(int(r[f"w{i}"]) for i in range(1,13))
             for r in rows(source/"paths.csv")}
    picks = {r["panel"]: r["paths"].split("|") for r in rows(source/"readings.csv")
             if r["nominated"]=="1"}
    if picks["A2d"]!=list("112121") or picks["A3a"]!=list("111111"):
        raise ValueError("Expected the nominated paths for reading 4.")
    cohort = []
    for i in range(6):
        v,s = (paths[k,f"M{i+1}",picks[k][i]] for k in ("A3a","A2d"))
        cohort.append(tuple(zip(v,s)))
    # For this reading alone, the six terminal grade-3 eyes force each minimum.
    if sum(min_three(z[-1][1]) for z in cohort)!=6:
        raise ValueError("Terminal constraint does not factor as expected.")
    return cohort


def min_three(total):
    return min(s.count(3) for s in product(range(4),repeat=2) if sum(s)==total)


def integer_law(p,rho,alpha):
    """Marginal Bernoulli redraw with shared component. Keep common denominator implicit."""
    initial = []
    for a,b in BITS:
        f,g = p if a else 1-p, p if b else 1-p
        initial.append((1-rho)*f*g + rho*(a==b)*f)
    matrix = [[(1-alpha)*v + alpha*(i==j) for j,v in enumerate(initial)] for i in range(4)]
    d = lcm(*(v.denominator for row in matrix+[initial] for v in row))
    return [[int(d*v) for v in row] for row in matrix+[initial]]


def layer(pair, terminal, cut):
    # State = V, S, T, index of flags even when ineligible, number actually missed.
    v,s = pair
    out = []
    for x,y in product(range(5),range(4)):
        a,b = (x,v-x),(y,s-y)
        if not (0 <= a[1] <= 4 and 0 <= b[1] <= 3):
            continue
        if terminal and b.count(3)!=min_three(s):
            continue
        for j,flags in enumerate(BITS):
            t = tuple(m+f*(n>=cut) for n,m,f in zip(a,b,flags))
            out.append((a,b,t,j,sum(t)-s))
    return out


def feature(x,style):
    v,s = x[:2]
    dv,ds = v[0]-v[1],s[0]-s[1]
    if style=="balanced":
        return 1 << (7-abs(dv)-abs(ds))
    if style=="aligned" and dv*ds>0:
        return 4
    return 1


@lru_cache(None)
def graph(z,style,cut):
    # Each edge carries the largest permitted restriction index and an event bit.
    layers = [layer(a,i==len(z)-1,cut) for i,a in enumerate(z)]
    nodes = [[(x[3],feature(x,style),x[4]) for x in lane] for lane in layers]
    marks,steps = [],[]
    for j,(old,new) in enumerate(zip(layers,layers[1:]),1):
        marked = z[j][0]<z[j-1][0] and z[j][1]>z[j-1][1]
        bit = 1 << len(marks)
        if marked:
            marks.append(j)
        edges = []
        for i,(v,s,t,_,_) in enumerate(old):
            lane = []
            for k,(w,r,u,_,_) in enumerate(new):
                if style!="uniform" and ((w[0]-v[0])*(w[1]-v[1])<0 or
                                         (r[0]-s[0])*(r[1]-s[1])<0):
                    continue
                mode = 2
                if t[0]>u[0] or t[1]>u[1]:
                    mode = int(not ((t[0]>u[0] and s[0]<=r[0]) or (t[1]>u[1] and s[1]<=r[1])))
                ok = (marked and t==u and
                      all(r[h]==s[h] or (r[h]>s[h] and w[h]<v[h]) for h in (0,1)))
                lane.append((k,mode,bit if ok else 0))
            edges.append(lane)
        steps.append(edges)
    return nodes,steps,marks


def local(z,style,cut,weights,rule):
    nodes,steps,marks = graph(z,style,cut)
    # At each state keep a sparse polynomial indexed by the exact subset of wins.
    hist = [{0:(w*weights[-1][f],m*w*weights[-1][f])} for f,w,m in nodes[0]]
    for j,links in enumerate(steps):
        nxt = [{} for _ in nodes[j+1]]
        for i,out in enumerate(links):
            if not hist[i]:
                continue
            row = weights[nodes[j][i][0]]
            for k,mode,bit in out:
                if mode < rule:
                    continue
                f,w,m = nodes[j+1][k]
                mult = w*row[f]
                if mult:
                    dest = nxt[k]
                    for mask,(count,misses) in hist[i].items():
                        key = mask|bit
                        n,u = dest.get(key,(0,0))
                        dest[key] = n+count*mult, u+(misses+m*count)*mult
        hist = nxt
    poly = [0]*(1<<len(marks))
    misses = 0
    for state in hist:
        for mask,(n,m) in state.items():
            poly[mask] += n
            misses += m
    return marks,poly,misses


def group(cohort,style,cut,p,rho,alpha,rule):
    weights = integer_law(p,rho,alpha)
    total,missed = 1,Q(0)
    coefficients = [1]
    individual = {}
    for mouse,z in enumerate(cohort,1):
        marks,poly,m = local(z,style,cut,weights,rule)
        n = sum(poly)
        if n==0:
            return 0,{}
        total *= n
        missed += Q(m,n)
        out = [0]*(len(coefficients)+len(marks))
        for idx,v in enumerate(poly):
            for k,c in enumerate(coefficients):
                out[k+idx.bit_count()] += c*v
        coefficients = out
        for j,week in enumerate(marks):
            selected = sum(v for i,v in enumerate(poly) if (i>>j)&1)
            individual[f"M{mouse}w{week}"] = Q(selected,n)
    pmf = [Q(c,total) for c in coefficients]
    mean = sum(i*x for i,x in enumerate(pmf))
    if sum(pmf)!=1 or mean!=sum(individual.values()):
        raise ArithmeticError("Event weights inconsistent.")
    return total,dict(expected=mean,missed=missed,
                      **{f"n{i}":v for i,v in enumerate(pmf)},**individual)


def scenarios(cohort):
    slots = 2*sum(map(len,cohort))
    for style,p in product(STYLES,PROBS):
        for rho,alpha in product((Q(0),Q(4,5)),repeat=2):
            base = None
            for rule,name in enumerate(RULES):
                n,metrics = group(cohort,style,2,p,rho,alpha,rule)
                if not rule:
                    base = n
                    free = metrics
                yield dict(style=style,p=p,rho=rho,alpha=alpha,case=name,
                           flag_p=p,retained=Q(n,base),**metrics)
            if not rho and not alpha:
                match = free["missed"]/slots
                _,flat = group(cohort,style,0,match,rho,alpha,0)
                if flat["missed"]!=free["missed"]:
                    raise ArithmeticError("Unmatched expected costs.")
                yield dict(style=style,p=p,rho=rho,alpha=alpha,case="ungated",
                           flag_p=match,retained=Q(1),**flat)


def csvtext(results):
    out = StringIO()
    w = csv.DictWriter(out,fieldnames=results[0].keys(),lineterminator="\n")
    w.writeheader()
    for r in results:
        w.writerow({k:(v if isinstance(v,str) else f"{float(v):.12g}") for k,v in r.items()})
    return out.getvalue()


def parity(results,model):
    def key(r):
        return (r["style"],float(r["p"]),float(r["rho"]),float(r["alpha"]))
    ours = {key(r):r for r in results if r["case"]=="free"}
    for name,columns in (
        ("chance",{"expected":"expected","missed":"missed","p_none":"n0","p_all":"n7",
                   "m4_week7":"M4w7"}),
        ("distributions",{f"n{i}":f"n{i}" for i in range(8)}),
        ("intervals",{k:k for k in results[0] if k.startswith("M")})):
        seen = set()
        for r in rows(model/(name+".csv")):
            ident = key(r)
            if r["cut"]!="2" or ident not in ours:
                continue
            for theirs,mine in columns.items():
                if not isclose(float(r[theirs]),float(ours[ident][mine]),
                               rel_tol=2e-8,abs_tol=2e-17):
                    raise ArithmeticError(f"Disagreement {ident} {name} {theirs}")
            seen.add(ident)
        if seen!=set(ours):
            raise ValueError("Missing reference rows in "+name)
    print(f"PASS {len(ours)} unrestricted settings against three reference tables")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source",type=Path,default=HERE.parent/"source")
    ap.add_argument("--model",type=Path,help="also compare three model CSVs")
    ap.add_argument("--write",action="store_true")
    args = ap.parse_args()
    result = list(scenarios(read(args.source)))
    table = csvtext(result)
    path = HERE/"conditional.csv"
    if args.write:
        path.write_text(table,encoding="ascii",newline="")
    if table!=path.read_text(encoding="ascii"):
        raise SystemExit("Sensitivity table differs.")
    print(f"PASS {len(result)} settings")
    if args.model:
        parity(result,args.model)


if __name__=="__main__":
    main()
