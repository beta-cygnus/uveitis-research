"""Exact common gain and step-specific shared offsets, measured as positive distances."""
from argparse import ArgumentParser
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from typing import NamedTuple
import csv
import io

HERE = Path(__file__).resolve().parent
PIG = HERE.parents[1] / "pig"
KINDS = ("printed", "display_N", "display_first", "shift_printed")
PCTS = (0, 5, 10, 20)


def require(ok, message):
    if not ok:
        raise ValueError(message)


class Fit(NamedTuple):
    low: F
    high: F | None
    minimum_uv: F
    at_low: F
    at_high: F


def fit(steps, pct):
    """Steps are (A0,B0,A1,B1) in µV. Gain is positive. None means infeasible."""
    e = F(pct) / 100
    require(0 <= e < 1, "invalid tolerance")
    low, high = F(0), None
    waves = []
    for row in steps:
        a, b, c, d = map(F, row)
        require(min(a, b, c, d) > 0, "positive magnitudes required")
        box = [(x/(1+e), x/(1-e), y/(1+e), y/(1-e)) for x, y in ((a, c), (b, d))]
        waves.extend(box)
        # Every lower endpoint for u must be <= every upper at this step.
        for (_, xmax, ymin, _), (xmin, _, _, ymax) in product(box, repeat=2):
            slope, rhs = xmin-xmax, ymax-ymin
            if slope > 0:
                bound = rhs / slope
                high = bound if high is None else min(high, bound)
            elif slope < 0:
                low = max(low, rhs / slope)
            elif rhs < 0:
                return None
    require(waves, "empty profile")
    if high is not None and (high <= 0 or low > high):
        return None

    # Intersect this gain interval with each wave's [ (ymin-M)/xmax,
    # (ymax+M)/xmin ]. The largest lower bound on M is attained.
    m = F(0)
    for xmin, xmax, ymin, ymax in waves:
        m = max(m, low*xmin-ymax)
        if high is not None:
            m = max(m, ymin-high*xmax)
        for x2, _, _, y2 in waves:
            m = max(m, (ymin*x2-y2*xmax)/(xmax+x2))
    left = max(low, max((v-m)/x for _, x, v, _ in waves))
    right = min((v+m)/x for x, _, _, v in waves)
    if high is not None:
        right = min(right, high)
    require(0 < left <= right, "empty minimizing interval")
    return Fit(low, high, m, left, right)


def table(path):
    result = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f, strict=True):
            if row["eye"] != "OD" or row["adapt"] != "DA":
                continue
            key = (row["animal"], row["visit"], int(row.get("step", 0)))
            require(key not in result, "duplicate OD key")
            result[key] = row
    return result


def profiles(pig):
    rows, markers, reports = [table(pig / name) for name in
                               ("printed.csv", "audit/markers.csv", "reports.csv")]
    eyes = sorted({k[0] for k in rows})
    require(len(eyes) == 12 and set(rows) == set(markers) and len(rows) == 144
            and len(reports) == 24, "changed source roster")
    profiles, excluded = {}, []
    for animal in eyes:
        entries = []
        for step in range(3, 7):
            pair = []
            for visit in ("base", "later"):
                key = animal, visit, step
                r, p, report = rows[key], markers[key], reports[animal, visit, 0]
                require(r["day"] == report["day"] and r["label"] == "Single"
                        and p["fit"] == "1", "unmatched report or marker")
                n, a, b = (int(p[f]) for f in ("ny", "ay", "by"))
                if min(a-n, a-b) <= 2 or F(r["b_ms"]) <= F(r["a_ms"]):
                    continue
                tick = F(14 * int(report["division_uv"]), 1141)
                # Vertical display coordinates increase downwards, relative to first vertex.
                h, k = F(r["a_uv"]), F(r["b_uv"])
                values = (h, (a-n)*tick, a*tick, h+n*tick)
                require(min(values) > 0 and a > 2 and k > 0, "unresolved alternative")
                pair.append((values, k))
            if len(pair) == 2:
                entries.append(pair)
        if len(entries) != 4:
            excluded.append(animal)
            continue
        profiles[animal] = {
            kind: tuple((x[j], y, z[j], w) for ((x, y), (z, w)) in entries)
            for j, kind in enumerate(KINDS)}
    require(excluded == ["B422"] and len(profiles) == 11, "eligibility changed")
    return profiles


def results(pig):
    for animal, variants in profiles(pig).items():
        for name, data in variants.items():
            for pct in PCTS if name == "printed" else (10,):
                shared = fit(data, pct)
                individual = [fit([r], pct) for r in data]
                per_step = (max(r.minimum_uv for r in individual) if all(individual) else None)
                require(not shared or (per_step is not None and per_step <= shared.minimum_uv),
                        "nested model inconsistency")
                row = dict(animal=animal, reference=name, pct=pct, feasible=int(bool(shared)),
                           no_shift=int(bool(shared) and shared.minimum_uv == 0),
                           per_step=int(per_step is not None), per_step_no_shift=int(per_step == 0))
                if shared:
                    lo, hi, m, left, right = shared
                    row.update(g_min=lo, g_max=hi if hi is not None else "inf",
                               min_u_uv=m, g_at_min_lo=left, g_at_min_hi=right)
                else:
                    row.update(g_min="", g_max="", min_u_uv="", g_at_min_lo="", g_at_min_hi="")
                row["per_step_min_u_uv"] = per_step if per_step is not None else ""
                yield row


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pig", type=Path, default=PIG, help="Existing pig directory")
    parser.add_argument("--write", action="store_true", help="Regenerate results.csv")
    args = parser.parse_args()
    rows = list(results(args.pig))
    require(len(rows) == 77, "wrong number of cases")
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    path = HERE / "results.csv"
    if args.write:
        path.write_text(buf.getvalue(), encoding="utf-8", newline="")
    require(buf.getvalue() == path.read_text(encoding="utf-8"), "stored fits differ")
    print("PASS 77 cases across 11 right eyes")
    print("Reference, %, one gain (u=0, free u), per-step gain (u=0, free u)")
    for kind in KINDS:
        for pct in PCTS if kind == "printed" else (10,):
            s = [r for r in rows if r["reference"] == kind and r["pct"] == pct]
            print(kind, pct, *(sum(r[k] for r in s) for k in
                              ("no_shift", "feasible", "per_step_no_shift", "per_step")))


if __name__ == "__main__":
    main()
