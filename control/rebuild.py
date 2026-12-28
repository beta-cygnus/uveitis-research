"""Reconstruct the compact public-animal table from saved IMPC responses. No downloads."""
import argparse
from collections import defaultdict
import csv
from datetime import date
from hashlib import sha256
import io
import json
from pathlib import Path
from math import isfinite

HERE = Path(__file__).resolve().parent
MOUSE = ("external_sample_id", "sex", "biological_sample_group", "allele_accession_id",
         "zygosity", "litter_id", "gene_symbol")
SESSION = ("experiment_id", "age_in_days", "date_of_experiment", "metadata_group")
OUTCOMES = {"004": "dark_R", "007": "dark_L", "010": "light_R", "012": "light_L"}
EYE = {"017": "lens", "008": "cornea", "083": "vitreous", "022": "retina"}


def require(flag, reason):
    if not flag:
        raise ValueError(reason)


def observe(directory, label):
    raw = json.loads((directory / (label + ".json")).read_bytes())
    r = raw["response"]
    require(raw["responseHeader"]["status"] == 0 and r["start"] == 0 and
            len(r["docs"]) == r["numFound"], "Incomplete response " + label)
    snapshot = json.loads((HERE / "sources.json").read_text(encoding="utf8"))[label]
    canonical = sorted(r["docs"], key=lambda x: str(x.get("observation_id", x["parameter_stable_id"])))
    digest = sha256(json.dumps(canonical, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    require(len(canonical) == snapshot["rows"] and digest == snapshot["docs_sha256"],
            "Source snapshot changed " + label)
    return r["docs"]


def rank(keys, cases):
    """Keys deliberately omit the values of both eyes."""
    pool = defaultdict(list)
    for i, r in keys.items():
        if i not in cases:
            pool[r["date_of_experiment"], r["sex"]].append(i)
    out = {}
    for i in sorted(cases):
        r = keys[i]

        def order(j):
            q = keys[j]
            return (any(q.get(k) != r.get(k) for k in ("allele_accession_id", "zygosity")),
                    q["biological_sample_group"] != r["biological_sample_group"],
                    abs(q["age_in_days"] - r["age_in_days"]), j)

        out[i] = sorted(pool[r["date_of_experiment"], r["sex"]], key=order)[:2]
    return out


def components(row, names):
    return tuple(row.get(k) for k in names)


def pivot(rows, fields):
    """Preserve procedure, side, session and missing values. Reject duplicates."""
    result, seen = {}, set()
    for x in rows:
        sid, oid = x["specimen_id"], x["observation_id"]
        require(sid and oid and oid not in seen and x["external_sample_id"] and
                x["experiment_id"], "Missing or repeated source key")
        seen.add(oid)
        proc = x["procedure_stable_id"]
        if fields == OUTCOMES:
            require(proc == "JAX_ERG_003", "ERG version")
            require(isfinite(x["data_point"]), "Nonfinite response")
        else:
            require(proc in {"IMPC_EYE_001", "IMPC_EYE_003"} and x["category"], "Eye version")
        par = x["parameter_stable_id"]
        number = par.split("_")[-2]
        require(par == proc[:-3] + number + "_001" and number in fields, "Parameter")
        key = fields[number]
        first, values = result.setdefault(sid, (x, {}))
        require(key not in values and proc == first["procedure_stable_id"] and
                components(first, MOUSE + SESSION) == components(x, MOUSE + SESSION), "Inconsistent pair")
        values[key] = x["data_point"] if fields == OUTCOMES else x["category"]
    for field in ("external_sample_id", "experiment_id"):
        require(len({v[0][field] for v in result.values()}) == len(result), "Nonunique " + field)
    return result


def assemble(d):
    frame = observe(d, "v3erg-keys")
    keys = {x["specimen_id"]: x for x in frame}
    require(len(keys) == len(frame) == 5321 and all("data_point" not in x for x in frame),
            "Frame differs from the design")
    for r in observe(d, "dictionary"):
        label = OUTCOMES[r["parameter_stable_id"].split("_")[-2]]
        want = label[-1] + "E-b (uV) [" + ("Scotopic" if label.startswith("dark") else "Photopic") + "]"
        require(r["unit_x"] == "uV" and r["parameter_name"] == want, "Units or laterality changed")
    unilateral = observe(d, "opacities")
    require(len(unilateral) == 3115 and all(x["category"] in {"present left eye", "present right eye"}
                                          for x in unilateral), "Exposure query")
    cases = keys.keys() & {x["specimen_id"] for x in unilateral}
    require(sum(x["specimen_id"] in cases for x in unilateral) == 281 and len(cases) == 269, "Case roster")
    vitreous = observe(d, "vitreous")
    require(len(vitreous) == 20 and not keys.keys() & {x["specimen_id"] for x in vitreous},
            "Abnormal vitreous overlap changed")
    matches = rank(keys, cases)
    encoded = json.dumps(matches, sort_keys=True).encode()
    require(sha256(encoded).hexdigest() == "8cf85fc16cc11e41c4c148dc9adc39c3df392431f5d2089b0d0c0da8bacacbd4",
            "Candidate order changed")
    selected = cases | {j for m in matches.values() for j in m}
    raw = [x for n in range(0, len(selected), 65) for x in observe(d, "matched-" + str(n))]
    require(len(raw) == len({x["observation_id"] for x in raw}) == 5482, "Selected records changed")
    exam = pivot([x for x in raw if "category" in x], EYE)
    initial = [x for x in raw if "data_point" in x]
    require(set(pivot(initial, OUTCOMES)) == selected and exam.keys() <= selected, "Selected roster")
    all_erg = [x for field in OUTCOMES for x in observe(d, "reserved-" + field)]
    source = {x["observation_id"]: x for x in all_erg}
    require(len(source) == 20151 and all(source.get(x["observation_id"]) == x for x in initial),
            "ERG data disagree between pulls")
    for i, r in keys.items():
        v = source[r["observation_id"]]
        require(v["specimen_id"] == i and v["parameter_stable_id"] == "JAX_ERG_012_001" and
                components(v, MOUSE + SESSION) == components(r, MOUSE + SESSION), "Frame mismatch")
    outcomes = pivot(all_erg, OUTCOMES)
    require(len(outcomes) == 5362 and keys.keys() <= outcomes.keys(), "Outside-frame count")
    rows = []
    for i in sorted(keys):
        rec, values = outcomes[i]
        item = dict(mouse=i, sex=rec["sex"], group=rec["biological_sample_group"],
                    allele=rec.get("allele_accession_id", ""), zygosity=rec["zygosity"],
                    litter=rec.get("litter_id", ""), day=rec["date_of_experiment"][:10],
                    age=rec["age_in_days"], role="case" if i in cases else
                    ("candidate" if i in selected else "held"))
        for field in ("proc", "eye_day", "gap", *EYE.values(), *OUTCOMES.values()):
            item[field] = ""
        if i in exam:
            e, signs = exam[i]
            gap = rec["age_in_days"] - e["age_in_days"]
            require(components(rec, MOUSE) == components(e, MOUSE), "Identity mismatch")
            require(gap == (date.fromisoformat(item["day"]) -
                            date.fromisoformat(e["date_of_experiment"][:10])).days, "Age discrepancy")
            item.update(proc=e["procedure_stable_id"], eye_day=e["date_of_experiment"][:10], gap=gap)
            item.update(signs)
        item.update(values)
        rows.append(item)
    stream = io.StringIO()
    w = csv.DictWriter(stream, list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return stream.getvalue(), encoded


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--write", action="store_true", help="write designated animal derivative and candidate order")
    args = parser.parse_args()
    table, m = assemble(args.directory)
    if args.write:
        (HERE / "mice.csv").write_text(table, encoding="utf-8", newline="\n")
        (args.directory / "matches.json").write_bytes(m)
    require((HERE / "mice.csv").read_text(encoding="utf8") == table, "Derived table changed")
    print("Verified 5,321 animals and 5,482 selected observations", sha256(table.encode()).hexdigest())
