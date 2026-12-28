"""Replay a fixed retrieval list under sparse uncertainty in recorded sums. Python 3.9+."""
import argparse
import csv
from itertools import product
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[2] / "components" / "projection.csv"
MICE = tuple("M" + str(i) for i in range(1, 7))
WINDOWS = set(product(MICE, range(1, 12)))
VISITS = set(product(MICE, range(1, 13)))
ZERO, PLUS, BOTH = (0,), (0, 1), (0, -1, 1)


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def load(path):
    data = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            key = row["mouse"], int(row["week"])
            if key[1] == 0:
                continue
            v, s = int(row["vitreous"]), int(row["structure"])
            check(key not in data and 0 <= v <= 8 and 0 <= s <= 6, key)
            data[key] = v, s
    check(set(data) == VISITS, "Need one record per mouse and week 1 through 12")
    return data


def splits(total, cap):
    return [(x, total-x) for x in range(cap+1) if 0 <= total-x <= cap]


def terminal(data):
    # Each allowed mouse-specific end state must extend to a complete terminal roster.
    choices = [splits(data[m, 12][1], 3) for m in MICE]
    rosters = [row for row in product(*choices) if sum(x.count(3) for x in row) == 6]
    check(rosters, "Terminal constraint infeasible")
    ends = {m: {row[i] for row in rosters} for i, m in enumerate(MICE)}
    check(ends["M6"] == {(1, 2), (2, 1)}, "M6 terminal split changed")
    return ends


def candidates(data, ends, v_errors, s_errors, budget, latent=False):
    # Costs apply to distinct sum cells across the archive. For an individual
    # window all other nonterminal cells may be left unchanged.
    def states(m, week):
        v, s = data[m, week]
        edits = [(0, 0)] if week == 12 else product(v_errors, s_errors)
        for dv, ds in edits:
            cost = abs(dv) + abs(ds)
            if cost > budget:
                continue
            opts = ends[m] if week == 12 else splits(s+ds, 3)
            for vv, ss in product(splits(v+dv, 4), opts):
                yield vv, ss, cost

    keep = set()
    for m, t in WINDOWS:
        for (v, s, a), (w, r, b) in product(states(m, t), states(m, t+1)):
            if a+b > budget:
                continue
            # Separate U sensitivity only. With exact sums and at most one
            # under-read, only a correction at the later eye can add a rise.
            if any(v[i] > w[i] and r[i] + int(latent and w[i] >= 2) > s[i]
                   for i in (0, 1)):
                keep.add((m, t))
                break
    return keep


def visits(windows):
    return {(m, u) for m, t in windows for u in (t, t+1)}


def main(path):
    data = load(path)
    ends = terminal(data)
    base = candidates(data, ends, ZERO, ZERO, 0)
    first = {("M1", 4), ("M3", 2), ("M3", 3), ("M6", 2), ("M6", 3)}
    signed = first | {("M4", 11)}
    scenarios = [
        ("exact", ZERO, ZERO, 0, 50, 58, set()),
        ("one +1 S", ZERO, PLUS, 1, 55, 63, first),
        ("one +/-1 S", ZERO, BOTH, 1, 56, 65, signed),
        ("one +/-1 V or S", BOTH, BOTH, 1, 57, 65, signed | {("M6", 6)}),
        ("two +/-1 V or S", BOTH, BOTH, 2, 65, 71, WINDOWS - base - {("M5", 1)}),
        ("three +/-1 V or S", BOTH, BOTH, 3, 66, 72, WINDOWS - base),
        ("one latent U", ZERO, ZERO, 0, 55, 65, signed - {("M6", 3)}),
    ]
    print("scenario,windows,visits,visits_avoided,additional_starts")
    for label, v, s, budget, nw, nr, additions in scenarios:
        keep = candidates(data, ends, v, s, budget, latent=label == "one latent U")
        n = len(visits(keep))
        check(keep == base | additions and (len(keep), n) == (nw, nr), label)
        extra = " ".join(f"{m}w{t}" for m, t in sorted(keep - base))
        print(label, len(keep), n, len(VISITS)-n, extra, sep=",")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("projection", nargs="?", type=Path, default=SOURCE)
    main(parser.parse_args().projection)
