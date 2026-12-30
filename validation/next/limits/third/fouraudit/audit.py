"""Check a four-pixel Mdx assignment independently, directly from four public tables."""
import argparse
import csv
import json
from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations, product
from math import sqrt
from pathlib import Path
from statistics import mean
import sys


# Chart labels read directly from Shayan Fig 4B, not inferred from spot ranks.
LABELS = {(8, "a"): (100, -100), (8, "b"): (200, -300),
          (10, "a"): (150, -100), (10, "b"): (300, -300),
          (12, "a"): (50, -150), (12, "b"): (100, -300)}
PAPER = {(8, "R"): Q("-101.3"), (8, "V"): Q("6.7"),
         (12, "R"): Q("-94.1"), (12, "V"): Q("-22.3")}
MAP = {"R": ("A", "Reg-2.3"), "V": ("B", "Vit_D-15")}
G = Q(23, 20)


def default_root():
    return next((p for p in Path(__file__).resolve().parents
                 if (p / "validation/next/shayan/marks.csv").is_file()), Path.cwd())


def require(ok, why):
    if not ok:
        raise ValueError(why)


def table(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def sources(root):
    marks, bars = {}, {}
    for path, dest in (("validation/next/shayan/marks.csv", marks),
                       ("errors/centres.csv", bars)):
        for row in table(root / path):
            if dest is bars and not row["wave"].startswith("DA_"):
                continue
            key = int(row["week"]), row["wave"][-1], row["bar"]
            require(key not in dest, "Duplicate chart")
            dest[key] = row
    printed = {(int(r["week"]), r["series"]): Q(r["da_b_change_uv"])
               for r in table(root / "mouse/means.csv")}
    for (week, arm), value in PAPER.items():
        require(printed[week, MAP[arm][1]] == value, "Paper versus group label")
    controls = {}
    for r in table(root / "validation/next/limits/scales/scales.csv"):
        if (r["panel"], r["log_level"], r["reused"]) != ("Mdx", "0.3", "0"):
            continue
        rank, a, b = int(r["rank"]), Q(r["a_uv"]), Q(r["b_uv"])
        require(rank not in controls and r["n_complete_eyes"] == "2" and
                r["missing_a"] == "0" and b - a == Q(r["p_uv"]), "Bilateral starts")
        controls[rank] = a, b
    require(set(controls) == set(range(1, 17)), "Mdx roster")
    return marks, bars, controls


def cap_test(averages, caps):
    # For five animals, SEM squared equals the sum of the ten pairwise
    # squared differences between animal means divided by 5*5*(5-1).
    require(len(averages) == 5, "Five bilateral averages required")
    mu = mean(averages)
    sem2 = sum((a-b)**2 for a, b in combinations(averages, 2)) / 100
    errs = []
    for key, sign in (("top", -1), ("bottom", 1)):
        d = sign * (Q(caps[key]) - mu)
        require(d+4 >= 0 and max(d-4, 0)**2 <= sem2 <= (d+4)**2, "SEM cap")
        errs.append(abs(sqrt(sem2) - float(d)))
    return max(errs)


def audit(payload, data):
    marks, bars, controls = data
    require(payload["panel"] == "Mdx", "Panel")
    records = payload["rows"]
    weeks = sorted({r["week"] for r in records})
    require(weeks in ([8, 12], [8, 10, 12]), "Check the dates")
    keys = {(r["arm"], r["week"], r["slot"]) for r in records}
    require(len(keys) == len(records) and keys == set(product(MAP, weeks, range(10))),
            "One row for each arm, visit and eye")
    chart, history, slots, fixed = defaultdict(list), {}, {}, {}
    stats, shifts, peaks = defaultdict(list), {}, {}
    for r in records:
        arm, week, rank, slot = (r[k] for k in ("arm", "week", "rank", "slot"))
        h, u = Q(r["h"]), Q(r["u"])
        require(rank in controls and 1/G <= h <= G and abs(u) <= 20, "Recording limits")
        require(slots.setdefault((arm, slot), rank) == rank, "Slot owner changed")
        require(fixed.setdefault(rank, (arm, h)) == (arm, h), "Mouse arm or gain changed")
        chart[arm, week].append(r)
        shifts[arm, week, slot] = u
    require(len(fixed) == 10 and all(list(slots.values()).count(k) == 2 for k in fixed),
            "Disjoint bilateral roster")
    report = []
    for (arm, week), rows in sorted(chart.items()):
        bar = MAP[arm][0]
        require(len({r["rank"] for r in rows}) == 5, "Five distinct animals")
        for wave in ("a", "b"):
            k = week, wave, bar
            ref, caps = marks[k], bars[k]
            axis = {(Q(r[wave+"_top"]), Q(r[wave+"_bottom"])) for r in rows}
            require(len(axis) == 1, "Shared ticks")
            top, bottom = axis.pop()
            require(history.setdefault((week, wave), (top, bottom)) == (top, bottom),
                    "Ticks differ between groups")
            hi, lo = LABELS[week, wave]
            tick = max(abs(top-Q(ref["top_y"])), abs(bottom-Q(ref["bottom_y"])))
            zero = abs((bottom*hi-top*lo)/(hi-lo)-Q(caps["zero"]))
            require(tick <= 4 and zero <= 4 and bottom > top, "Axis or zero")
            dots = sorted(int(r[wave+"_dot"]) for r in rows)
            require(dots == list(range(10)), "Dot reuse")
            pairs, moved, second, delta, signal = defaultdict(list), [], [], [], []
            for r in rows:
                rank, slot = r["rank"], r["slot"]
                y = Q(r[wave+"_y"])
                ix = "y"+str(int(r[wave+"_dot"])+1)
                moved.append(abs(y-Q(ref[ix])))
                second.append(abs(y-Q(caps[ix])))
                require(top < y < bottom and moved[-1] <= 4, "Dot outside first-reading box")
                pairs[rank].append(y)
                # Linear interpolation between both labelled endpoints.
                d = (hi*(bottom-y) + lo*(y-top))/(bottom-top)
                delta.append(d)
                x = controls[rank][wave == "b"]
                measured = x + d
                h = fixed[rank][1]
                corrected = h*(measured-shifts[arm, week, slot])
                require(measured > 0 and corrected >= 0, "Negative wave amplitude")
                signal.append(corrected-x)
                stats["magnitude"].extend([measured, corrected])
                ident = arm, week, slot
                if wave == "a":
                    peaks[ident] = measured, corrected
                else:
                    a, ac = peaks[ident]
                    p, pc = measured-a, corrected-ac
                    require(pc == h*p, "Trough shift must cancel in signed peak")
                    peaks[ident] = p, pc
            cap = cap_test([mean(pair) for pair in pairs.values()], caps)
            if wave == "b" and (week, arm) in PAPER:
                require(abs(mean(delta)-PAPER[week, arm]) <= Q(1, 20), "Printed b interval")
                stats["printed"].append(abs(mean(delta)-PAPER[week, arm]))
            stats["second"].extend(second)
            stats["dots"].extend(moved)
            stats["tick"].append(tick)
            stats["zero"].append(zero)
            stats["cap"].append(cap)
            history[arm, week, wave] = mean(signal)
            report.append((week, arm, wave, mean(delta), mean(signal), max(moved),
                           max(second), tick, zero, cap))
    for week, wave in product(weeks, "ab"):
        require(history["R", week, wave] == history["V", week, wave],
                "Corrected changes differ")
    return sorted(report), stats, fixed, shifts, peaks


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("candidate", nargs="?", type=Path, help="JSON file, or stdin if omitted")
    cli.add_argument("--root", type=Path, default=default_root(), help="Project root")
    cli.add_argument("--positive", action="store_true", help="Also require positive individual P")
    cli.add_argument("--exact", action="store_true", help="Require unshifted printed b means")
    args = cli.parse_args()
    raw = args.candidate.read_text(encoding="utf-8-sig") if args.candidate else sys.stdin.read()
    result = audit(json.loads(raw, parse_float=Q), sources(args.root))
    rows, stats, fixed, shifts, peaks = result
    if args.positive:
        require(min(min(pair) for pair in peaks.values()) > 0, "Nonpositive signed peak")
    if args.exact:
        require(max(stats["printed"]) == 0, "Printed b mean not held exactly")
    print("week arm wave raw_change corrected_change dot1_px dot2_px tick_px zero_px cap_px")
    for week, arm, wave, *entries in rows:
        print(week, arm, wave, *(f"{float(x):.8f}" for x in entries))
    print("maxima", *(f"{key}={float(max(v)):.8f}" for key, v in stats.items()
                         if key != "magnitude"))
    print("inside both readings", max(stats["second"]) <= 4)
    print("gain range", *(f"{float(fn(1/h for _, h in fixed.values())):.10f}"
                          for fn in (min, max)))
    print("max shift", f"{float(max(map(abs, shifts.values()))):.10f}")
    print("min wave amplitude", f"{float(min(stats['magnitude'])):.6f}")
    for week in sorted({w for _, w, _ in peaks}):
        signed = [pair for (_, w, _), pair in peaks.items() if w == week]
        print(week, "nonpositive P", sum(p <= 0 for p, _ in signed), "/", len(signed),
              "min measured, corrected", *(f"{float(min(x)):.6f}" for x in zip(*signed)))
    print("PASS fixed bilateral gain and exact corrected changes")


if __name__ == "__main__":
    main()
