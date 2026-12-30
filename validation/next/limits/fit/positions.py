"""One section vs a different section in prior sparse OCT counts.
Nicholson and Ward (2023), doi:10.5523/bris.ypfrg4sz8jwi2ehjqjubbq526.
Non-Commercial Government Licence v2.0. No external connections or raw images.
"""
import argparse
import csv
import hashlib
import io
from collections import defaultdict
from itertools import combinations, permutations
from pathlib import Path

HERE = Path(__file__).resolve().parent
GRID = tuple(range(56, 457, 40))
DISPUTED = {"TX12-C1", "TX12-C2", "TX12-E4", "TX13-B3"}
COLS = ["mouse", "eye", "day", "sample", *[f"n{i}" for i in GRID], "flagged"]
INVENTORY = "5ce6dcf4d10c7033943bcced7c77ea996cd6e67897c248af8c001aed13c2b2c0"
SCANS = "ed2a0fa2ccf0fbc56b32db6d35cc18671f1ded7988f4ac06dad1a05ff226522a"
VISITS = "15621e4ee6cdce8c0944a30f82ba459023874ad3dfdf3fc4e28e6e61fc924064"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def read(path, digest):
    text = path.read_text(encoding="utf8")
    need(hashlib.sha256(text.encode()).hexdigest() == digest, "source version mismatch")
    return list(csv.DictReader(io.StringIO(text)))


def table(rows):
    out = io.StringIO(newline="")
    csv.writer(out, lineterminator="\n").writerows(rows)
    return out.getvalue()


def key(r):
    return r["mouse"], r["eye"], int(r["day"])


def rebuild(base):
    """All direct folder labels, retaining only counts on the original eleven positions."""
    inventory = read(base/"OCT-Pilot/data/inventory.csv", INVENTORY)
    scans = read(base/"Bristol-Models/foci/data/scans.csv", SCANS)
    volumes = {key(r): {} for r in inventory}
    samples = {}
    for r in scans:
        i = int(r["position"])
        if i not in GRID:
            continue
        k = key(r)
        n = int(r["n"])
        qc = int(r["qc_pass"])
        need(i not in volumes[k] and samples.setdefault(k, r["arm"]) == r["arm"],
             "duplicate record or sample")
        need(qc == (float(r["weak_fraction"]) <= .25)
             and n == len(r["peaks_xy_score"].split()), "QC or count differs")
        volumes[k][i] = (n, qc)
    rows = [COLS]
    for k, value in sorted(volumes.items()):
        if value:
            need(sorted(value) == list(GRID), "incomplete grid")
            rows.append([*k, samples[k], *(value[i][0] for i in GRID),
                         " ".join(str(i) for i in GRID if not value[i][1])])
        else:
            rows.append([*k, "unmeasured", *([""]*(len(GRID)+1))])
    return table(rows)


def indicators(x, y, accepted):
    fields = set()
    if len(accepted) == 11:
        fields.add("all11_pass")
        if any(x.values()) and any(y.values()):
            fields.add("all11_some_positive_each_date")
    # Could choosing the first and second indices *after seeing counts* find an exception?
    if any(x[i] and not y[i] and y[j] for i, j in permutations(accepted, 2)):
        fields.add("any_choice")
        if len(accepted) == 11:
            fields.add("any_choice_all11_pass")
    i = 256
    if i not in accepted:
        return fields | {"center_failed"}
    fields.add("center_pass")
    # Post hoc: keep the two positions and swap their reporting order.
    for j in (136, 376):
        if j in accepted:
            fields.add(f"paired_{j}")
            if j == 136 and (x[i] or x[j]) and not (y[i] or y[j]):
                fields.add("loss_union_136_256")
            if x[j] and not y[j]:
                fields.add(f"loss_{j}")
                if y[i]:
                    fields.add(f"loss_{j}_later_center_positive")
    if x[i] == 0 or y[i] != 0:
        return fields | {("positive_positive" if x[i] else "zero_positive" if y[i]
                          else "zero_zero")}
    fields.add("positive_zero")
    for name, sites in [("136", {136}), ("376", {376}), ("other10", set(GRID)-{i})]:
        if not sites <= accepted:
            label = "incomplete"
        elif not any(y[j] for j in sites):
            label = "later_zero"
        elif any(x[j] and y[j] for j in sites):
            label = "positive_both_at_one_index"
        else:
            label = "later_only_at_positive_indices"
        fields.add(name+"_"+label)
    return fields


def analyze(rows):
    turns = defaultdict(dict)
    for r in rows:
        m, s, d = key(r)
        arm = r["sample"]
        counts = {i: int(r[f"n{i}"]) for i in GRID} if arm != "unmeasured" else {}
        bad = set(map(int, r["flagged"].split()))
        need(d not in turns[m,s] and bad <= counts.keys(), "duplicate visit or flag")
        turns[m,s][d] = arm, counts, bad
    need(len(rows) == 113 and len(turns) == 51 and
         sum(r["sample"] != "unmeasured" for r in rows) == 66, "volume roster")
    seen = defaultdict(lambda: defaultdict(set))
    pairs = []
    for (m,s), visits in turns.items():
        for d,t in combinations(sorted(visits),2):
            arm, x, bx = visits[d]
            _, y, by = visits[t]
            status = "disputed" if m in DISPUTED else "sampled" if x and y else "unmeasured"
            pairs.append((m,s,d,t,status))
            bins = {"listed", status}
            if status == "sampled":
                bins |= indicators(x, y, set(GRID)-bx-by)
                if x[256] > 0 and y[256] == 0:
                    bins.add("center_loss_ignore_flags")
            groups = [f"{m[:4]}_{d}_{t}"]
            if d == 0 and t in (6,7):
                groups.append("early")
                if status == "sampled":
                    groups.append("early_"+arm)
            for group in groups:
                for field in bins:
                    seen[group][field].add((m,s))
    need(len(pairs) == 84 and sum(p[-1] == "sampled" for p in pairs) == 42,
         "archive interval coverage")
    basic = ["listed","disputed","unmeasured","sampled","center_failed","center_pass",
             "zero_zero","zero_positive","positive_positive","positive_zero",
             "center_loss_ignore_flags","all11_pass","any_choice","any_choice_all11_pass",
             "paired_136","loss_136","loss_136_later_center_positive",
             "paired_376","loss_376","loss_376_later_center_positive",
             "loss_union_136_256","all11_some_positive_each_date"]
    detail = [j+"_"+tag for j in ("136","376","other10") for tag in
              ("incomplete","later_zero","positive_both_at_one_index",
               "later_only_at_positive_indices")]
    result = [["window","unit",*basic,*detail]]
    for name, bucket in sorted(seen.items()):
        for parts, field in ((["disputed","unmeasured","sampled"],"listed"),
                             (["center_failed","center_pass"],"sampled"),
                             (basic[6:10],"center_pass"),
                             *((detail[j:j+4],"positive_zero") for j in (0,4,8))):
            need(set().union(*(bucket[k] for k in parts)) == bucket[field] and
                 sum(len(bucket[k]) for k in parts) == len(bucket[field]), "partition error")
        for unit in ("eye","mouse"):
            result.append([name, unit, *(len(v) if unit == "eye" else len({m for m,s in v})
                                         for v in (bucket[k] for k in basic+detail))])
    return table(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outputs", type=Path, help="Optional earlier local package parent")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    visits = HERE/"visits.csv"
    if args.outputs:
        restored = rebuild(args.outputs)
        need(hashlib.sha256(restored.encode()).hexdigest() == VISITS, "source replay")
        if args.write:
            visits.write_text(restored, encoding="ascii", newline="\n")
    anchors = {256,136}
    x = {i: int(i == 256) for i in GRID}
    y = {i: int(i == 136) for i in GRID}
    need("136_later_only_at_positive_indices" in indicators(x, y, anchors)
         and "any_choice" not in indicators(x, y, {256})
         and "positive_zero" not in indicators(x, y, {136})
         and "any_choice" not in indicators(x, x, anchors), "synthetic choices")
    summaries = analyze(read(visits, VISITS))
    target = HERE/"results.csv"
    if args.write:
        target.write_text(summaries, encoding="ascii", newline="\n")
    need(summaries == target.read_text(encoding="ascii"), "summary mismatch")
    print("PASS 113 labels, 84 possible pairs, 42 measured date pairs, 11 file positions")


if __name__ == "__main__":
    main()
