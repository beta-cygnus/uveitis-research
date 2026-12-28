"""Independent aggregate replay of the fictional two-visit CSVs only."""

import argparse
import csv
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import sqlite3
import subprocess
import sys


def load_demo(root):
    db = sqlite3.connect(":memory:")
    fields = {
        "roster": "study animal eye",
        "scores": "study animal eye day scan vitreous disc vessel tissue structure",
        "views": "study animal eye day scan region visibility reason masked reader_a reader_b",
        "erg": "study animal eye day trace endpoint amplitude_uv quality",
    }

    def typed(key, x):
        if x == "":
            return None
        if key == "amplitude_uv":
            micro = Fraction(x)*1_000_000
            assert micro.denominator == 1
            return int(micro)
        if key in "day vitreous disc vessel tissue structure reader_a reader_b".split():
            return int(x)
        return x

    for name, cols in fields.items():
        with (root / "fictional" / (name+".csv")).open(encoding="ascii", newline="") as f:
            reader = csv.reader(f)
            keys = next(reader)
            assert keys == cols.split()
            pk = "study,animal,eye" + ("" if name == "roster" else ",day")
            db.execute(f"CREATE TABLE {name} ({','.join(keys)}, PRIMARY KEY({pk}))")
            for row in reader:
                db.execute(f"INSERT INTO {name} VALUES ({','.join('?'*len(keys))})",
                           [typed(k, v) for k, v in zip(keys, row, strict=True)])
    assert db.execute("SELECT count(*),count(distinct animal) FROM roster").fetchone() == (16,8)
    db.execute("ALTER TABLE erg ADD COLUMN recordability DEFAULT 'measured'")
    return db


# SQL NULL preserves an unknown test. Zero AND NULL gives a definite failure.
SQL = """
CREATE TEMP TABLE pairs AS
WITH joined AS (
 SELECT r.animal,
    CASE WHEN a.vitreous-b.vitreous >= :v THEN 'fall'
         WHEN a.vitreous+b.vitreous IS NULL THEN 'unknown' ELSE 'other' END AS vitreous,
    nullif(b.disc,5)+nullif(b.vessel,5)+nullif(b.tissue,5)
      -nullif(a.disc,5)-nullif(a.vessel,5)-nullif(a.tissue,5) AS three,
    nullif(b.structure,5)-nullif(a.structure,5) AS delta,
    5 IN (a.disc,b.disc,a.vessel,b.vessel,a.tissue,b.tissue,a.structure,b.structure) AS coded,
    'lost' IN (x.visibility,y.visibility) AS lost, x.reason AS rx, y.reason AS ry,
    CASE WHEN x.scan=a.scan AND y.scan=b.scan AND x.region=y.region THEN
         CASE WHEN x.visibility='clear' AND y.visibility IN ('lost','partial') THEN 'clear_to_impaired'
              WHEN y.visibility='clear' AND x.visibility IN ('lost','partial') THEN 'impaired_to_clear'
              WHEN x.visibility='clear' AND y.visibility='clear' THEN 'clear' END
         END AS comparable_view,
    CASE WHEN x.scan IS NULL OR y.scan IS NULL OR a.scan IS NULL OR b.scan IS NULL THEN 'missing'
         WHEN x.scan<>a.scan OR y.scan<>b.scan THEN 'mismatched_scan'
         WHEN 'lost' IN (x.visibility,y.visibility) THEN 'lost'
         WHEN x.region IS NULL OR y.region IS NULL OR x.region<>y.region THEN 'unmatched_field'
         WHEN x.visibility=y.visibility THEN CASE x.visibility WHEN 'partial' THEN 'both_partial' ELSE 'clear' END
         ELSE x.visibility || '_to_' || y.visibility END AS field,
    x.masked='yes' AND y.masked='yes' AS masked,
    y.reader_a-x.reader_a>=:s AS ra, y.reader_b-x.reader_b>=:s AS rb,
    CASE WHEN p.trace IS NULL OR q.trace IS NULL THEN 'missing'
         WHEN p.endpoint<>'DARK_B' OR q.endpoint<>'DARK_B' THEN 'other_endpoint'
         WHEN 'poor' IN (p.quality,q.quality) THEN 'poor'
         WHEN 'unknown' IN (p.quality,q.quality) THEN 'quality_unknown'
         WHEN 'nonrecordable' IN (p.recordability,q.recordability) THEN 'nonrecordable'
         WHEN p.amplitude_uv=0 THEN 'zero_baseline'
         WHEN 100*(p.amplitude_uv-q.amplitude_uv)>=:e*p.amplitude_uv THEN 'drop'
         ELSE 'no_drop' END AS recording
 FROM roster r
 LEFT JOIN scores a ON (r.study,r.animal,r.eye,7)=(a.study,a.animal,a.eye,a.day)
 LEFT JOIN scores b ON (r.study,r.animal,r.eye,14)=(b.study,b.animal,b.eye,b.day)
 LEFT JOIN views x ON (r.study,r.animal,r.eye,7)=(x.study,x.animal,x.eye,x.day)
 LEFT JOIN views y ON (r.study,r.animal,r.eye,14)=(y.study,y.animal,y.eye,y.day)
 LEFT JOIN erg p ON (r.study,r.animal,r.eye,7)=(p.study,p.animal,p.eye,p.day)
 LEFT JOIN erg q ON (r.study,r.animal,r.eye,14)=(q.study,q.animal,q.eye,q.day)
), panel AS (
 SELECT *, delta>=:s AS rise, three+delta AS four,
    CASE WHEN field<>'clear' THEN 'not_comparable' WHEN NOT masked THEN 'unmasked'
         WHEN ra+rb=2 THEN 'both_rise' WHEN ra+rb=1 THEN 'split'
         WHEN ra+rb=0 THEN 'neither' ELSE 'incomplete' END AS readers,
    CASE WHEN field='clear' AND masked THEN ra AND rb END AS accepted,
    CASE recording WHEN 'drop' THEN 1 WHEN 'no_drop' THEN 0 END AS qualified
 FROM joined)
SELECT *, rise AND accepted AS ok, rise AND accepted AND qualified AS joint FROM panel
"""


def exhaustive(db):
    # Assign binary report status, never invented grades. Delete whole mice.
    data = db.execute("SELECT animal,vitreous,ok FROM pairs").fetchall()
    mice = {x[0] for x in data}
    measured = [x for x in data if x[1] != "unknown"]
    unknown = sum(x[2] is None for x in measured)
    if unknown > 16 or len(data) != 16:
        raise ValueError("This check is only for the 16 fictional eyes.")
    contrasts = {animal: set() for animal in mice | {None}}
    counts = {"fall": [], "other": []}
    for fill in product([0,1], repeat=unknown):
        bits = iter(fill)
        fixed = [(m,v,next(bits) if y is None else y) for m,v,y in measured]
        for skip, outcomes in contrasts.items():
            rates = []
            for g in counts:
                selected = [y for m,v,y in fixed if m != skip and v == g]
                if skip is None:
                    counts[g].append(sum(selected))
                if selected:
                    rates.append(Fraction(sum(selected),len(selected)))
            if len(rates) == 2:
                outcomes.add(rates[0]-rates[1])
    def limits(s):
        return [str(min(s)),str(max(s))] if s else None
    result = dict(risk_difference=limits(contrasts.pop(None)), omit_animal_total=len(mice),
                  omit_animal_unavailable=sum(not s for s in contrasts.values()),
                  omit_animal_envelope=limits(set().union(*contrasts.values())))
    if result["risk_difference"] == ["-2/9","11/18"]:
        assert unknown == 6 and len(contrasts) == 8
        assert all(min(values) < 0 < max(values) for values in contrasts.values())
    for g, nums in counts.items():
        n = sum(v==g for _,v,_ in measured)
        result[g] = dict(n=n,min_yes=min(nums),max_yes=max(nums),
                         lower=str(Fraction(min(nums),n)) if n else None,
                         upper=str(Fraction(max(nums),n)) if n else None)
    return result


def replay(db, v, s, e):
    db.execute("DROP TABLE IF EXISTS pairs")
    db.execute(SQL, dict(v=v,s=s,e=e))
    def count(where="1"):
        return list(db.execute("SELECT count(*),count(distinct animal) FROM pairs WHERE "+where).fetchone())
    def categories(where, col, labels):
        return {z:count(f"({where}) AND {col}='{z}'") for z in labels.split()}
    def flags(where, col):
        return {z:count(f"({where}) AND {col} IS {val}")
                for z,val in zip(("yes","no","unresolved"),("1","0","NULL"))}
    row_counts = {x:db.execute("SELECT count(*) FROM "+x).fetchone()[0] for x in ("scores","views","erg")}
    statuses = [{k:dict.fromkeys(("good","poor","unknown"),0) for k in ("measured","nonrecordable","unavailable")}
                for _ in (7,14)]
    for day,state,quality,n in db.execute("SELECT day,recordability,quality,count(*) FROM erg GROUP BY 1,2,3"):
        statuses[(7,14).index(day)][state][quality] = n
    out = dict(schema="one-window-v2",trace_status=statuses,days=[7,14],rules=dict(v_drop=v,s_rise=s,erg_drop=e),
               roster=count(),source_rows=row_counts,absent_rows={x:32-y for x,y in row_counts.items()},
               source_code_5=count("coded"),independent_view_loss=count("lost"),
               impaired_reasons={z:count(f"'{z}' IN (rx,ry)") for z in ("media","detachment","technical","unknown")},
               sensitivity=exhaustive(db),vitreous={})
    readers = "not_comparable unmasked incomplete both_rise split neither"
    fields = "missing mismatched_scan lost unmatched_field partial_to_clear clear_to_partial both_partial clear"
    recordings = "missing other_endpoint poor quality_unknown nonrecordable zero_baseline drop no_drop"
    for g in ("fall","other","unknown"):
        w = f"vitreous='{g}'"
        out["vitreous"][g] = dict(
            roster=count(w),recorded_rise=flags(w,"rise"),
            clear_structural=flags(w+" AND field='clear'","rise"),views=categories(w,"field",fields),
            readers=categories(w,"readers",readers),on_recorded_rise=categories(w+" AND rise","readers",readers),
            corroboration=flags(w,"ok"),recordings=categories(w,"recording",recordings),
            recording_on_corroborated=categories(w+" AND ok","recording",recordings),
            corroborated_and_erg_drop=flags(w,"joint"))
    for name,col in [("fundus","four"),("without_structure","three")]:
        out[name] = {}
        for direction,clause in zip(("lower","stable","higher","unknown"),("<0","=0",">0"," IS NULL")):
            w = col+clause
            out[name][direction] = dict(roster=count(w),recorded_rise=count(w+" AND rise"),
                by_reader=categories(w+" AND rise","readers",readers),corroborated=count(w+" AND ok"),
                also_v_fall=count(w+" AND ok AND vitreous='fall'"),
                qualified_on_v=count(w+" AND ok AND vitreous='fall' AND recording IN ('drop','no_drop')"),
                all_three=count(w+" AND joint AND vitreous='fall'"))
            for k in ("clear", "impaired_to_clear", "clear_to_impaired"):
                selected = w+f" AND comparable_view='{k}'"
                out[name][direction][k+"_pairs"] = count(selected)
                out[name][direction][k+"_structural_pairs"] = count(selected+" AND delta IS NOT NULL")
                out[name][direction][k+"_rises"] = count(selected+" AND rise")
    return out


def check(path, source, db, thresholds):
    v,s,e = thresholds
    expected = replay(db,v,s,e)
    got = json.loads(subprocess.check_output([sys.executable,"-B",str(path/"report.py"),
                     str(source),"--days","7,14","--endpoint","DARK_B",
                     "--v-drop",str(v),"--s-rise",str(s),"--erg-drop",str(e)]))
    if expected != got:
        raise AssertionError([k for k in set(expected)|set(got) if expected.get(k)!=got.get(k)])
    z = expected["sensitivity"]
    print(thresholds,"contrast",z["risk_difference"],"omit",z["omit_animal_envelope"])
    return expected



def boundaries(path, original):
    # In-memory perturbations of the fictional CSVs exercise input checks separately.
    import importlib.util
    import io
    from unittest.mock import patch
    spec = importlib.util.spec_from_file_location("window_replay", path/"report.py")
    app = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(app)
    source = path/"fictional"
    opener = Path.open

    def changed(name, before, after):
        target = source/(name+".csv")
        raw = target.read_bytes().replace(b"\r\n", b"\n")
        assert raw.count(before.encode()) == 1
        altered = raw.replace(before.encode(), after.encode())
        def memory(f, *args, **kwargs):
            if f == target:
                return io.BytesIO(altered)
            return opener(f,*args,**kwargs)
        with patch.object(Path,"open",memory):
            return app.report(source,["7","14"],"DARK_B")

    for name,before,after in [
        ("roster","DEMO,M8,L","DEMO,M8,R"),
        ("scores","DEMO,M1,R,7","DEMO,m1,R,7"),
        ("scores","DEMO,M1,R,7","DEMO,M01,R,7"),
        ("scores","S1R14","S1L14"),
        ("views","S1R14","S1R7"),
        ("erg","T1L14","T1R14"),
        ("erg","DEMO,M8,L,14","OTHER,M8,L,14"),
        ("views","lost,detachment,yes,,","lost,detachment,yes,0,0"),
        ("scores","S1R7,3","S1R7,5"),
    ]:
        try:
            changed(name,before,after)
        except app.Problem:
            continue
        raise AssertionError("Invalid fictional record unexpectedly accepted")

    # All four code-5 cells becoming blank changes only source loss accounting.
    blank = changed("scores","S3L14,1,5,5,5,5","S3L14,1,,,,")
    assert blank == dict(original,source_code_5=[0,0])
    # A measured negative vote prevents unanimity despite an incomplete panel.
    failed = changed("views","S7L14,central,clear,none,yes,1,",
                             "S7L14,central,clear,none,yes,0,")
    other = failed["vitreous"]["other"]
    assert other["readers"]["incomplete"] == [1,1]
    assert other["corroboration"]["no"][0] == 3
    assert failed["sensitivity"]["risk_difference"] == ["-1/18","11/18"]
    # A one-millionth microvolt change crosses the exact 20% cutoff.
    above = changed("erg","T1R14,DARK_B,80,","T1R14,DARK_B,80.000001,")
    assert above["fundus"]["stable"]["all_three"] == [0,0]
    assert above["sensitivity"] == original["sensitivity"]
    print("Nine rejected inputs and three boundary checks passed.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--window",type=Path,default=Path(__file__).resolve().parent)
    path = parser.parse_args().window
    db = load_demo(path)
    result = check(path,path/"fictional",db,(1,1,20))
    assert result["sensitivity"]["risk_difference"] == ["-2/9","11/18"]
    assert result["sensitivity"]["omit_animal_envelope"] == ["-17/40","3/4"]
    for thresholds in [(2,1,21),(4,1,100),(1,1,1),(1,2,20)]:
        check(path,path/"fictional",db,thresholds)
    # Change only the known threshold-crossing trace in the fictional example.
    db.execute("UPDATE erg SET amplitude_uv=NULL, recordability='nonrecordable' WHERE trace='T1R14'")
    for quality,state in [("good","nonrecordable"),("unknown","quality_unknown"),("poor","poor")]:
        db.execute("UPDATE erg SET quality=? WHERE trace='T1R14'",(quality,))
        mutated = replay(db,1,1,20)
        assert mutated["trace_status"][1]["nonrecordable"][quality] == 1
        assert mutated["vitreous"]["fall"]["recording_on_corroborated"][state][0] >= 1
        assert mutated["fundus"]["stable"]["qualified_on_v"] == [0,0]
    db.close()
    print("Fictional example: all five complete JSON reports agree. Three recordability cases checked.")
    boundaries(path,result)


if __name__ == "__main__":
    main()
