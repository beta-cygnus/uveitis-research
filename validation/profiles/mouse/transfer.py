"""Apply the public plan to the normalized mouse b-wave control profiles.

The comparison is within one strength series. No eye is treated as a second
visit. Output contains panel summaries, without individual measurements.
"""
from argparse import ArgumentParser
from collections import Counter
import csv
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
from itertools import combinations_with_replacement, product
from pathlib import Path
import sys

import cross
import source

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import profile_bounds as engine

COUNTS = dict(DMDnull=12, Mdx=16, Mdx2cv=16, Mdx52=6, Mdx5cv=16)
LABELS = ("order", "neither", "reverse", "forward", "both")
ELIGIBLE = {"forward", "both"}
WEAK = F(1,10)
LOSS = F(3,4)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def classify(x, y, e, gain, values, split):
    """The general solver and a direct pairwise test must agree on every eye."""
    tested = tuple(t * gain for t in y)
    def profile(lo,hi):
        return engine.prepare((1,100),x,tested,lo,hi)
    wide = profile(WEAK,10)
    up = profile(1,10)
    down = profile(WEAK,WEAK)
    nominal = profile(10,10)
    same = profile(1,1)
    def admits(result, value=1):
        return result.requirement(value)[0] <= e
    order = wide.order_error() > e
    f, r = admits(nominal), admits(down)
    require(admits(wide) == (f or r) and admits(same) == (f and r)
            and admits(up) == f, "Boundary at q=1 or direction mismatch")
    label = ("order" if order else "both" if f and r else "forward" if f
             else "reverse" if r else "neither")
    other = cross.check(values, split, int(100*e), gain)
    require(label == other.label and f == other.forward and r == other.reverse,
            "Independent direction result differs")
    for fit in (wide, up):
        for g in (F(1),gain):
            by_intervals = any(a <= g and (b is None or g <= b) for a,b in fit.intervals(e))
            require(admits(fit,g) == by_intervals, "Interval and error calculations differ")
    return label, admits(nominal,gain)


def single(values, split, pct):
    a,b,c,d = values[split:split+4]
    e = F(pct,100)
    x, y = (a,c),(b,d)
    before, _ = classify(x,y,e,F(1),values,split)
    after, truth = classify(x,y,e,LOSS,values,split)
    require((before=="order") == (after=="order"), "Scaling changed internal order")
    eligible = before in ELIGIBLE
    require(truth == eligible, "Known generating scale should recover the starting fit")
    return before,after,LOSS*d <= F(4,5)*c


def block(name, profiles, split, pct):
    pairs = [[single(eye,split,pct) for eye in mouse] for mouse in profiles]
    rows = [e for pair in pairs for e in pair]
    start = dict(panel=name,split="lower" if split==0 else "upper",error_percent=pct,
                 mice=len(pairs), eyes=len(rows))
    all_orders = []
    for j,scale in enumerate(("1","3/4")):
        labels = Counter(r[j] for r in rows)
        coupled = Counter(tuple(sorted((a[j],b[j]),key=LABELS.index)) for a,b in pairs)
        out = dict(start,scale=scale)
        out.update((k,labels[k]) for k in LABELS)
        out.update(("pair_"+a+"_"+b,coupled[a,b])
                   for a,b in combinations_with_replacement(LABELS,2))
        require(sum(out[k] for k in LABELS)==len(rows) and
                sum(out[k] for k in out if k.startswith("pair_"))==len(pairs),"Roster discrepancy")
        all_orders.append(out)
    tests = {"either": lambda x: x[1]=="neither", "nominal": lambda x: x[1] not in ELIGIBLE,
             "peak":lambda x:x[2]}
    eligible = [r for r in rows if r[0] in ELIGIBLE]
    mice = [[e for e in pair if e[0] in ELIGIBLE] for pair in pairs]
    valid = [pair for pair in mice if len(pair)==2]
    result = dict(start,eligible_eyes=len(eligible),mice_both_eligible=len(valid),
                  mice_one_eligible=sum(len(m)==1 for m in mice),
                  mice_none_eligible=sum(not m for m in mice))
    require(len(eligible)==2*len(valid)+result["mice_one_eligible"],"Eligible roster discrepancy")
    for key,flag in tests.items():
        result[key+"_eyes"] = sum(map(flag,eligible))
        counts = Counter(sum(map(flag,m)) for m in valid)
        result.update((key+"_mice_"+str(k),counts[k]) for k in range(3))
        result[key+"_single_eye_hits"] = sum(flag(m[0]) for m in mice if len(m)==1)
        require(sum(counts.values())==len(valid) and
                counts[1]+2*counts[2]+result[key+"_single_eye_hits"]==result[key+"_eyes"],
                "Bilateral counts do not agree")
    result["nominal_and_peak_eyes"] = sum(tests["nominal"](e) and e[2] for e in eligible)
    result["either_and_peak_eyes"] = sum(tests["either"](e) and e[2] for e in eligible)
    require(result["either_eyes"]<=result["nominal_eyes"]<=len(eligible),"Nested rejection sets")
    return all_orders, result


def independent_check(orders, detection):
    """Compare the two separate parsers, summaries, eye calls and paired partitions."""
    raw = cross.read_profiles(HERE/"profiles.csv")
    for x,y in zip(orders[::2],orders[1::2],strict=True):
        panel = x["panel"]
        subset = {key: pair for key,pair in raw.items()
                  if (key[0] != "Mdx52" if panel=="current" else key[0]==panel)}
        offset = int(x["split"]=="upper")
        pct = x["error_percent"]
        for row,scale in ((x,F(1)),(y,LOSS)):
            alt = cross.summarize(subset,offset,pct,scale)
            require(all(alt[k]==v for k,v in row.items()
                        if k not in {"panel","error_percent","split"}),"Order summary differs")
        expected = cross.detection(subset,offset,pct)
        row = next(r for r in detection if r["panel"]==panel and
                   r["split"]==x["split"] and r["error_percent"]==pct)
        require(expected["eyes"]==row["eligible_eyes"] and
                expected["incomplete"]==row["mice"]-row["mice_both_eligible"],"Eligibility differs")
        for label,name in (("any","either"),("up","nominal"),("drop","peak")):
            require(row[name+"_eyes"]==expected[label],"Detection count differs")
            for j in ("0","1","2"):
                require(row[name+"_mice_"+j]==expected[label+j],"Animal summary differs")


def write_or_verify(rows, file, write):
    s = StringIO(newline="")
    table = csv.DictWriter(s,fieldnames=list(rows[0]),lineterminator="\n")
    table.writeheader()
    table.writerows(rows)
    if write:
        file.write_text(s.getvalue(),encoding="ascii",newline="\n")
    require(file.read_text(encoding="ascii")==s.getvalue(),"Recheck "+file.name)


def main():
    if not __debug__:
        raise SystemExit('Run without -O to keep independent checks enabled')
    p = ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true",help="Regenerate the two checked summaries")
    args = p.parse_args()
    text = (HERE/"profiles.csv").read_text(encoding="ascii")
    require(sha256(text.encode("ascii")).hexdigest()==source.LOCK,"Profile table changed")
    panels = source.parse(text,COUNTS)
    main_group = [m for name, group in panels.items() if name!="Mdx52" for m in group]
    require(len(main_group)==60, "Four-panel roster")
    orders, detection = [], []
    for split,pct in product((0,1),(0,5,10,20)):
        for name, group in [("current",main_group),*panels.items()]:
            out, row = block(name,group,split,pct)
            orders.extend(out)
            detection.append(row)
        for group in [orders[-12::2],orders[-11::2],detection[-6:]]:
            total=group[0]
            for k,v in total.items():
                if isinstance(v,int) and k!="error_percent":
                    require(v==sum(r[k] for r in group[1:] if r["panel"]!="Mdx52"),"Panel total")
    independent_check(orders,detection)
    write_or_verify(orders,HERE/"orders.csv",args.write)
    write_or_verify(detection,HERE/"detection.csv",args.write)
    print("PASS 132 eye profiles, 2 splits, 4 tolerances, 2 scales, 96 order and 48 detection rows.")
    for r in detection:
        if r["panel"]=="current" and r["error_percent"]==10:
            print(r)


if __name__=="__main__":
    main()
