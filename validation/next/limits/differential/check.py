"""Differential tests of exact ERG corrections on synthetic groups, offline."""
import argparse
from collections import Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from random import Random
from statistics import median
import importlib.util
import json
import subprocess

HERE = Path(__file__).resolve().parent


def need(ok, msg):
    if not ok:
        raise ArithmeticError(msg)


def sample(fixtures):
    # Reuse the prior checks, then exhaustive small-integer arrays.
    for c in fixtures:
        yield c["R"],c["V"],c["G"],c["shared"]
    for vals,g,mode in product(product("12",repeat=8),("1","1.50","2"),(False,True)):
        yield vals[:4],vals[4:],g,mode
    # The peak equality is vacuous on this 2-D box before the common-gain restriction.
    for a,b,c,d in product(("1","7","25"),repeat=4):
        for mode in (False,True):
            yield [a,a,b,b],[c,c,d,d],"1.20",mode
    rng = Random(104729)
    # Identical positive and negative signed peak changes, fixed interior solutions,
    # one vanishing later peak, arbitrary integer and decimal inputs.
    for _ in range(128):
        signs = rng.choice((-1,1))
        p = rng.randint(1,50)*signs
        z = rng.randint(1,50)*signs
        a,b,c,d = [rng.randint(60,500) for _ in range(4)]
        for mode in (False,True):
            yield [a,a+p,b,b+z],[c,c+p,d,d+z],"1.10",mode
            yield [a,a+p,b,b],[c,c+p,d,d+z],"1.15",mode
            yield [a,a+p,b,b+z],[c,c+p,d,d],"1.15",mode
    for _ in range(320):
        def decimal():
            return f"{rng.randrange(1000)}.{rng.randrange(1,1000):03}"
        R,V = ([decimal() for _ in range(4)] for _ in range(2))
        g = rng.choice(("1","1.001","1.17","1.8","4","10"))
        for mode in (False,True):
            yield R,V,g,mode
    # Exact decimal neighbors of the gain and offset boundaries. Exponential
    # notation is deliberately absent. Inputs cannot exceed 32 characters.
    near = ("1."+"9"*30,"2","2."+"0"*29+"1")
    for g,mode in product(near,(False,True)):
        yield [4,5,4,5],[4,5,1,5],g,mode
        yield [5,4,5,4],[5,4,5,1],g,mode
    for u,mode in product(("9"*32,"0."+"0"*29+"1",".01","01.0","5."),(False,True)):
        yield [u,u,u,u],[u,u,u,u],"1.",mode
        yield [u,1,2,u],[u,1,2,u],"1.25",mode
        yield [1,u,2,u],[u,2,1,u],"9"*32,mode
    for u,mode in product(("2."+"9"*29,"3","3."+"0"*29+"1"),(False,True)):
        yield [u,"13",1,11],[1,11,1,11],1,mode


def verify(find,rows,results,fixtures):
    n = Counter()
    need(len(results)==len(rows),"Result count")
    for i,(x,(contrasts,wit)) in enumerate(zip(rows,results)):
        r,v,cap,shared=x
        r,v,g = tuple(map(F,r)),tuple(map(F,v)),F(cap)
        expected = find(r,v,g,shared,True)
        info = f"case {i+1} {x}"
        a,b = [v[k+2]-v[k]-r[k+2]+r[k] for k in (0,1)]
        need(list(map(F,contrasts))==[a,b,b-a],"contrasts "+info)
        need((wit is None)==(expected is None),"infeasible "+info)
        if i<len(fixtures):
            c = fixtures[i]
            need((wit[0] if wit else None)==c.get("U_nonnegative",c["U"]),"fixture "+info)
        n["common" if shared else "distinct"] += 1
        p = (r[1]-r[0],v[1]-v[0],r[3]-r[2],v[3]-v[2])
        if min(p)<0:
            n["signed"] += 1
        if p[0]==p[1] and p[2]==p[3]==0 and not shared and g>1:
            n["box"] += 1
        if wit is None:
            n["infeasible"] += 1
            continue
        U,gr,gv,ur,uv,da,db = map(F,wit)
        need(expected[0]==U==max(abs(ur),abs(uv)),"threshold "+info)
        need(1/g<=min(gr,gv)<=max(gr,gv)<=g and (not shared or gr==gv),"gain "+info)
        for k,delta in enumerate((da,db)):
            rr,vv=(r[k+2]-ur)/gr,(v[k+2]-uv)/gv
            need(min(rr,vv)>=0 and rr-r[k]==vv-v[k]==delta,"witness "+info)
        n["zero" if U==0 else "positive"] += 1
        if ur==min(r[2:]) or uv==min(v[2:]):
            n["zero_endpoint"] += 1
    need(min(n.values())>0 and len(n)==8,"Coverage")
    return n


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--limits",type=Path)
    p.add_argument("--time",action="store_true")
    args=p.parse_args()
    limits=(args.limits or HERE.parent).resolve()
    spec=importlib.util.spec_from_file_location("testfixtures",limits/"testdata/generate.py")
    ref=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ref)
    fixtures=json.loads((limits/"testdata/cases.json").read_text(encoding="ascii"))
    need(len(fixtures)==56,"Test fixture count")
    rows=list(sample(fixtures))
    proc=subprocess.run(["node",str(HERE/"runner.cjs"),str(limits/"core.js")],
                        input=json.dumps(dict(rows=rows,time=args.time)),
                        capture_output=True,encoding="utf8",timeout=90)
    if proc.returncode:
        raise RuntimeError(proc.stderr)
    reply=json.loads(proc.stdout)
    counts=verify(ref.find,rows,reply["results"],fixtures)
    print("PASS",len(rows),"exact differential cases plus",reply["badChecks"],"rejected inputs")
    print(dict(counts))
    if args.time:
        durations=reply["timing"]
        print("Node ms per solve (range and median)",
              *[round(t,6) for t in (min(durations),median(durations),max(durations))])


if __name__=="__main__":
    main()
