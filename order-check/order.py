"""Read-only crosswalk of public mouse ERG archives. Stdlib Python 3.10+."""
import argparse
import csv
from datetime import date, timedelta
import hashlib
import json
import math
from pathlib import Path
from statistics import median
import sys
from xml.etree import ElementTree as ET
import zipfile


HERE = Path(__file__).resolve().parent
START, END = "2019-06-11", "2022-01-26"
PAPERS = {
    "Scotopic": "a17deb9cba32548a5ee590549aaee0712e5c194edd98de7240351804bd315e08",
    "Photopic": "ab6aaa4b28989b97b928d58351b4c32c7902f0cfcf8efca843951d17fb76fd29",
}
HEADER = "mode,subset,mice,right_lower,equal,left_lower,median_right_over_left,recording_dates".split(",")


def check(ok, why):
    if not ok:
        raise ValueError(why)


def worksheet(path):
    """Parse a pinned worksheet. Skip note contents and never display row values."""
    protected = "OutputsDual Eye:Comments"
    wanted = {"Mouse ID", "Animal ID", "Date of Test", "Date of Birth", "Sex",
              "LEBP", "REBP", "LEBS", "REBS", "Status", "Dual Eye:L-blind",
              "Dual Eye:R-blind", protected}
    with zipfile.ZipFile(path) as book:
        strings = ["".join(n.itertext()) for n in ET.fromstring(book.read("xl/sharedStrings.xml"))]
        fields = {}
        with book.open("xl/worksheets/sheet1.xml") as sheet:
            for _, row in ET.iterparse(sheet):
                if not row.tag.endswith("}row"):
                    continue
                data = {}
                for cell in row:
                    col = cell.get("r").rstrip("0123456789")
                    key = fields.get(col) if fields else col
                    value = cell.findtext("{*}v")
                    if value is None or (fields and key not in wanted):
                        continue
                    if key == protected:
                        data[key] = True
                    else:
                        data[key] = strings[int(value)] if cell.get("t") == "s" else value
                if not fields:
                    fields = data
                    check(wanted - {"LEBP", "REBP", "LEBS", "REBS"} <= set(fields.values()),
                          "Unexpected workbook header")
                elif data:
                    yield data
                row.clear()


def publication(folder, mode):
    path = folder / (mode + "_ready_for_analysis.xlsx")
    check(hashlib.sha256(path.read_bytes()).hexdigest() == PAPERS[mode], "Changed paper source")
    pairs, comments = {}, 0
    for row in worksheet(path):
        k = row["Mouse ID"]
        check(k == row["Animal ID"] and k and k not in pairs, "Mouse key problem")
        day = int(float(row["Date of Test"]))
        day_iso = (date(1899, 12, 30) + timedelta(days=day)).isoformat()
        age = day - int(float(row["Date of Birth"]))
        b = tuple(float(row[side + "EB" + mode[0]]) for side in "RL")
        check(all(0 < x < math.inf for x in b), "Invalid amplitude")
        check(row["Status"] == "Complete" and not any(row.get("Dual Eye:" + s + "-blind")
              for s in "LR"), "Check status fields again")
        comments += bool(row.get("OutputsDual Eye:Comments"))
        pairs[k] = (day_iso, b, age, row["Sex"].lower())
    days = [v[0] for v in pairs.values()]
    check((min(days), max(days)) == (START, END), "Coverage changed")
    check((len(pairs), comments) == ((4160, 1398) if mode == "Scotopic" else (4069, 1413)),
          "Paper row count changed")
    return pairs


def impc(folder):
    raw = json.loads((folder / "matches.json").read_bytes())
    excluded = set(raw) | {k for seq in raw.values() for k in seq}
    check(len(raw) == 269 and len(excluded) == 726, "Exclusions changed")
    keys, external, values = {}, {}, {}
    for code, count in zip(("004", "007", "010", "012"), (4748, 4761, 5321, 5321)):
        src = json.loads((folder / f"reserved-{code}.json").read_bytes())
        data = src["response"]
        check(src["responseHeader"]["status"] == data["start"] == 0 and
              len(data["docs"]) == data["numFound"] == count, "IMPC coverage changed")
        values[code] = {}
        for row in data["docs"]:
            check(row["procedure_stable_id"] == "JAX_ERG_003" and
                  row["parameter_stable_id"] == "JAX_ERG_" + code + "_001", "Wrong parameter")
            sid, k = row["specimen_id"], row["external_sample_id"]
            identity = (sid, row["date_of_experiment"][:10], row["experiment_id"],
                        row["age_in_days"], row["sex"])
            check(keys.setdefault(k, identity) == identity and external.setdefault(sid, k) == k
                  and k not in values[code], "Inconsistent ID, session or duplicate side")
            x = row["data_point"]
            check(0 < x < math.inf, "Invalid IMPC amplitude")
            values[code][k] = x
    dropped = {external[s] for s in excluded}
    check(len(keys) == 5362 and dropped <= values["012"].keys(), "Sampling frame changed")
    return keys, values, dropped


def replay(impc_path, paper_path):
    keys, values, dropped = impc(impc_path)
    eligible = values["012"].keys() - dropped
    common = eligible.intersection(*(v.keys() for v in values.values()))
    records = []
    for mode, right, left in (("Scotopic", "004", "007"), ("Photopic", "010", "012")):
        dark = mode == "Scotopic"
        pub = publication(paper_path, mode)
        pairs = {k: (values[right][k], values[left][k]) for k in
                 values[left].keys() & values[right].keys()}
        overlap = pairs.keys() & pub.keys()
        matched = {k for k in overlap if pub[k][0] == keys[k][1]}
        gaps = [(date.fromisoformat(pub[k][0]) - date.fromisoformat(keys[k][1])).days
                for k in overlap - matched]
        check((len(overlap), gaps) == ((3767, []) if dark else (3692, [2, 2])),
              "Changed ID/time overlap")
        check(all(pub[k][2:] == keys[k][3:] for k in matched), "Matched age or sex differs")
        check(all(pub[k][1] == pairs[k] for k in matched), "Amplitude disagreement")
        check(sum(pub[k][1] == pairs[k][::-1] for k in matched) == (3 if dark else 0),
              "Unexpected reversal agreement")
        check(all(pairs[k] == pub[k][1] for k in overlap - matched), "Date exceptions changed")

        def tally(label, subset, paper=False):
            b = [pub[k][1] if paper else pairs[k] for k in subset]
            days = {pub[k][0] if paper else keys[k][1] for k in subset}
            records.append(list(map(str, (mode, label, len(b), sum(r < l for r, l in b),
                            sum(r == l for r, l in b), sum(r > l for r, l in b),
                            f"{median(r / l for r, l in b):.6f}", len(days)))))

        tally("paper", pub, True)
        tally("paper_outside_exact_match", pub.keys() - matched, True)
        tally("IMPC", pairs)
        tally("exact_match", matched)
        held = eligible & pairs.keys()
        recent = {k for k in pairs if keys[k][1] > END}
        check(min(keys[k][1] for k in pairs) == START and
              max(keys[k][1] for k in pairs) == "2026-07-21", "Changed IMPC dates")
        tally("held", held)
        tally("held_during", held - recent)
        tally("held_during_linked", held & matched)
        tally("held_during_unlinked", held - recent - matched)
        tally("held_later", held & recent)
        tally("held_both_modes", common)
        tally("held_both_modes_later", common & recent)
        tally("all_except_726", pairs.keys() - dropped)
        tally("all_except_726_later", (pairs.keys() - dropped) & recent)
    return records


def verify(table):
    check(len(table) == 26, "Missing rows")
    for mode in PAPERS:
        rows = {k: tuple(map(int, v[:4])) for m, k, *v in table if m == mode}
        check(len(rows) == 13 and all(x[0] == sum(x[1:]) for x in rows.values()),
              "Invalid direction counts")
        for total, a, b in (("paper", "exact_match", "paper_outside_exact_match"),
                            ("held", "held_during", "held_later"),
                            ("held_during", "held_during_linked", "held_during_unlinked")):
            check(rows[total] == tuple(x + y for x, y in zip(rows[a], rows[b])), "Count imbalance")
        check(rows["held_both_modes"][0] == 4035 and rows["held_both_modes_later"][0] == 348,
              "Paired denominator changed")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--impc", type=Path)
    ap.add_argument("--paper", type=Path)
    args = ap.parse_args()
    if bool(args.impc) != bool(args.paper):
        ap.error("Supply both source directories or neither")
    with (HERE / "order.csv").open(newline="", encoding="utf8") as src:
        reader = csv.reader(src)
        check(next(reader) == HEADER, "Header mismatch")
        observed = list(reader)
    verify(observed)
    if args.impc:
        check(replay(args.impc, args.paper) == observed, "Source replay differs")
        print("PASS published and IMPC source linkage, side and date checks, 26 aggregate rows")
    else:
        print("PASS aggregate count checks only. Supply --impc and --paper for full source replay.")
