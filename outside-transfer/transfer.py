"""Exact conditional sampling calculations on public control ratios. Python 3.10+."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as F
from functools import lru_cache
import hashlib
import io
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
PANELS = {"DMDnull": 12, "Mdx": 16, "Mdx2cv": 16, "Mdx5cv": 16}
OLDER = "Mdx52"
SIDES = ["right", "balanced", "left"]
GRID = ("condition shortfall_pct size right_hits_in_60 left_hits_in_60 "
        "right balanced left right_only either_fixed_pass_not_both left_only "
        "both_fixed_pass right_minus_left_pp right_q025 right_q975 "
        "balanced_q025 balanced_q975 left_q025 left_q975").split()
STRESS = ("condition sample mice right_min right_max balanced_min balanced_max "
          "left_min left_max difference_min_pp difference_max_pp").split()


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def load(folder):
    raw = (folder / "ratios.csv").read_bytes().replace(b"\r\n", b"\n")
    require(hashlib.sha256(raw).hexdigest() ==
            "b56b248ef2e48d0aabf01feada620b1997d05118ddef8457d9aba95574decbab",
            "Ratio source changed")
    data = list(csv.DictReader(io.StringIO(raw.decode("utf8"))))
    require(Counter(r["control_panel"] for r in data) == PANELS | {OLDER: 6}, "Panel sizes")
    records = [(r["control_panel"], F(r["dark_0.3"]), F(r["light_0.3"])) for r in data]
    require(all(a > 0 and b > 0 for _, a, b in records), "Incomplete or nonpositive pair")
    return records


def classify(q, p):
    require(0 < p < 100 and q > 0, "Need positive ratio and percentage in (0,100)")
    cut = F(100 - p, 100)
    return "R" if q <= cut else "L" if q * cut >= 1 else "N"


def categories(rows, index, p):
    c = Counter(classify(row[index], p) for row in rows)
    return c["R"], c["L"], c["N"]


def splits(r, l, other, m):
    """Numbers from 3 classes and subset multiplicity. Samples are unordered."""
    for a in range(max(0, m - l - other), min(m, r) + 1):
        for b in range(max(0, m - a - other), min(l, m - a) + 1):
            c = m - a - b
            yield a, b, c, comb(r, a) * comb(l, b) * comb(other, c)


@lru_cache(None)
def exact(r, l, other, m):
    """All-right, balanced, all-left PMFs and a joint fixed-side decision table."""
    n = r + l + other
    require(min(r, l, other) >= 0 and 0 < m <= n and m % 2 == 0, "Invalid sample")
    half = m // 2
    den = comb(n, m)
    balance_count = comb(m, half)
    right, bal, left = [[0] * (m + 1) for _ in SIDES]
    joint = [0] * 4  # neither, only left, only right, both
    for a, b, c, w in splits(r, l, other, m):
        right[a] += w
        left[b] += w
        joint[2 * (a >= half) + (b >= half)] += w
        for x, y, _, v in splits(a, b, c, half):
            # x right-pass mice receive right. b-y left-pass mice receive left.
            bal[x + b - y] += w * v
    probs = tuple(tuple(F(w, denom) for w in weights) for weights, denom in
                  [(right, den), (bal, den * balance_count), (left, den), (joint, den)])
    require(all(sum(row) == 1 for row in probs), "Probability total")
    require(sum(probs[0][half:]) == sum(probs[3][2:]) and
            sum(probs[2][half:]) == probs[3][1] + probs[3][3], "Joint count")
    return probs


def rates(counts, m=6):
    p = exact(*counts, m)
    right, balanced, left = (sum(v[m // 2:]) for v in p[:3])
    return right, balanced, left, 100 * (right - left)


def quantile(dist, q):
    mass = F()
    for k, p in enumerate(dist):
        mass += p
        if mass >= q:
            return k
    raise ValueError("Invalid quantile")


def adverse(counts, missing, m=6):
    """All attainable class compositions after 'missing' whole mice are dropped."""
    r, l, other = counts
    require(0 <= missing <= sum(counts) - m, "Missing count")
    return [rates((r - x, l - y, other - z), m) for x, y, z, _ in splits(*counts, missing)]


def joint_omission(records, maximum=6):
    """Extrema after deleting the same animals in dark and light. Percent-point units."""
    rows = [row for row in records if row[0] in PANELS]
    original = categories(rows, 1, 20)[:2] + categories(rows, 2, 20)[:2]
    feasible = [set() for _ in range(maximum + 1)]
    feasible[0].add(original)
    for _, dark, light in rows:
        d, l = classify(dark, 20), classify(light, 20)
        for k in range(maximum, 0, -1):
            for a, b, c, e in feasible[k - 1]:
                feasible[k].add((a - (d == "R"), b - (d == "L"),
                                 c - (l == "R"), e - (l == "L")))
    output = []
    for k, options in enumerate(feasible):
        n = len(rows) - k
        contrasts = [rates((c, e, n - c - e))[-1] - rates((a, b, n - a - b))[-1]
                     for a, b, c, e in options]
        output.append((min(contrasts), max(contrasts)))
    return output


def fmt(row):
    return [f"{float(x):.10f}" if isinstance(x, F) else str(x) for x in row]


def tables(all_rows):
    current = [row for row in all_rows if row[0] != OLDER]
    grid, stress = [], []
    for i, mode in enumerate(("dark", "light"), 1):
        for cut in (10, 20, 30):
            c = categories(current, i, cut)
            for m in (4, 6, 8):
                pmfs = exact(*c, m)
                r, b, l, diff = rates(c, m)
                _, l_only, r_only, both = pmfs[3]
                spread = [quantile(v, q) for v in pmfs[:3] for q in (F(1, 40), F(39, 40))]
                grid.append(fmt([mode, cut, m, c[0], c[1], r, b, l, r_only, r_only + l_only,
                                 l_only, both, diff, *spread]))

        def add(name, n, vectors):
            interval = [bound(col) for col in zip(*vectors) for bound in (min, max)]
            stress.append(fmt([mode, name, n, *interval]))

        def one(name, subset):
            values = rates(categories(subset, i, 20))
            add(name, len(subset), [values])
            return values

        one("current", current)
        panel_rates = []
        for tag in PANELS:
            panel_rates.append(one("only_" + tag, [r for r in current if r[0] == tag]))
            one("omit_" + tag, [r for r in current if r[0] != tag])
        add("uniform_panel_first", len(current),
            [[sum(v) / len(panel_rates) for v in zip(*panel_rates)]])
        one("include_prior", all_rows)
        for k in (1, 6):
            add("omit_any_" + str(k), len(current) - k, adverse(categories(current, i, 20), k))
    return grid, stress


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outside", type=Path, default=HERE.parent / "outside")
    args = parser.parse_args()
    data = load(args.outside)
    a, b = tables(data)
    for path, table in (("scenarios.csv", [GRID] + a), ("sensitivity.csv", [STRESS] + b)):
        with (HERE / path).open(encoding="utf8", newline="") as f:
            require(list(csv.reader(f)) == table, "Summary mismatch in " + path)
    print("PASS 18 design comparisons and 26 sensitivities using 60 primary controls")
    for k, (low, high) in enumerate(joint_omission(data)):
        print(f"{k} omitted, light minus dark fixed-side gaps, pp: {float(low):.6f} to {float(high):.6f}")
