"""Audit three fixed optical counts against paired deletions. Standard library, offline."""
import argparse
import csv
import io
import json
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
ANCHORS = (136, 256, 376)
TRIOS = {str(c): (c-1, c, c+1) for c in (256, 136, 376)}
TRIOS["spread"] = ANCHORS
REF = sorted(set(range(56, 457, 20)) - set(ANCHORS))
INDEX = sorted(set(REF).union(*TRIOS.values()))
RULES = ("sum", "max", "any", "paired", "vote")
PANELS = {"primary": 15, "fellow": 11}
FIELDS = ["panel", "mouse", "eye", "day", *[f"n{i}" for i in INDEX], "flagged"]
COUNTS_HASH = "352b246d9d098f2b0f55a9d380a31f4963cd5a3a65e5efacc0590d96797854c9"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, strict=True))


def text(rows):
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def original(models):
    """Optional reconstruction from four older derived tables. No raw scans."""
    layouts = [r for r in read(models / "simulation/replay_layouts.csv")
               if r["layout"] in ("spread_3", "triplet_3")]
    roster = sorted((r["group"], r["mouse"], r["eye"], int(r["followup"]))
                    for r in layouts if r["layout"] == "spread_3")
    require(len(layouts) == 104 and len(roster) == 26, "layout count")
    keys = {(m, s, d) for _, m, s, end in roster for d in (0, end)}
    data = {}
    for filename in ("foci/data/scans.csv", "continuity/planes.csv",
                     "continuity/transfer_planes.csv"):
        for r in read(models / filename):
            key = (r["mouse"], r["eye"], int(r["day"]))
            if key not in keys:
                continue
            pos, count = int(r["position"]), int(r["n"])
            if "points" in r:
                require(sum(p[4] for p in json.loads(r["points"])) == count, "threshold")
            else:
                require(len(r["peaks_xy_score"].split()) == count, "peak list")
            value = (count, int(r.get("qc", r.get("qc_pass"))))
            require(value[1] in (0, 1) and data.setdefault((*key, pos), value) == value,
                    "duplicate count or screen disagrees")
    require(len(data) == 52*27, "plane count")
    for r in layouts:
        m, s, end = r["mouse"], r["eye"], int(r["followup"])
        for positions, field in ((REF, "reference_delta"),
                                 (list(map(int, r["positions"].split())), "experiment_delta")):
            delta = sum(data[m, s, end, j][0] - data[m, s, 0, j][0] for j in positions)
            require(abs(delta - len(positions)*float(r[field])) < 1e-9, "old layout mismatch")
    rows = []
    for group, m, s, end in roster:
        for d in (0, end):
            pairs = [data[m, s, d, j] for j in INDEX]
            flags = " ".join(str(j) for j, (_, qc) in zip(INDEX, pairs) if not qc)
            rows.append(dict(zip(FIELDS, (group, m, s, d, *(n for n, _ in pairs), flags))))
    return rows


def inputs(rows):
    data = {}
    for r in rows:
        require(list(r) == FIELDS and r["panel"] in PANELS and r["eye"] in ("L", "R"), "schema")
        panel, mouse, side, day = r["panel"], r["mouse"], r["eye"], int(r["day"])
        require(mouse not in ("TX12-C1", "TX12-C2", "TX12-E4", "TX13-B3"), "disputed label")
        end = {"TX12": 6, "TX13": 7}[mouse.split("-")[0]]
        id_ = (panel, mouse, side, end)
        visits = data.setdefault(id_, {})
        require(day in (0, end) and day not in visits, "unexpected visit")
        flagged = set(map(int, r["flagged"].split()))
        values = {i: int(r[f"n{i}"]) for i in INDEX}
        require(min(values.values()) >= 0 and flagged <= set(INDEX), "count or flag")
        visits[day] = (values, flagged)
    for panel, n in PANELS.items():
        mice = [m for p, m, _, _ in data if p == panel]
        require(len(mice) == len(set(mice)) == n, "mouse count")
    require(sum(p == "primary" and m.startswith("TX12-") for p, m, _, _ in data) == 9,
            "primary block")
    for (p, m, side, end), visits in data.items():
        require(len(visits) == 2, "missing visit")
        if p == "fellow":
            require(("primary", m, "R" if side == "L" else "L", end) in data, "fellow key")
        x, a = visits[0]
        y, b = visits[end]
        yield p, m.split("-")[0], x, y, a | b


def tests(x, y):
    delta = [b-a for a, b in zip(x, y)]
    total = sum(delta)
    return (total > 0, total > max(y), total > max(y) - min(x),
            total > max(delta), sum(d > 0 for d in delta) >= 2)


def checks():
    require(len(REF) == 18 and len(INDEX) == 27, "overlap")
    for values in product(range(3), repeat=6):
        x, y = values[:3], values[3:]
        keep = tests(x, y)
        old = [sum(x[:i]+x[i+1:]) for i in range(3)]
        new = [sum(y[:i]+y[i+1:]) for i in range(3)]
        require(keep[1] == all(v > sum(x) for v in new), "maximum")
        require(keep[2] == all(v > w for v in new for w in old), "arbitrary loss")
        require(keep[3] == all(v > w for v, w in zip(new, old)), "paired loss")
        require(keep[1] <= keep[2] <= keep[3] <= keep[4], "implication")
        require(keep[2] == all(tests(x, z)[3] for z in permutations(y)), "assignment")
    # A two-of-three vote alone can favor a negative total. Gate on the sum.
    require(tests((0, 0, 3), (1, 1, 0)) == (False, False, False, False, True), "vote control")
    require(tests((0, 0, 1), (1, 1, 0)) == (True, False, False, False, True), "strict tie")
    require(tests((4, 4, 4), (4, 4, 178)) == (True, False, False, False, False), "one driver")


def summary(data, panel, scope, layout, direction):
    out = dict(panel=panel, scope=scope, layout=layout, direction=direction, eligible=0,
               reference_target=0, trio_tie=0, assignment_sensitive=0)
    for test in RULES:
        for flag in ("same", "opposite", "tie"):
            out[test + "_" + flag] = 0
    trio = TRIOS[layout]
    for p, block, x, y, bad in data:
        if p != panel or scope not in ("all", "trace", block):
            continue
        ref = REF if scope != "trace" else sorted(set(REF) - bad)
        if scope == "trace" and (bad.intersection(trio) or len(ref) < 9):
            continue
        if direction == "fall":
            x, y = y, x
        out["eligible"] += 1
        score = sum(y[i] - x[i] for i in ref)
        out["reference_target"] += int(score > 0)
        a, b = tuple(x[i] for i in trio), tuple(y[i] for i in trio)
        out["trio_tie"] += int(sum(a) == sum(b))
        keep = tests(a, b)
        if not keep[0]:
            continue
        assignments = [tests(a, z)[3] for z in permutations(b)]
        require(keep[2] == all(assignments), "assignment equivalence")
        out["assignment_sensitive"] += int(any(assignments) and not all(assignments))
        flag = "same" if score > 0 else "opposite" if score < 0 else "tie"
        for rule, retain in zip(RULES, keep):
            out[rule + "_" + flag] += int(retain)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--models", type=Path, help="Optional earlier Bristol-Models directory")
    parser.add_argument("--write", action="store_true", help="Regenerate results, and counts with --models")
    args = parser.parse_args()
    checks()
    if args.models:
        counts = text(original(args.models))
        require(sha256(counts.encode()).hexdigest() == COUNTS_HASH, "source digest")
        if args.write:
            (HERE/"counts.csv").write_text(counts, encoding="utf-8", newline="")
        require(counts == (HERE/"counts.csv").read_text(encoding="utf-8"), "input differs")
    source = (HERE/"counts.csv").read_text(encoding="utf-8")
    require(sha256(source.encode()).hexdigest() == COUNTS_HASH, "counts digest")
    records = read(HERE/"counts.csv")
    example = [r for r in records if r["mouse"] == "TX13-A2" and r["eye"] == "L"]
    require([r["day"] for r in example] == ["0", "7"] and not any(r["flagged"] for r in example),
            "example denominator")
    for r in example:
        trio = [int(r[f"n{i}"]) for i in TRIOS["256"]]
        other = sum(int(r[f"n{i}"]) for i in REF)
        print("TX13-A2 left, day", r["day"], "center", trio, "other 18 total", other)
    data = list(inputs(records))
    rows = [summary(data, *key) for key in product(PANELS, ("all", "trace", "TX12", "TX13"),
                                                  TRIOS, ("rise", "fall"))]
    if args.write:
        (HERE/"results.csv").write_text(text(rows), encoding="utf-8", newline="")
    require(text(rows) == (HERE/"results.csv").read_text(encoding="utf-8"), "result differs")
    print("PASS 26 paired eyes, 64 summaries, 729 exhaustive deletion tests")


if __name__ == "__main__":
    main()
