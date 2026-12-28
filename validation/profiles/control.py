"""Replay two conditional tests on the existing projection of Bach's deposited peak table."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from hashlib import sha256
from math import sqrt
from statistics import median
from pathlib import Path
import argparse
import csv
import io

from profile_bounds import prepare

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1]/"repeat"/"pairs.csv"
PIN = "b30b483f23221899f5bd219b5429f1f6ddf7f11d8c445ab54f11ab4c6cb05fb1"
LEVELS = "0.0001 0.0003 0.001 0.003 0.01 0.03 0.1 0.3 1 3 10".split()
TRIPLES = [(6,8,10)]+[(i,i+1,i+2) for i in range(9)]
LIGHT = [("fixed",1,1),("clear",1,2),("either","0.5",2)]
CUTS = [0,5,10,20]


def check(ok, title):
    if not ok:
        raise ValueError(title)


def dataset():
    text = DATA.read_text(encoding="utf8")
    check(sha256(text.encode()).hexdigest()==PIN, "Reinspect rabbit data")
    return list(csv.DictReader(text.splitlines()))


def records(data, key, first):
    col = "name_rank" if key == "name" else "rank"
    selected = {}
    for r in data:
        if key == "stable" and r["rank"] in {"3","4"}:
            continue
        label = r[col], int(r["block"]), r["strength"]
        check(label not in selected, "Duplicate key")
        selected[label] = r
    ids = sorted({t[0] for t in selected})
    check(len(ids)==(3 if key=="stable" else 5), "Animal set")
    for animal,side in product(ids,"RL"):
        def peaks(t):
            return tuple(F(int(selected[animal,t,s][side+"_uV_x100"]),100) for s in LEVELS)
        yield animal,side,peaks(first),peaks(first+1)


def predict(x, low, high):
    # Deliberately no access to the later middle reading.
    if min(*x,low,high)<=0:
        return "nonpositive"
    if not x[0]<x[1]<x[2]:
        return "early_order"
    if not low<high:
        return "later_endpoints"
    weight = (1/x[1]-1/x[0])/(1/x[2]-1/x[0])
    return 1/((1-weight)/low+weight/high), float(x[1])*sqrt(low*high/(x[0]*x[2]))


def evaluate(rows, indices):
    kept = []
    dropped = Counter()
    details = []
    a,b,c = indices
    for animal,side,x,y in rows:
        est = predict([x[j] for j in indices], y[a], y[c])
        if isinstance(est,str) or y[b]<=0:
            code = est if isinstance(est,str) else "nonpositive"
            dropped[code]+=1
            details.append((animal,side,code,"","","","",""))
            continue
        obs = float(y[b])
        re = float(abs(est[0]/y[b]-1))
        ge = abs(est[1]/obs-1)
        kept.append((animal, re, ge))
        details.append((animal,side,"eligible",obs,f"{float(est[0]):.5f}",f"{est[1]:.5f}",
                        f"{100*re:.5f}",f"{100*ge:.5f}"))
    check(len(kept)+sum(dropped.values())==len(rows),"Eye count")
    wins = sum(re < ge-1e-12 for _,re,ge in kept)
    losses = sum(ge < re-1e-12 for _,re,ge in kept)
    def med(j):
        return median(t[j] for t in kept) if kept else None
    better = bool(kept) and med(1)<med(2) and wins>losses
    summary = ["/".join(LEVELS[i] for i in indices),len(rows),len(kept),len({t[0] for t in kept}),
               *[dropped[q] for q in ("nonpositive","early_order","later_endpoints")],
               *[f"{100*med(j):.5f}" if kept else "" for j in (1,2)],
               wins,losses,len(kept)-wins-losses,"yes" if better else "no"]
    return summary,details


def evaluate_shapes(records,start):
    for mode,lo,hi in LIGHT:
        fits=[]
        for animal,side,x,y in records:
            model = prepare(LEVELS[start:],x[start:],y[start:],lo,hi)
            e,q = model.requirement()
            fits.append((animal,side,e,q,model))
        for cut in CUTS:
            e=F(cut,100)
            fail_order = free_fail = gain_required = fixed_fit = disconnected = 0
            ids=set()
            for animal,side,minimum,_,model in fits:
                intervals=model.intervals(e)
                if model.order_error() > e:
                    fail_order+=1
                elif not intervals:
                    free_fail+=1
                elif minimum>e:
                    gain_required+=1
                else:
                    fixed_fit+=1
                    ids.add(animal)
                if len(intervals)>1:
                    disconnected+=1
                check((minimum<=e)==any(l<=1 and (h is None or h>=1) for l,h in intervals),"Fixed gain")
            check(fail_order+free_fail+gain_required+fixed_fit==len(records),"Partition")
            yield [len(LEVELS)-start,mode,cut,len(records),fail_order,free_fail,gain_required,
                   fixed_fit,len(ids),disconnected,f"{float(median(v[2] for v in fits))*100:.5f}"]


def table(rows):
    out = io.StringIO(newline="")
    csv.writer(out,lineterminator="\n").writerows(rows)
    return out.getvalue()


def generate():
    data=dataset()
    predictions=[["link","blocks","strengths","eyes","eligible","animals","nonpositive","early_order",
                  "late_endpoints","reciprocal_med_ape_pct","ratio_med_ape_pct","wins","losses","ties","preferred"]]
    shapes=[["link","blocks","levels","light","error_pct","eyes","order_failed","free_failed_after_order",
             "scale_needed","fixed_fits","animals_with_fixed_fit","disjoint_scale_sets","median_min_error_pct"]]
    held=[["animal","side","entry","held_uV","predicted_uV","baseline_uV","predicted_ape_pct","baseline_ape_pct"]]
    omission=[["omitted","strengths",*predictions[0][3:]]]
    minimums=[["animal","side","n_strengths","order_min_error_pct","fixed_min_error_pct","clear_min_error_pct",
               "either_min_error_pct"]]
    for key,first in product(("key","name","stable"),(1,2)):
        label = [key,f"{first}-{first+1}"]
        rows=list(records(data,key,first))
        for tri in TRIPLES:
            summary,details=evaluate(rows,tri)
            predictions.append(label+summary)
            if label==["key","1-2"] and tri==TRIPLES[0]:
                held+=details
                for animal in sorted({r[0] for r in rows}):
                    result,_=evaluate([r for r in rows if r[0]!=animal],tri)
                    omission.append([animal,*result])
        for start in (6,0):
            shapes.extend(label+r for r in evaluate_shapes(rows,start))
            if label==["key","1-2"]:
                for animal,side,x,y in rows:
                    models=[prepare(LEVELS[start:],x[start:],y[start:],a,b) for _,a,b in LIGHT]
                    vals=[models[0].order_error()]+[m.requirement()[0] for m in models]
                    check(vals[0]<=vals[3]<=vals[2]<=vals[1],"Nested light ranges")
                    minimums.append([animal,side,len(LEVELS)-start,*[f"{100*float(v):.5f}" for v in vals]])
    return {"predictions.csv":table(predictions),"held.csv":table(held),"omissions.csv":table(omission),
            "shapes.csv":table(shapes),"minimum.csv":table(minimums)}


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write",action="store_true",help="regenerate derivative summaries")
    args=ap.parse_args()
    for name,body in generate().items():
        if args.write:
            (HERE/name).write_text(body,encoding="utf8",newline="\n")
        check(body==(HERE/name).read_text(encoding="utf8"),"Recheck "+name)
        print(name,len(body.splitlines())-1)
    print("PASS control extraction, prediction comparison, optical ranges and exclusions")
