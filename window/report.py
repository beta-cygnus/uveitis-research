"""Describe two preselected adjacent visits in an authorized local animal archive."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import json
from pathlib import Path
import re
import sys

SPEC = {
    "roster": "study,animal,eye",
    "scores": "study,animal,eye,day,scan,vitreous,disc,vessel,tissue,structure",
    "views": "study,animal,eye,day,scan,region,visibility,reason,masked,reader_a,reader_b",
    "erg": "study,animal,eye,day,trace,endpoint,amplitude_uv,quality",
}
TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,39}")
DAY = re.compile(r"0|[1-9][0-9]{0,5}")
AMPLITUDE = re.compile(r"(?:0|[1-9][0-9]{0,7})(?:\.[0-9]{1,6})?")
DOMAINS = ("disc", "vessel", "tissue", "structure")
VIEW_STATES = ("missing", "mismatched_scan", "lost", "unmatched_field",
               "partial_to_clear", "clear_to_partial", "both_partial", "clear")
READER_STATES = ("not_comparable", "unmasked", "incomplete", "both_rise", "split", "neither")
ERG_STATES = ("missing", "other_endpoint", "poor", "quality_unknown", "nonrecordable", "zero_baseline", "drop", "no_drop")
GROUPS = ("fall", "other", "unknown")
DIRECTIONS = ("lower", "stable", "higher", "unknown")
MAX_BYTES = 6_000_000
MAX_EYES = 25_000


class Problem(ValueError):
    """Do not embed record values, paths or identifiers in errors."""


def check(ok, note):
    if not ok:
        raise Problem(note)


def read(folder, name):
    f = folder / (name+".csv")
    if name in ("views", "erg") and not f.exists():
        return
    check(f.is_file() and not f.is_symlink(), name+" needs an ordinary CSV file.")
    with f.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    check(len(raw) <= MAX_BYTES, name+" file too large.")
    raw = raw.replace(b"\r\n",b"\n")
    check(raw.isascii() and b"\r" not in raw, name+" requires ASCII and ordinary line endings.")
    lines = raw.decode().removesuffix("\n").split("\n")
    header = SPEC[name]
    if name == "erg" and lines[0] == header+",recordability":
        header += ",recordability"
    check(lines[0] == header, name+" header mismatch.")
    header = header.split(",")
    check(len(lines) <= 2*MAX_EYES+1, name+" row limit exceeded.")
    for n,line in enumerate(lines[1:],2):
        parts = line.split(",")
        check(len(header)==len(parts), f"{name} row {n} field count.")
        yield n, dict(zip(header,parts,strict=True))


def valid_row(name, row, loc):
    def code(key):
        return bool(TOKEN.fullmatch(row[key]))

    def grade(key, cap):
        return not row[key] or (len(row[key])==1 and row[key].isdigit() and int(row[key])<=cap)

    check(code("study") and code("animal") and row["eye"] in ("L","R"),loc+"invalid eye key.")
    if name=="roster":
        return
    check(DAY.fullmatch(row["day"]),loc+"invalid day.")
    if name=="scores":
        check(grade("vitreous",4) and all(grade(k,5) for k in DOMAINS),loc+"invalid grade.")
        check(code("scan") or (not row["scan"] and not any(row[k] for k in DOMAINS)),
              loc+"missing or malformed fundus image key.")
    elif name=="views":
        check(code("scan") and (code("region") or row["region"]==""),loc+"invalid image or field key.")
        v, r = row["visibility"], row["reason"]
        check((v=="clear" and r=="none") or (v in ("partial","lost") and
            r in ("media","detachment","technical","unknown")),loc+"inconsistent visibility and reason.")
        check(row["masked"] in ("yes","no","unknown") and grade("reader_a",4) and grade("reader_b",4),
              loc+"invalid reader fields.")
        check(v!="lost" or not (row["reader_a"] or row["reader_b"]),loc+"lost view cannot have a reread grade.")
    else:
        state = row.get("recordability", "measured")
        amplitude = row["amplitude_uv"]
        check(code("trace") and code("endpoint") and row["quality"] in ("good","poor","unknown")
              and ((state=="measured" and AMPLITUDE.fullmatch(amplitude))
                   or (state=="nonrecordable" and amplitude=="")
                   or (state=="unavailable" and amplitude=="" and row["quality"]!="good")),loc+"invalid recording.")


def load(folder, days):
    check(len(days)==2 and all(DAY.fullmatch(x) for x in days) and int(days[0])<int(days[1]),
          "Specify two consecutive scheduled days in increasing order.")
    roster, tables, identifiers = set(), {}, {"trace":{}, "scan":{}}
    study = None
    for name in SPEC:
        table = {}
        for n,row in read(folder,name):
            loc = f"{name} row {n} "
            valid_row(name,row,loc)
            key = (row["animal"],row["eye"])
            if study is None:
                study = row["study"]
            check(row["study"]==study,loc+"mixed studies.")
            if name=="roster":
                check(key not in roster,loc+"duplicate eye.")
                roster.add(key)
                continue
            check(key in roster and row["day"] in days,loc+"outside roster or schedule.")
            slot = key+(row["day"],)
            check(slot not in table,loc+"duplicate eye and visit.")
            for field,seen in identifiers.items():
                token = row.get(field)
                if token:
                    check(seen.setdefault(token,slot)==slot,loc+"acquisition reused across eyes or dates.")
            table[slot] = row
        if name=="roster":
            check(0<len(roster)<=MAX_EYES,"Provide a nonempty eligible eye roster within the limit.")
        else:
            tables[name]=table
    return roster,tables


def measured(x):
    return x is not None and x!="" and x!="5"


def grade_pair(data, k):
    return all(measured(r.get(k)) for r in data)


def change(data, k):
    return int(data[1][k])-int(data[0][k])


def trend(data, keys):
    if not all(grade_pair(data,k) for k in keys):
        return "unknown"
    diff = sum(change(data,k) for k in keys)
    return "lower" if diff<0 else "higher" if diff>0 else "stable"


def field(scores, views):
    if not all(views) or not all(r.get("scan") for r in scores):
        return "missing"
    if any(a["scan"]!=b["scan"] for a,b in zip(scores,views)):
        return "mismatched_scan"
    a,b = views
    if "lost" in (a["visibility"],b["visibility"]):
        return "lost"
    if not a["region"] or a["region"]!=b["region"]:
        return "unmatched_field"
    return {("partial","clear"):"partial_to_clear", ("clear","partial"):"clear_to_partial",
            ("partial","partial"):"both_partial", ("clear","clear"):"clear"}[a["visibility"],b["visibility"]]


def comparison_view(views, state):
    # The original field flag "lost" precedes the region check. Require a
    # confirmed common region even there. This flag never qualifies a reader.
    if state in ("missing", "mismatched_scan"):
        return None
    a,b = views
    if not a["region"] or a["region"]!=b["region"]:
        return None
    if state=="clear":
        return "clear"
    if a["visibility"]=="clear":
        return "clear_to_impaired"
    if b["visibility"]=="clear":
        return "impaired_to_clear"
    return None


def readers(views, state, rise):
    if state!="clear":
        return "not_comparable"
    if any(r["masked"]!="yes" for r in views):
        return "unmasked"
    if not all(grade_pair(views,k) for k in ("reader_a","reader_b")):
        return "incomplete"
    n = sum(change(views,k)>=rise for k in ("reader_a","reader_b"))
    return ("neither","split","both_rise")[n]


def response(erg, endpoint, pct):
    if not all(erg):
        return "missing"
    if any(x["endpoint"]!=endpoint for x in erg):
        return "other_endpoint"
    if any(x["quality"]=="poor" for x in erg):
        return "poor"
    if any(x["quality"]=="unknown" for x in erg):
        return "quality_unknown"
    if any(x.get("recordability")=="nonrecordable" for x in erg):
        return "nonrecordable"
    a,b = (Fraction(r["amplitude_uv"]) for r in erg)
    if not a:
        return "zero_baseline"
    return "drop" if 100*b<=(100-pct)*a else "no_drop"


def test(assessment, yes, no):
    if assessment==yes:
        return True
    return False if assessment in no else None


def conjunction(*flags):
    if False in flags:
        return False
    return None if None in flags else True


def classify(key, days, tables, v_drop, s_rise, erg_drop, endpoint):
    pairs = {k:[table.get(key+(day,),{}) for day in days] for k,table in tables.items()}
    scores, views, erg = (pairs[k] for k in ("scores","views","erg"))
    v = ("fall" if change(scores,"vitreous")<=-v_drop else "other") if grade_pair(scores,"vitreous") else "unknown"
    s = change(scores,"structure")>=s_rise if grade_pair(scores,"structure") else None
    f = field(scores,views)
    r = readers(views,f,s_rise)
    e = response(erg,endpoint,erg_drop)
    a = test(r,"both_rise",("split","neither"))
    if r=="incomplete" and any(grade_pair(views,k) and change(views,k)<s_rise
                               for k in ("reader_a","reader_b")):
        # A completed negative reader rules out unanimity even if the other is missing.
        a = False
    z = test(e,"drop",("no_drop",))
    # Administrative sensitivity only. A negative completed component excludes
    # the conjunction. An unresolved component cannot make a positive by itself.
    corroborated = conjunction(s,a)
    return dict(animal=key[0], v=v, total=trend(scores,DOMAINS), without_s=trend(scores,DOMAINS[:3]),
                view=f, comparison_view=comparison_view(views,f),
                reader=r, recording=e, measured_rise=s, reread_rise=a, corroborated=corroborated,
                erg_drop=z, joint=conjunction(corroborated,z),
                source_lost=any(x.get(k)=="5" for x in scores for k in DOMAINS),
                score_rows=sum(map(bool,scores)), view_rows=sum(map(bool,views)), erg_rows=sum(map(bool,erg)),
                view_loss=any(r.get("visibility")=="lost" for r in views),
                loss_causes={r["reason"] for r in views if r.get("visibility") in ("partial","lost")})


def count(rows):
    group = [r["animal"] for r in rows]
    return [len(group),len(set(group))]


def tally(rows, key, categories):
    return {v:count(r for r in rows if r[key]==v) for v in categories}


def flags(rows, key):
    return {label:count(r for r in rows if r[key] is val)
            for label,val in (("yes",True),("no",False),("unresolved",None))}


def group(rows):
    rising = [r for r in rows if r["measured_rise"] is True]
    both = [r for r in rows if r["corroborated"] is True]
    return dict(roster=count(rows), recorded_rise=flags(rows,"measured_rise"),
                clear_structural=flags([r for r in rows if r["view"]=="clear"],"measured_rise"),
                views=tally(rows,"view",VIEW_STATES), readers=tally(rows,"reader",READER_STATES),
                on_recorded_rise=tally(rising,"reader",READER_STATES),
                corroboration=flags(rows,"corroborated"), recordings=tally(rows,"recording",ERG_STATES),
                recording_on_corroborated=tally(both,"recording",ERG_STATES),
                corroborated_and_erg_drop=flags(rows,"joint"))


def by_sum(rows, name):
    out = {}
    for category in DIRECTIONS:
        block = [r for r in rows if r[name]==category]
        rises = [r for r in block if r["measured_rise"] is True]
        fields = {}
        for kind in ("clear", "impaired_to_clear", "clear_to_impaired"):
            pairs = [r for r in block if r["comparison_view"]==kind]
            fields[kind+"_pairs"] = count(pairs)
            fields[kind+"_structural_pairs"] = count(r for r in pairs if r["measured_rise"] is not None)
            fields[kind+"_rises"] = count(r for r in pairs if r["measured_rise"] is True)
        out[category] = dict(roster=count(block), recorded_rise=count(rises),
                             **fields,
                             by_reader=tally(rises,"reader",READER_STATES),
                             corroborated=count(r for r in rises if r["corroborated"]),
                             also_v_fall=count(r for r in block if r["corroborated"] and r["v"]=="fall"),
                             qualified_on_v=count(r for r in block if r["corroborated"] and r["v"]=="fall"
                                                  and r["erg_drop"] is not None),
                             all_three=count(r for r in block if r["joint"] and r["v"]=="fall"))
    return out


def contrast(rows):
    # Each eye contributes once. A mouse may contribute to both strata.
    def vector():
        return {g:Counter() for g in GROUPS[:2]}
    all_counts, animal = vector(), defaultdict(vector)
    for r in rows:
        g = r["v"]
        single = animal[r["animal"]]
        if g!="unknown":
            for c in (all_counts[g], single[g]):
                c["n"]+=1
                c["lo"]+=int(r["corroborated"] is True)
                c["hi"]+=int(r["corroborated"] is not False)

    def limits(skip):
        p,q = (all_counts[g]-skip[g] for g in GROUPS[:2])
        if not p["n"] or not q["n"]:
            return None
        return (Fraction(p["lo"],p["n"])-Fraction(q["hi"],q["n"]),
                Fraction(p["hi"],p["n"])-Fraction(q["lo"],q["n"]))

    diff = limits(vector())
    deleted = [limits(a) for a in animal.values()]
    ok = [z for z in deleted if z is not None]
    result = {"risk_difference":list(map(str,diff)) if diff else None,
              "omit_animal_total":len(animal), "omit_animal_unavailable":len(deleted)-len(ok),
              "omit_animal_envelope":[str(min(x[0] for x in ok)),str(max(x[1] for x in ok))] if ok else None}
    for g,c in all_counts.items():
        n = c["n"]
        result[g] = dict(n=n, min_yes=c["lo"], max_yes=c["hi"],
                         lower=str(Fraction(c["lo"],n)) if n else None,
                         upper=str(Fraction(c["hi"],n)) if n else None)
    return result


def report(folder, days, endpoint, v_drop=1, s_rise=1, erg_drop=20):
    check(TOKEN.fullmatch(endpoint),"Supply a single valid ERG endpoint code.")
    for x,cap in ((v_drop,4),(s_rise,4),(erg_drop,100)):
        check(type(x) is int and 1<=x<=cap,"Invalid change threshold.")
    roster,tables = load(Path(folder),days)
    check(endpoint != "NONE" or not tables["erg"],
          "Choose an ERG endpoint. NONE is only for archives without ERG rows.")
    rows = [classify(key,days,tables,v_drop,s_rise,erg_drop,endpoint) for key in sorted(roster)]
    # Cross-tabulate original ERG rows independently of pair-level exclusions.
    recorded = Counter((r["day"],r.get("recordability","measured"),r["quality"])
                       for r in tables["erg"].values())
    traces = [{state:{quality:recorded[d,state,quality] for quality in ("good","poor","unknown")}
               for state in ("measured","nonrecordable","unavailable")} for d in days]
    return dict(schema="one-window-v2", trace_status=traces, days=list(map(int,days)),
                rules=dict(v_drop=v_drop,s_rise=s_rise,erg_drop=erg_drop),
                roster=count(rows), source_rows={k:len(t) for k,t in tables.items()},
                absent_rows={k:2*len(roster)-len(t) for k,t in tables.items()},
                source_code_5=count(r for r in rows if r["source_lost"]),
                independent_view_loss=count(r for r in rows if r["view_loss"]),
                impaired_reasons={v:count(r for r in rows if v in r["loss_causes"])
                                  for v in ("media","detachment","technical","unknown")},
                fundus=by_sum(rows,"total"), without_structure=by_sum(rows,"without_s"),
                vitreous={v:group([r for r in rows if r["v"]==v]) for v in GROUPS},
                sensitivity=contrast(rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("folder",type=Path)
    parser.add_argument("--days",required=True,help="Adjacent days in original schedule, e.g. 7,14")
    parser.add_argument("--endpoint",required=True,help="Prespecified acquisition and wave code, e.g. DARK_B")
    parser.add_argument("--v-drop",type=int,default=1)
    parser.add_argument("--s-rise",type=int,default=1)
    parser.add_argument("--erg-drop",type=int,default=20)
    args = parser.parse_args()
    try:
        result = report(args.folder,args.days.split(","),args.endpoint,args.v_drop,args.s_rise,args.erg_drop)
    except Problem as exc:
        print(str(exc),file=sys.stderr)
        return 2
    except OSError:
        print("Cannot read the local files.",file=sys.stderr)
        return 2
    print(json.dumps(result,indent=2,sort_keys=True))
    return 0


if __name__=="__main__":
    sys.exit(main())
