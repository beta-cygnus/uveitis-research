"""Quantify how much independent variation is needed beyond a moving shared trough."""
import csv
from argparse import ArgumentParser
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve().parent
KINDS = ("printed","display_N","display_first","shift_printed")
STEPS = (3,4,5,6)
UNIT = 10**6  # one tick is 0.0001 percentage point


def require(ok,what):
    if not ok:
        raise ValueError(what)


def read(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f,strict=True))


def profiles(folder):
    """Rejoin the three source tables independently of observed.py."""
    def index(name):
        rows = [r for r in read(folder/name) if r["eye"]=="OD" and r["adapt"]=="DA"]
        out = {(r["animal"],r["visit"],int(r.get("step",0))):r for r in rows}
        require(len(out)==len(rows),"duplicate report key")
        return out
    records,markers,reports = map(index, ("printed.csv","audit/markers.csv","reports.csv"))
    require(records.keys()==markers.keys() and len(records)==144 and len(reports)==24,"source roster")
    skipped = []
    for eye in sorted({key[0] for key in records}):
        waves = {}
        for step in STEPS:
            for visit in ("base","later"):
                key = eye,visit,step
                r,p,s = records[key],markers[key],reports[eye,visit,0]
                require(r["day"]==s["day"] and r["label"]=="Single" and p["fit"]=="1","trace key")
                a,b,n = (int(p[c]) for c in ("ay","by","ny"))
                if a <= max(b,n)+2 or Q(r["a_ms"])>=Q(r["b_ms"]):
                    continue
                quantum = Q(s["division_uv"])*14/1141
                A,B = Q(r["a_uv"]),Q(r["b_uv"])
                require(abs((a-n)*quantum-A)<quantum and abs((a-b)*quantum-B)<quantum,"signs")
                vals = (A,(a-n)*quantum,a*quantum,A+n*quantum)
                require(a>2 and 0<min(vals)<=max(vals)<B,"nonpositive difference")
                waves[step,visit] = vals,B
        if len(waves)!=8:
            skipped.append(eye)
            continue
        for i,kind in enumerate(KINDS):
            yield (eye,kind), {j:tuple((v[i],b) for v,b in
                (waves[j,"base"],waves[j,"later"])) for j in STEPS}
    require(skipped==["B422"],"excluded eye")


def cuts(waves,e):
    # Positive central D implies a positive upper value at both visits.
    low,high = {},{}
    for j,((a,b),(c,d)) in waves.items():
        h,k = e*(a+b),e*(c+d)
        low[j] = (d-c-k)/(b-a+h)
        if b-a>h:
            high[j] = (d-c+k)/(b-a-h)
    return low,high


def bounds(waves,e):
    low,high = cuts(waves,e)
    return max(Q(0),*low.values()),min(high.values(),default=None)


def fits(pair):
    left,right = pair
    return right is None or left<=right


def threshold(waves):
    # With common-only additive error, every central ratio would have to agree.
    require(not fits(bounds(waves,0)),"exact residuals admit common gain")
    lo,hi = 0,UNIT-1
    require(fits(bounds(waves,Q(hi,UNIT))),"no initial bracket")
    while hi-lo>1:
        mid = (lo+hi)//2
        if fits(bounds(waves,Q(mid,UNIT))):
            hi = mid
        else:
            lo = mid
    lower,upper = cuts(waves,Q(lo,UNIT))
    conflict = [(i,j) for i in lower for j in upper if lower[i]>upper[j]]
    require(len(conflict)==1,"expected one decisive step pair")
    e = Q(hi,UNIT)
    L,H = bounds(waves,e)
    require(H is not None and 0<L<H,"strict upper certificate")
    g = (L+H)/2
    # Independent direct witness. A common offset is possible precisely
    # when the two wave-specific offset intervals have a common point.
    for before,after in waves.values():
        intervals = [(y/(1+e)-g*x/(1-e), y/(1-e)-g*x/(1+e))
                     for x,y in zip(before,after)]
        require(max(z[0] for z in intervals)<min(z[1] for z in intervals),"direct witness")
    return lo,hi,conflict[0]


def percent(tick):
    return f"{tick//10000}.{tick%10000:04d}"


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--pig",type=Path,default=HERE.parents[1]/"pig")
    cli.add_argument("--results",type=Path,default=HERE/"results.csv")
    args = cli.parse_args()
    data = dict(profiles(args.pig))
    require(len(data)==44,"profile variants")
    saved = read(args.results)
    expected = {(eye,k,p) for eye,k in data for p in ((0,5,10,20) if k=="printed" else (10,))}
    require(len(saved)==len(expected)==77,"saved rows")
    for r in saved:
        eye,kind,p = r["animal"],r["reference"],int(r["pct"])
        expected.remove((eye,kind,p))
        L,H = bounds(data[eye,kind],Q(p,100))
        require(fits((L,H))==bool(int(r["feasible"])),"feasibility")
        if fits((L,H)):
            require(Q(r["g_min"])==L and (None if r["g_max"]=="inf" else Q(r["g_max"]))==H,
                    "gain limits")
    answers = {key:threshold(w) for key,w in data.items()}
    print("Printed values, strict bounds on minimum per-magnitude allowance (%)")
    for (eye,k),(lo,hi,(i,j)) in answers.items():
        if k=="printed":
            print(f"{eye}   {percent(lo)} < minimum < {percent(hi)}   steps {i} vs {j}")
    for k in KINDS:
        v = [(lo,hi,eye) for (eye,label),(lo,hi,_) in answers.items() if k==label]
        require(min(v)[2]=="B428" and max(v)[2]=="B435","extreme eyes")
        print(k, "B428 above", percent(min(v)[0]), "B435 below", percent(max(v)[1]))
    print("PASS 77 gain comparisons and 44 brackets. Common trough error alone fits 0/11 per convention.")


if __name__=="__main__":
    main()
