"""Independent oracle for the conditional demo. Emits transient JSON, no files."""
import csv
from itertools import product
import json
from pathlib import Path
import sys

REGULAR = ((4, 6, 10), (6, 9, 12), (5, 9), (2, 6, 10), (2, 6, 8, 12), (4, 8, 10, 12))
UNDER = ((4, 6), (6, 9), (5, 9), (2, 10), (2, 12), (2, 4, 10, 12))
COUNTS = ((50, 58, 39), (55, 65, 51), (51, 60, 41))


def splits(total, cap):
    return [(a, b) for a, b in product(range(cap+1), repeat=2) if a+b == total]


def admissible(left, right, under):
    # Test no hidden point and each possible one-eye, one-visit offset.
    # A witness for either window suffices. Never spend two offsets at once.
    vr, vl, sr, sl = left
    wr, wl, tr, tl = right
    for change in range(5 if under else 1):
        if change and (vr, vl, wr, wl)[change-1] < 2:
            continue
        if ((vr > wr and sr+(change == 1) < tr+(change == 3)) or
                (vl > wl and sl+(change == 2) < tl+(change == 4))):
            return True
    return False


def display(state):
    vr, vl, sr, sl = state
    return f"R({vr},{sr})L({vl},{sl})"


def oracle(data, mode):
    cap = 4 if mode == 2 else 3
    # Enforce the terminal count jointly before projecting back to one mouse.
    mice = sorted(data)
    totals = [splits(data[m][12][1], cap) for m in mice]
    ends = [a for a in product(*totals) if mode == 2 or sum(b.count(3) for b in a) == 6]
    jobs, roster = [], {}
    count = 0
    for i, m in enumerate(mice):
        weeks = {}
        for t, (v, s) in data[m].items():
            choices = sorted({row[i] for row in ends}) if t == 12 else splits(s, cap)
            weeks[t] = [a+b for a, b in product(splits(v, 4), choices)]
        pending = {t: {} for t in weeks}
        for j in range(1, 12):
            edges = {(x, y) for x, y in product(weeks[j], weeks[j+1]) if admissible(x, y, mode == 1)}
            if edges:
                count += 1
                pending[j][j+1] = {x for x, _ in edges}
                pending[j+1][j] = {y for _, y in edges}
        defer = (UNDER if mode == 1 else REGULAR)[i]
        roster[m] = [2 if j in defer else int(bool(pending[j])) for j in range(1, 13)]
        for t in defer:
            neighbors = sorted(pending[t])
            if not neighbors or set(neighbors).intersection(defer):
                raise ValueError("Invalid deferral list")
            labels = [["Unknownsplit"] + list(map(display, weeks[j])) for j in neighbors]
            cases = []
            for choices in product(*(range(len(row)) for row in labels)):
                # 0 rules the interval out, 1 unknown, 2 has a legal witness.
                flags = [1 if not k else 2*int(weeks[j][k-1] in pending[j][t])
                         for j, k in zip(neighbors, choices)]
                cases.append([choices, any(flags), flags])
            jobs.append([m, t, neighbors, labels, cases])
    cells = sum(roster.values(), [])
    counts = [count, len(cells)-cells.count(0), cells.count(1)]
    if tuple(counts) != COUNTS[mode]:
        raise ValueError("Unexpected aggregate totals")
    return dict(counts=counts, jobs=jobs, roster=roster)


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]/"components"/"projection.csv"
    data = {f"M{i}": {} for i in range(1, 7)}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            m, t = row["mouse"], int(row["week"])
            if not t:
                continue
            if t in data[m] or not 1 <= t <= 12:
                raise ValueError("Invalid mouse-week")
            data[m][t] = int(row["vitreous"]), int(row["structure"])
    json.dump([oracle(data, mode) for mode in range(3)], sys.stdout, separators=(",", ":"))
