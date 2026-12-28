"""Replay a finite missing-structure calculation on seven archival horse pairs."""
import csv
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
HORSES = ("I", "II", "III", "IV", "V", "VI", "VII")


def load():
    with (HERE / "ratios.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if tuple(r["horse"] for r in rows) != HORSES:
        raise ValueError("Unexpected or duplicate horse.")
    if [r["retina"] for r in rows] != [
        "disc_adjacent_elevation", "unknown", "unknown", "unknown",
        "fold", "unknown", "unknown"
    ]:
        raise ValueError("Check structural ascertainment.")
    return {
        r["horse"]: ([Q(r[f"a{i}"]) for i in (1, 2, 3)],
                     [Q(r[f"b{i}"]) for i in (1, 2, 3)], r["retina"] != "unknown")
        for r in rows
    }


def bounds(rows):
    # Each element of a possible world is a horse's affected-eye structural status.
    indexed = [(max(b), (1,) if known else (0, 1)) for a, b, known in rows.values()]
    scores, undefined = [], 0
    for labels in product(*(options for _, options in indexed)):
        yes = [x[0] for x, y in zip(indexed, labels) if y]
        no = [x[0] for x, y in zip(indexed, labels) if not y]
        if not yes or not no:
            undefined += 1
            continue
        points = sum(2 * (a < b) + (a == b) for a in yes for b in no)
        scores.append(Q(points, 2 * len(yes) * len(no)))
    return len(scores), undefined, min(scores), max(scores)


def summary(data):
    for drop in ("none", *HORSES):
        rows = {k: v for k, v in data.items() if k != drop}
        counts = []
        for index in (0, 1):
            values = [v[index] for v in rows.values()]
            counts.extend(sum(x < 1 for x in readout) for readout in zip(*values))
            counts.append(sum(min(x) < 1 for x in values))
            counts.append(sum(max(x) < 1 for x in values))
        yield [drop, len(rows), *counts, *bounds(rows)]


HEADER = ("deleted,horses,a1_lt,a2_lt,a3_lt,a_any_lt,a_all_lt,b1_lt,b2_lt,b3_lt,"
          "b_any_lt,b_all_lt,defined,undefined,low,high").split(",")


if __name__ == "__main__":
    data = load()
    expected = [HEADER] + [list(map(str, x)) for x in summary(data)]
    with (HERE / "check.csv").open(encoding="utf-8", newline="") as f:
        if list(csv.reader(f)) != expected:
            raise SystemExit("Saved checks disagree.")
    print("Maximal b-wave ratios in source order", *(f"{float(max(v[1])):.4f}" for v in data.values()))
    print("PASS. Full set and seven deletions. Full set pairwise range", *expected[1][-2:])
