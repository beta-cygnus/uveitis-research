"""Recalculate the fixed unilateral-opacity comparisons using only the compact animal table."""
from collections import Counter, defaultdict
import csv
from datetime import date
from decimal import Decimal
from hashlib import sha256
import io
import json
from pathlib import Path
from statistics import median, mean
import sys
from rebuild import rank, require

HERE = Path(__file__).resolve().parent
DIGEST = "4cbf31f5f28513c064d389332eb7ad59c66e208fbbf17991559dc776a83f023f"
SIDE = {"present left eye": "L", "present right eye": "R"}
D = Decimal


def load():
    raw = (HERE / "mice.csv").read_text(encoding="utf8")
    require(sha256(raw.encode()).hexdigest() == DIGEST, "The animal table changed")
    rows = list(csv.DictReader(io.StringIO(raw)))
    x = {r["mouse"]: r for r in rows}
    require(len(x) == len(rows) == 5321, "Missing or duplicated mouse")
    for r in rows:
        if r["proc"]:
            require(int(r["gap"]) == (date.fromisoformat(r["day"]) -
                                       date.fromisoformat(r["eye_day"])).days, "Date mismatch")
        for wave in ("light", "dark"):
            for side in ("R", "L"):
                k = wave + "_" + side
                r[k] = D(r[k]) if r[k] else None
                require(r[k] is None or r[k].is_finite(), "Invalid amplitude")
    return x


def match(x):
    keys = {i: dict(date_of_experiment=r["day"], sex=r["sex"], age_in_days=int(r["age"]),
                    biological_sample_group=r["group"], allele_accession_id=r["allele"],
                    zygosity=r["zygosity"]) for i, r in x.items()}
    cases = {i for i, r in x.items() if r["role"] == "case"}
    links = rank(keys, cases)
    require(sha256(json.dumps(links, sort_keys=True).encode()).hexdigest() ==
            "8cf85fc16cc11e41c4c148dc9adc39c3df392431f5d2089b0d0c0da8bacacbd4", "Candidate drift")
    require({i for i, r in x.items() if r["role"] == "candidate"} ==
            {i for cand in links.values() for i in cand}, "Candidate partition")
    require(Counter(r["role"] for r in x.values()) == {"case": 269, "candidate": 457, "held": 4595},
            "Partition")
    return links


def phenotype(r):
    if r["proc"] not in ("IMPC_EYE_001", "IMPC_EYE_003") or not 0 <= int(r["gap"]) <= 7:
        return "timing", None
    if r["vitreous"] != "normal":
        return "vitreous", None
    if r["proc"] == "IMPC_EYE_001" and r["retina"] != "normal":
        return "retina", None
    if r["lens"] == r["cornea"] == "absent":
        return "both absent", None
    for k, other in (("lens", "cornea"), ("cornea", "lens")):
        if r[k] in SIDE and r[other] == "absent":
            return k, SIDE[r[k]]
    return "ambiguous", None


def ratio(r, wave, side="R"):
    if side not in ("R", "L"):
        raise ValueError("Unknown side")
    first, second = [r[wave + "_" + s] for s in ("RL" if side == "R" else "LR")]
    if any(v is None or v <= 0 for v in (first, second)):
        return None
    return first / second


def observations(x, links, proc, kind, wave):
    for key, candidate in links.items():
        r = x[key]
        label, side = phenotype(r)
        if label != kind or r["proc"] != proc:
            continue
        value = ratio(r, wave, side)
        if value is None:
            continue
        good = [x[c] for c in candidate if phenotype(x[c])[0] == "both absent"
                and x[c]["proc"] == proc and ratio(x[c], wave, side) is not None]
        yield r, side, value, good


def summary(values):
    n = len(values)
    return [n, sum(v < 1 for v in values), sum(v == 1 for v in values),
            sum(v <= D(".8") for v in values), fmt(median(values)) if n else ""]


def fmt(n):
    return format(float(n), ".6f")


def same(r, c):
    return r["allele"] == c["allele"] and r["zygosity"] == c["zygosity"] and (
        bool(r["allele"]) or r["zygosity"] == "wildtype")


def contrasts(matched):
    """Case minus comparison fractions, in percentage points. No independent-eye SE."""
    if not matched:
        return ["", ""]
    return [fmt(100 * mean(int(test(v)) - int(test(t)) for _, _, v, _, t in matched))
            for test in (lambda a: a < 1, lambda a: a <= D(".8"))]


def leave_date_out(rows):
    days = {r["day"] for r, *_ in rows}
    if len(days) < 2:
        return [""] * 4
    results = [contrasts([p for p in rows if p[0]["day"] != d]) for d in days]
    return [fmt(f(column)) for column in zip(*([float(x) for x in ab] for ab in results))
            for f in (min, max)]


def matched_rows(rows, wave, position):
    return [(r, s, v, controls[position], ratio(controls[position], wave, s))
            for r, s, v, controls in rows if controls]


def tables(x):
    links = match(x)
    samples, pairs, overlap = [], [], []
    units = ["n", "lower", "ties", "at_most_0.8", "median"]
    samples.append(["proc", "type", "wave", "side", *units, "equal_side_lower_fraction",
                    "equal_side_0.8_fraction"])
    pairs.append(["proc", "type", "wave", "subset", "side", "unique_controls",
                  *["case_" + i for i in units], *["comparison_" + i for i in units],
                  "lower_diff_pp", "at_most_0.8_diff_pp", "omit_day_lower_min", "omit_day_lower_max",
                  "omit_day_0.8_min", "omit_day_0.8_max"])
    overlap.append(["proc", "type", "both_waves", "both_lower", "opposite", "tie_in_either",
                    "both_at_most_0.8", "both_at_least_1"])
    for proc in ("IMPC_EYE_001", "IMPC_EYE_003"):
        for kind in ("lens", "cornea"):
            by_wave = {}
            for wave in ("light", "dark"):
                rows = list(observations(x, links, proc, kind, wave))
                by_wave[wave] = {r["mouse"]: v for r, _, v, _ in rows}
                halves = [[v for _, s, v, _ in rows if s == side] for side in "RL"]
                balance = [fmt(mean(mean(f(v) for v in part) for part in halves)) if all(halves) else ""
                           for f in (lambda v: v < 1, lambda v: v <= D(".8"))]
                for side in ("all", "R", "L"):
                    selected = [v for _, s, v, _ in rows if side in ("all", s)]
                    samples.append([proc, kind, wave, side, *summary(selected),
                                    *(balance if side == "all" else ["", ""])])
                first = matched_rows(rows, wave, 0)
                last = matched_rows(rows, wave, -1)
                for name, group in [("first", first), ("same", [t for t in first if same(t[0], t[3])]),
                                    ("last", last)]:
                    for side in ("all", "R", "L"):
                        ss = [t for t in group if side in ("all", t[1])]
                        pairs.append([proc, kind, wave, name, side, len({t[3]["mouse"] for t in ss}),
                                      *summary([t[2] for t in ss]), *summary([t[4] for t in ss]),
                                      *contrasts(ss), *(leave_date_out(ss) if side == "all" else [""] * 4)])
            a, b = by_wave["light"], by_wave["dark"]
            v = [(a[k], b[k]) for k in a.keys() & b.keys()]
            overlap.append([proc, kind, len(v), sum(max(c, t) < 1 for c, t in v),
                            sum((c - 1)*(t - 1) < 0 for c, t in v), sum(1 in p for p in v),
                            sum(max(c, t) <= D(".8") for c, t in v), sum(min(c, t) >= 1 for c, t in v)])
    return {"samples.csv": samples, "comparisons.csv": pairs, "conditions.csv": overlap}


def verify(name, rows, write=False):
    f = HERE / name
    a = io.StringIO()
    csv.writer(a, lineterminator="\n").writerows(rows)
    if write:
        f.write_text(a.getvalue(), encoding="utf8", newline="\n")
    require(f.read_text(encoding="utf8") == a.getvalue(), "Mismatch " + name)
    print("PASS", name, len(rows) - 1, "lines")


if __name__ == "__main__":
    x = load()
    require(sys.argv[1:] in ([], ["--write"]), "Arguments")
    print("Case flow", dict(Counter(phenotype(r)[0] for r in x.values() if r["role"] == "case")))
    for name, rows in tables(x).items():
        verify(name, rows, "--write" in sys.argv)
