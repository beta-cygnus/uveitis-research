"""Independent eye-level measurement checks. Standard library, local files only."""
import argparse
from collections import defaultdict
from csv import DictReader, DictWriter
from fractions import Fraction as Q
from hashlib import sha256
from io import StringIO
from itertools import combinations, permutations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
TABLES = {
 "points":"f81df51b45a4ec12b465a94148173a58ede1da690661d5366fe3badf54ff6fac",
 "eyes":"5a4e368904572d771d956285e630f090ee455e6bdbd0a32a337c4d0040efa297",
 "grades":"0f348e5aa83f4d461c178e208e64348b0e248bc2f6e1cbc60bd36b4e6148957c",
 "incidence":"8ef649c3567c4ef2874a120c6178b85ffcd7591db15366329c85f876df54c0f3"
}


def read(name):
    raw = (HERE/(name+".csv")).read_text("utf-8")
    if sha256(raw.encode()).hexdigest()!=TABLES[name]:
        raise ValueError("Source facts changed in "+name)
    return list(DictReader(StringIO(raw)))


def pct(a,b):
    return 100*(Q(b)/Q(a)-1)


def fmt(value):
    return f"{float(value):.2f}"


def comparison(x,y):
    if min(x)>0 and max(y)<0 or max(x)<0 and min(y)>0:
        return "opposite"
    if min(x)>0 and min(y)>0 or max(x)<0 and max(y)<0:
        return "same"
    return "unstable"


def paired():
    """Use the displayed summary, then all displayed repeats as a stress test."""
    eyes = read("eyes")
    if len({(r["animal"],r["eye"]) for r in eyes})!=4:
        raise ValueError("Missing or repeated eye.")
    for r in eyes:
        base,end = int(r["w0"]),int(r["w10"])
        thickness = [pct(base+x,end+y) for x,y in product((-2,2),repeat=2)]
        for prefix,label in (("f","flicker"),("b","LA_b")):
            start,stop = (prefix+i for i in ("0","10"))
            values = [pct(r[start+a],r[stop+b]) for a,b in product("ab",repeat=2)]
            for key in (start,stop):
                mean = (Q(r[key+"a"])+Q(r[key+"b"]))/2
                if abs(Q(r[key])-mean)>Q("0.5"):
                    raise ValueError("Summary differs materially from repeat mean.")
            yield dict(animal=r["animal"],eye=r["eye"],response=label,
                       macula_change_um=end-base,macula_pct=fmt(pct(base,end)),
                       macula_pct_low=fmt(min(thickness)),macula_pct_high=fmt(max(thickness)),
                       week12_change_um=int(r["w12"])-base,
                       erg_pct=fmt(pct(r[start],r[stop])),repeat_pct_low=fmt(min(values)),
                       repeat_pct_high=fmt(max(values)),direction=comparison(thickness,values))


def feasible(ids,falls,w0,w1):
    """Return all (incident cases, incident among falls, terminal positive among falls)."""
    return {(len(b-a),len(falls&(b-a)),len(falls&b))
            for early,late in product(combinations(ids,w0),combinations(ids,w1))
            for a,b in [(set(early),set(late))]}


def bounds():
    by_block = defaultdict(list)
    for r in read("grades"):
        by_block[r["block"]].append(r)
    if len(by_block)!=2 or any(len(rows)!=3 for rows in by_block.values()):
        raise ValueError("Expected two blocks with three terminal right eyes each.")
    markers = defaultdict(dict)
    for r in read("incidence"):
        markers[r["feature"]][r["block"]] = r
    for day,week in ((30,5),(57,9)):
        for threshold in (Q("0.5"),Q("1")):
            for feature,rows in markers.items():
                joint = {(0,0,0)}
                falling = set()
                for block,eyes in by_block.items():
                    ids = {r["animal"] for r in eyes}
                    falls = {r["animal"] for r in eyes if Q(r[f"v{day}"])-Q(r["vLate"])>=threshold}
                    falling |= falls
                    early,late = int(rows[block][f"w{week}"]),int(rows[block]["w13"])
                    step = feasible(ids,falls,early,late)
                    joint = {tuple(x+y for x,y in zip(a,b)) for a,b in product(joint,step)}
                incident,new,end = zip(*joint)
                yield dict(day_start=day,week_start=week,min_fall=float(threshold),
                           feature=feature,eyes=6,falls=len(falling),
                           incident_min=min(incident),incident_max=max(incident),
                           fall_incident_min=min(new),fall_incident_max=max(new),
                           fall_terminal_min=min(end),fall_terminal_max=max(end))


def relative():
    """In each readout the scale is common across weeks. The zero is y0."""
    seen = defaultdict(lambda:defaultdict(dict))
    errors = defaultdict(list)
    for row in read("points"):
        name = row["readout"]
        heights = tuple(int(2*Q(row["y0"]))-2*int(row[f"dot{i}"].split(":")[1])
                        for i in (1,2,3))
        # Twice pixel heights avoid rounding the half-pixel axes.
        mean = Q(25*sum(heights))/(Q(row["y0"])-Q(row["y150"]))
        errors[name].append(abs(mean-int(row["printed_mean"])))
        seen[name][row["block"]][int(row["week"])] = heights
    for name,blocks in seen.items():
        yield name,blocks,max(errors[name])


def higher_sets(ids,heights,px,fellow=100):
    """All possible higher-ratio sets at the adverse and favourable reading extremes.

    fellow=80 gives a lower-bound scenario in which comparison-eye amplitude
    is allowed to drop 20%. Only its adverse extreme is used in the report.
    """
    low,high = set(),set()
    shift = px*2
    for a,b in product(permutations(heights[5]),permutations(heights[13])):
        pairs = list(zip(ids,a,b))
        low.add(frozenset(i for i,x,y in pairs if fellow*(y-shift)>100*(x+shift)))
        high.add(frozenset(i for i,x,y in pairs if fellow*(y+shift)>100*(x-shift)))
    return low,high


def triples():
    """For each feature separately, intersect higher ratios with falls and new findings."""
    features = {"HRM_SHRM":"material","photoreceptor_thinning_HRF":"photo",
                "EZ_IZ_RPE_disorganisation":"layers","ONL_thinning":"onl"}
    for name,blocks,error in relative():
        for px,threshold in product((2,0,4),(Q("0.5"),Q("1"))):
            result = dict(readout=name,margin_px=px,min_fall=float(threshold),
                          mean_error_max_pp=fmt(error),
                          check="flagged" if error>Q("1.5") else "pass")
            counts = defaultdict(int)
            for block,heights in blocks.items():
                eyes = [r for r in read("grades") if r["block"]==block]
                ids = [r["animal"] for r in eyes]
                falls = {r["animal"] for r in eyes if Q(r["v30"])-Q(r["vLate"])>=threshold}
                low,high = higher_sets(ids,heights,px)
                adverse,_ = higher_sets(ids,heights,px,fellow=80)
                counts["ratio_up_min"] += min(map(len,low))
                counts["ratio_up_max"] += max(map(len,high))
                for row in read("incidence"):
                    if row["block"]!=block:
                        continue
                    key = features[row["feature"]]
                    prior = combinations(ids,int(row["w5"]))
                    after = combinations(ids,int(row["w13"]))
                    incident = {(frozenset(b)-set(a))&falls for a,b in product(prior,after)}
                    counts[key+"_min"] += min(len(i&j) for i,j in product(incident,low))
                    counts[key+"_max"] += max(len(i&j) for i,j in product(incident,high))
                    if key=="onl":
                        counts["onl_absolute_min_if_fellow_ge_80pct"] += min(
                            len(i&j) for i,j in product(incident,adverse))
                        if max(map(len,incident))>0:
                            ratio = Q(max(heights[5])+2*px,min(heights[13])-2*px)
                            result["onl_block_drop_to_erase_pct"] = fmt(100*max(0,1-ratio))
            yield {**result,**counts}


def render(records):
    records = list(records)
    buf = StringIO(newline="")
    w = DictWriter(buf,fieldnames=list(records[0]),lineterminator="\n")
    w.writeheader()
    w.writerows(records)
    return buf.getvalue()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out",type=Path,help="Create a fresh results folder instead of checking frozen tables.")
    args = ap.parse_args()
    results = {"changes.csv":render(paired()),"bounds.csv":render(bounds()),
               "triple.csv":render(triples())}
    if args.out:
        args.out.mkdir()
        for name,data in results.items():
            with (args.out/name).open("x",encoding="utf8",newline="") as f:
                f.write(data)
    else:
        for name,data in results.items():
            if (HERE/name).read_text("utf8")!=data:
                raise SystemExit("Mismatch in "+name)
        print("PASS. Four linked eyes and a separate six-eye partial linkage check.")


if __name__=="__main__":
    main()
