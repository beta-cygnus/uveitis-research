"""Check the direction of a known nominal strength contrast within a recording block."""
import argparse
import csv
import io
import sys
from hashlib import sha256
from fractions import Fraction as F
from pathlib import Path
from itertools import product

HERE = Path(__file__).resolve().parent
X = ("0.01","0.1","1")
Y = ("0.03","0.3","3")
ALL = tuple(sorted(X+Y,key=F))
EYES = ("R","L")
CATEGORIES = ("excluded","order","nominal_only","either","reverse_only","neither")
N1_HASH = "9a955491334ee32663efcaa4911be976213022740431ed2ca9337a72f093569e"


def check(ok, label):
    if not ok:
        raise ValueError(label)


def table(rows):
    buf = io.StringIO(newline="")
    csv.writer(buf,lineterminator="\n").writerows(rows)
    return buf.getvalue()


def projection(path, root, pooled):
    """Optional: replay N1 from the original workbook. Check side and P1 in parallel."""
    sys.path.insert(0,str(root/"repeat"))
    import read
    check(list(csv.DictReader(read.table(read.extract(path)).splitlines()))==pooled,
          "The P1 workbook projection changed")
    by_id,peaks = {},{}
    for r in read.rows(path):
        if r["stimName"]!="SCOTOPIC" or int(r["epNum"])<=8:
            continue
        key = r["subjectPIZ"]
        episodes = by_id.setdefault(key,{})
        block = episodes.setdefault(int(r["epNum"]),len(episodes)+1)
        rank = list(by_id).index(key)+1
        strength = F(r["flashStrength"])
        side = {"OD":"R","OS":"L"}[r["eyeKey"]]
        amp = 100*F(r["PeakN1Ampl"])
        check(abs(round(amp)-amp)<F(1,10**9),"N1 precision")
        mark = rank,block,round(strength,4),side
        check(mark not in peaks and abs(mark[2]-strength)<F(1,10**12),"Source key")
        peaks[mark] = round(amp)
    check(len(peaks)==330,"Workbook roster")
    out = [("rank","block","strength","R_N1_uV_x100","L_N1_uV_x100")]
    for i,b,s in product(range(1,6),range(1,4),ALL):
        out.append((i,b,s,*(peaks[i,b,F(s),side] for side in EYES)))
    return table(out)


def joined(data, content):
    check([F(y)/F(x) for x,y in zip(X,Y)]==[3]*3 and len(set(ALL))==6,
          "Disjoint factor-three labels")
    check(ALL==tuple(v for pair in zip(X,Y) for v in pair),"Expected interleaving")
    rows = list(csv.DictReader(content.splitlines()))
    keys = set(product(range(1,6),range(1,4),ALL))
    waves = []
    for records,suffix in [(rows,"_N1_uV_x100"),(data,"_uV_x100")]:
        keep = [r for r in records if r["strength"] in ALL]
        a = {(int(r["rank"]),int(r["block"]),r["strength"]):r for r in keep}
        check(len(keep)==len(keys) and set(a)==keys,"Mismatched strength or identifier")
        waves.append({(*k,h):int(r[h+suffix]) for k,r in a.items() for h in EYES})
    return waves


def order_fit(labels,a,b,q,e):
    # A unit-gain solution exists iff every earlier lower limit is <= each later
    # upper limit, comparing tied nominal inputs in both directions.
    points = list(zip(labels,a))+list(zip([q*s for s in labels],b))
    return all(i>j or low*(1-e)<=high*(1+e)
               for (i,low),(j,high) in product(points,repeat=2))


def overlap(intervs):
    if not all(intervs):
        return False
    ends = [r for _,r in intervs if r is not None]
    return not ends or max(l for l,_ in intervs)<=min(ends)


def fit(s,a,b,e,model):
    if min(a+b)<=0:
        return None
    forward = model.prepare(s,a,b,3,3)
    reverse = model.prepare(s,a,b,F(1,3),1)
    out = []
    for q,fit_model in [(F(3),forward),(F(1,3),reverse)]:
        ans = order_fit(s,a,b,q,e)
        check(ans==(fit_model.requirement()[0]<=e),"Direction disagreement")
        intervals = fit_model.intervals(e)
        check(intervals==model.accepted(s,a,b,q,q,e) and len(intervals)<=1,
              "Unexpected crossing")
        out.append(intervals[0] if intervals else None)
    return forward.order_error()<=e, out


def classify(results,gain):
    if None in results:
        return "excluded"
    if not all(row[0] for row in results):
        return "order"
    flags = []
    for j in (0,1):
        spans = [v[1][j] for v in results]
        if gain=="fixed":
            ok = all(p and p[0]<=1 and (p[1] is None or p[1]>=1) for p in spans)
        elif gain=="shared":
            ok = overlap(spans)
        else:
            ok = all(spans)
        flags.append(ok)
    return {(True,False):"nominal_only",(True,True):"either",
            (False,True):"reverse_only",(False,False):"neither"}[tuple(flags)]


def summaries(waves,model):
    header = ["block","pairs","error_pct","wave","gain","eyes","animals"]
    yield header+[c+"_"+unit for c in CATEGORIES for unit in ("eyes","animals")]
    for block,sel in product((1,2,3),("123","12","13","23")):
        idx = [int(j)-1 for j in sel]
        strengths = tuple(F(X[j]) for j in idx)
        for pct in (0,5,10,20):
            e = F(pct,100)
            groups = {}
            for animal,side in product(range(1,6),EYES):
                results = []
                for wave in waves:
                    a,b = [[wave[animal,block,grid[i],side] for i in idx] for grid in (X,Y)]
                    results.append(fit(strengths,a,b,e,model))
                for w,part in [("a",results[:1]),("b",results[1:]),("joint",results)]:
                    for gain in (("fixed","shared","free") if w=="joint" else ("fixed","free")):
                        category = classify(part,gain)
                        counts = groups.setdefault((w,gain),{c:[] for c in CATEGORIES})
                        counts[category].append(animal)
            for (w,gain),counts in groups.items():
                check(sum(map(len,counts.values()))==10,"Missing classification")
                yield [block,sel,pct,w,gain,10,5]+[v for ids in counts.values()
                                                  for v in (len(ids),len(set(ids)))]


def run(root,source):
    sys.path.insert(0,str(root/"validation"/"profiles"))
    import control
    import profile_bounds as model
    data = control.dataset()
    content = (HERE/"n1.csv").read_text(encoding="utf8")
    check(sha256(content.encode()).hexdigest()==N1_HASH,"Changed N1 projection")
    if source:
        check(projection(source,root,data)==content,"N1 disagrees with workbook")
        print("PASS original N1 and P1 workbook replay")
    waves = joined(data,content)
    stats = list(summaries(waves,model))
    check(table(stats)==(HERE/"counts.csv").read_text(encoding="utf8"),"Summary mismatch")
    # Check all q > 0. Breakpoints are within [1/100,100] on these grids.
    # These checks concern the separate waves, before any joint fit.
    differences = []
    for wave,block,i,side,idx in product((0,1),(1,2,3),range(1,6),EYES,((0,1,2),(1,2))):
        s = [X[j] for j in idx]
        x,y = [[waves[wave][i,block,levels[j],side] for j in idx] for levels in (X,Y)]
        if min(x+y)<=0:
            continue
        for p,lo,hi in ((3,1,1000),(F(1,3),F(1,1000),1)):
            if (model.minimum(s,x,y,p,p) <= F(1,10)) != (model.minimum(s,x,y,lo,hi) <= F(1,10)):
                differences.append((wave,block,i,side,idx,p))
    check(differences==[(1,3,3,"R",(0,1,2),F(1,3))],"Expanded range comparison")
    print("PASS",len(stats)-1,"within-block comparisons on 30 recordings in five rabbits.")


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[3])
    parser.add_argument("--source",type=Path,help="Optional unmodified v1 workbook")
    args = parser.parse_args()
    run(args.root.resolve(),args.source)
