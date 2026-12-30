"""Match bilateral control observations and test simulated changes at their original side values."""
from argparse import ArgumentParser
from contextlib import redirect_stdout
import csv
from fractions import Fraction as F
from hashlib import sha256
from io import BytesIO, StringIO
from itertools import product
import json
from pathlib import Path
from statistics import mean
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE.parent/"scales"))
sys.path.insert(0, str(ROOT/"outside"))
import extract
import scales
from fourfit import check as candidate, positive


def need(ok, label):
    if not ok:
        raise ValueError(label)


def build(archive):
    """Keep the source keys inside this function. Aggregate workbook rows by their original keys."""
    original = scales.build(archive, ROOT)
    scales.validate(original)
    need(original == (HERE.parent/"scales/scales.csv").read_text(encoding="ascii"), "Control averages")
    means = {(r["panel"], int(r["rank"])): tuple(F(r[q+"_uv"]) for q in "ab")
             for r in csv.DictReader(StringIO(original)) if r["reused"]=="0" and r["log_level"]=="0.3"}
    pairs = {}
    raw = archive.read_bytes()
    need(sha256(raw).hexdigest()==extract.SHA, "Deposit")
    with ZipFile(BytesIO(raw)) as bundle:
        for file, (n, first, _, cols, _) in sorted(extract.LAYOUT.items()):
            panel = file.split("_")[0].split()[0]
            if panel=="Mdx52":
                continue
            with ZipFile(BytesIO(bundle.read(file))) as source:
                t, colors = extract.read_sheet(source, True)
            a = scales.eyes(t, colors, 5 if panel=="DMDnull" else 6, n, cols, "a")
            b = scales.eyes(t, colors, first, n, cols, "b")
            def shape(i):
                return tuple(tuple(F(v)/F(b[i,s][-1]) for v in b[i,s]) for s in "rl")
            ids = {m for m, s in a}
            need(len(set(map(shape,ids)))==len(ids)==n, "Unambiguous ranks")
            for rank, m in enumerate(sorted(ids,key=shape),1):
                pair = tuple((F(a[m,s][-1]),F(b[m,s][-1])) for s in "rl")
                need(tuple(map(mean,zip(*pair)))==means[panel,rank], "Side match")
                pairs[panel,rank] = pair
    need(len(pairs)==60, "Fresh controls")
    return pairs


def centered(pairs):
    lines=["panel,rank,a_half_difference_centi_uv,b_half_difference_centi_uv"]
    for (panel,rank),pair in sorted(pairs.items()):
        first,second=sorted(pair,reverse=True)
        diff=[round((x-y)*50) for x,y in zip(first,second)]
        lines.append(f"{panel},{rank},{diff[0]},{diff[1]}")
    return "\n".join(lines)+"\n"


def recorded():
    with (HERE.parent/"scales/scales.csv").open(encoding="ascii",newline="") as fh:
        means={(r["panel"],int(r["rank"])):tuple(F(r[q+"_uv"]) for q in "ab")
               for r in csv.DictReader(fh) if r["log_level"]=="0.3" and r["reused"]=="0"}
    text=(HERE/"differences.csv").read_text(encoding="ascii")
    need(sha256(text.encode()).hexdigest()=="5f0bdb03973ce482294862a8a7e53819d36e955c205b5608077f3e69bf931cdd","Check centered observations")
    values={}
    for r in csv.DictReader(StringIO(text)):
        key=r["panel"],int(r["rank"])
        spread=[F(int(r[q+"_half_difference_centi_uv"]),100) for q in "ab"]
        mu=means.pop(key)
        values[key]=tuple(tuple(v+s*d for v,d in zip(mu,spread)) for s in (1,-1))
        need(all(min(a,b)>0 and b-a>113+F(1,100) for a,b in values[key]),"Initial peaks")
    need(len(values)==60 and not means,"Complete panel")
    return values


def exposures(pairs, interior=False, unsigned=False):
    rows = StringIO()
    with redirect_stdout(rows):
        if unsigned:
            positive.build(ROOT, True)
        else:
            candidate.build(ROOT, True, interior)
    changes = {}
    for r in json.loads(rows.getvalue())["rows"]:
        w, n, ix = r["week"], r["rank"], r["slot"]%2
        def change(q):
            hi, lo = candidate.RANGES[w,q]
            t,z,y = [F(r[q+'_'+s]) for s in ("top","bottom","y")]
            return hi - (y-t)*(hi-lo)/(z-t)
        key=w,n,ix
        need(key not in changes, "Synthetic key")
        changes[key] = (r['arm'], F(r['h']), F(r['u']), change("a"), change("b"))
    need(len(changes)==40, "Two weeks")
    # Keep the same assignment of the two eyes at both dates. With common gain
    # within mouse, swapping changes between sides preserves the bilateral mean.
    ranks=sorted({k[1] for k in changes})
    parts={}
    for n,flip in product(ranks,(0,1)):
        result={}
        for w in (8,12):
            residual = [F(0),F(0)]
            values,peaks=[],[]
            for i in (0,1):
                a0,b0=pairs['Mdx',n][i^flip]
                arm,h,u,da,db = changes[w,n,i]
                a1,b1=a0+da,b0+db
                a2,b2=h*(a1-u),h*(b1-u)
                sign=1 if arm=='R' else -1
                residual[0]+=sign*(a2-a0)/10
                residual[1]+=sign*(b2-b0)/10
                values.extend((a1,b1,a2,b2))
                peaks.append(b1-a1)
                need(abs(b1-a1)>F(1,100), 'Sign under rounding')
            result[w]=min(values),min(peaks),sum(p<0 for p in peaks),tuple(residual)
        parts[n,flip]=result
    output={}
    for w in (8,12):
        worst, best,counts=[],[],[]
        for n in ranks:
            x,y=[parts[n,s][w] for s in (0,1)]
            need(x[-1]==y[-1], "Mean preserved")
            worst.append(min(x[0],y[0]))
            best.append(max(x[0],y[0]))
        need(all(sum(t)==0 for t in zip(*(parts[n,0][w][-1] for n in ranks))),"Corrected contrasts")
        for bits in product((0,1),repeat=10):
            table=[parts[n,s][w] for n,s in zip(ranks,bits)]
            if min(row[0] for row in table)>0:
                counts.append(sum(row[2] for row in table))
        output[w]=dict(valid=len(counts),minimum=float(min(worst)),best_minimum=float(min(best)),
                       negative_range=[min(counts),max(counts)] if counts else None)
    valid=0
    worst=[]
    for bits in product((0,1),repeat=10):
        low=min(parts[n,s][w][0] for n,s in zip(ranks,bits) for w in (8,12))
        if low>0:
            valid+=1
            worst.append(low)
    output["joint"] = dict(valid=valid,best_minimum=float(max(worst)) if valid else None)
    return output


def main():
    p=ArgumentParser()
    p.add_argument('--archive',type=Path)
    a=p.parse_args()
    pairs=recorded()
    if a.archive:
        original=build(a.archive)
        need(centered(original)==(HERE/'differences.csv').read_text(encoding='ascii'),'Reconstructed sides')
        pairs=original
    for variant,unsigned in ((False,False),(True,False),(False,True)):
        result=exposures(pairs, variant, unsigned)
        need(result['joint']['valid']==1024 and
             result[8]['minimum']>34 and result[12]['minimum']>3.01 and
             result[8]['negative_range']==([0,0] if unsigned else [2,2]) and result[12]['negative_range']==[0,0],
             'Side comparison')
        print('Additional tick check',variant,'positive construction',unsigned,result)
    print("PASS both arm contrasts with recorded starting sides")


if __name__=="__main__":
    main()
