"""Check the observed timing record and compute the predeclared contrasts offline."""
from collections import Counter
from datetime import datetime
import itertools
import json
from pathlib import Path
from statistics import median
import sys
from bench import FINGERPRINT, assignment, forecast

HERE = Path(__file__).resolve().parent


def require(test, note):
    if not test:
        raise ValueError(note)


def validate(x):
    require(x["fingerprint"] == FINGERPRINT, "Different release")
    commands, runs = x["commands"], x["runs"]
    require(len(commands) == len({c[0] for c in commands}) == 69, "Inventory mismatch")
    tests = [j[2] for j in runs[0]["jobs"]]
    require(sum(tests) == 148 and min(tests) >= 0, "Unit test mismatch")
    for r in runs:
        require(len(r["jobs"]) == 69 and [j[2] for j in r["jobs"]] == tests, "Checks differ")
        active, last = 0, 0
        points = []
        for a, b, _ in r["jobs"]:
            require(0 <= a < b <= r["elapsed"], "Invalid time interval")
            points.extend([(a, 1), (b, -1)])
        for t, step in sorted(points):
            active += step
            require(0 <= active <= r["n"], "Inconsistent concurrency")
            last = t
        require(active == 0 and last <= r["elapsed"], "Unfinished job")
    expected = [("warm", 0, 2, "original")]
    for block, order in enumerate(itertools.permutations((1, 2, 4)), 1):
        expected.extend(("main", block, n, "original") for n in order)
    costs, original, heavy = assignment(runs)
    if forecast(costs, heavy) <= 0.95 * forecast(costs, original):
        for b in range(1, 7):
            for order in (("original", "longest") if b % 2 else ("longest", "original")):
                expected.append(("order", b, 4, order))
    actual = [(r["phase"], r["block"], r["n"], r["label"]) for r in runs]
    require(actual == expected, "Missing, extra or reordered runs")
    return costs, original, heavy


def calc(x):
    costs, original, heavy = validate(x)
    main = [r for r in x["runs"] if r["phase"] == "main"]
    times = {n: [r["elapsed"] / 1e9 for r in main if r["n"] == n] for n in (1, 2, 4)}
    m = {n: median(t) for n, t in times.items()}
    f = 2 * m[2] / m[1] - 1
    pred = m[1] * (f + (1 - f) / 4)
    residual = (4 * m[4] / m[1] - 1) / 3
    return dict(seconds=times, medians=m, fraction=f, prediction=pred,
                error=pred / m[4] - 1, residual=residual, costs=costs,
                original=forecast(costs, original) / 1e9, heavy=forecast(costs, heavy) / 1e9,
                bound=max(max(costs), sum(costs) / 4) / 1e9,
                longest=x["commands"][heavy[0]][0], nmain=len(main))


def report(x):
    c = calc(x)
    t, m = c["seconds"], c["medians"]
    print("workers | median seconds | range | speed | efficiency | paired speed range")
    for n in (1, 2, 4):
        pairs = [a / b for a, b in zip(t[1], t[n])]
        print(f"{n} | {m[n]:.4f} | {min(t[n]):.4f}–{max(t[n]):.4f} | {m[1]/m[n]:.4f} | "
              f"{m[1]/m[n]/n:.2%} | {min(pairs):.4f}–{max(pairs):.4f}")
    print("Block | 1 | 2 | 4 | predicted 4 | signed error")
    for j, (a, b, z) in enumerate(zip(t[1], t[2], t[4]), 1):
        p = (3 * b - a) / 2
        print(f"{j} | {a:.4f} | {b:.4f} | {z:.4f} | {p:.4f} | {p/z-1:.2%}")
    for name in ("fraction", "prediction", "error", "residual", "bound", "original", "heavy"):
        print(name, round(c[name], 7))
    print("Longest", c["longest"], max(c["costs"]) / 1e9)
    print("Time savings", 1 - m[4] / m[1], "reordering", 1 - c["heavy"] / c["original"])
    print("Wall time incl warm-up", (datetime.fromisoformat(x["end_utc"]) -
          datetime.fromisoformat(x["start_utc"])).total_seconds())
    print("Trial count", dict(Counter(r["phase"] for r in x["runs"])))
    print("PASS all recorded commands", len(x["runs"]) * len(x["commands"]))


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) == 2 else HERE / "observed.json"
    report(json.loads(path.read_text(encoding="utf8")))
