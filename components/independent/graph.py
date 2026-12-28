"""Independent integer optimization for the Shome component projection.

Read the published numerical projection only. Write 24 aggregate CSV rows to
standard output. This check neither assigns eyes nor estimates probabilities.
"""
import argparse
import csv
import sys
from fractions import Fraction
from itertools import pairwise, product
from pathlib import Path
from typing import NamedTuple

MICE = tuple(f"M{i}" for i in range(1, 7))
SCORES = ("total", "omit_S", "omit_SR", "vitreous")
HEADER = ("score", "subset", "cap", "k", "joint_min", "joint_max",
          "ratio_min_n", "ratio_min_d", "ratio_max_n", "ratio_max_d")
PROJECTION = Path(__file__).resolve().parents[1] / "projection.csv"


class Visit(NamedTuple):
    three: int
    upper: int
    structure: int
    vitreous: int
    layer: int


def require(ok, message):
    if not ok:
        raise ValueError(message)


def cohort(path):
    """Validate the design needed by the endpoint shortcut below."""
    possible = {(sum(t), sum(min(x, 4) for x in t))
                for t in product(range(9), repeat=3)}
    data = {m: [] for m in MICE}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        require(tuple(next(reader, ())) == ("mouse", "week", *Visit._fields),
                "unexpected projection header")
        for m, week, *fields in reader:
            require(m in data and week == str(len(data[m])), "unexpected visit order")
            v = Visit(*map(int, fields))
            require((v.three, v.upper) in possible, "impossible fundus projection")
            require(0 <= v.structure <= 6 and 0 <= v.vitreous <= 8 and 0 <= v.layer <= 8,
                    "impossible component")
            require(week != "0" or not any(v), "unexpected baseline")
            data[m].append(v)
    require(all(len(t) == 13 for t in data.values()), "incomplete projection")
    require([t[-1].structure for t in data.values()] == [5, 5, 5, 6, 5, 3],
            "terminal shortcut does not apply")
    # At cap 3, each terminal 5 contributes a single 3 and 6 contributes two.
    # To reach exactly six final threes M6 must finish at 1+2 in either order.
    return [visits[1:] for visits in data.values()]


def states(v, score, cap, forbid_three=False):
    """One unordered pair of (S, reported score) per feasible configuration."""
    require(score in SCORES and cap in (3, 4), "unexpected model")
    # Add possible sub-scores separately. For the initial three fundus
    # components all integers between three-upper and upper are attainable.
    terms = [(v.vitreous, 4)]
    if score != "vitreous":
        terms.append((v.three, v.upper))
    if score in ("total", "omit_S"):
        terms.append((v.layer, 4))
    parts = {(0, 0)}
    for total, upper in terms:
        parts = {(a+x, b+total-x) for a, b in parts
                 for x in range(max(0, total-upper), min(total, upper)+1)}
    choices = set()
    for a, b in parts:
        for c in range(cap+1):
            d = v.structure-c
            if not 0 <= d <= cap or (forbid_three and 3 in (c, d)):
                continue
            pair = ((c, a+c if score == "total" else a),
                    (d, b+d if score == "total" else b))
            choices.add(tuple(sorted(pair)))
    require(choices, "no feasible bilateral state")
    return sorted(choices)


def graph(visits, score, cap, k, restricted, terminal=False):
    """Keep shared visits. A masked edge still links two successive states."""
    require(k in (1, 2) and len(visits) >= 2, "invalid interval specification")
    choices = [states(v, score, cap, terminal and i == len(visits)-1)
               for i, v in enumerate(visits)]
    layers = []
    for before, after in pairwise(choices):
        gap = sum(x[1] for x in before[0]) - sum(x[1] for x in after[0])
        eligible = not restricted or gap >= k
        layer = []
        for v in after:
            incoming = set()
            for a, u in enumerate(before):
                for w in (v, v[::-1]):
                    n = d = 0
                    if eligible:
                        for (s0, q0), (s1, q1) in zip(u, w):
                            if q0-q1 >= k:
                                d += 1
                                n += s1-s0 >= k
                    incoming.add((a, n, d))
            layer.append(sorted(incoming))
        layers.append(layer)
    return len(choices[0]), layers


def best(graphs, sign, num=0, den=1):
    """Maximize sign*(den*N - num*D) over full histories, then maximize D."""
    total_n = total_d = 0
    for start, layers in graphs:
        vec = [(0, 0, 0)]*start
        for layer in layers:
            vec = [max((vec[a][0]+sign*(den*n-num*d), vec[a][1]+d, vec[a][2]+n)
                       for a, n, d in incoming) for incoming in layer]
        _, d, n = max(vec)
        total_n += n
        total_d += d
    return total_n, total_d


def fraction_bound(graphs, sign):
    """Exact Dinkelbach iterations. Return a jointly attainable, unreduced pair."""
    # Starting above the minimum or below the maximum means a path with
    # D=0 cannot win against every positive D, including on objective ties.
    q = Fraction(1 if sign < 0 else 0)
    seen = set()
    while q not in seen:
        seen.add(q)
        n, d = best(graphs, sign, q.numerator, q.denominator)
        if not d:
            return None  # no declining eye interval on any feasible path
        if q == Fraction(n, d):
            return n, d
        q = Fraction(n, d)
    raise ArithmeticError("fractional search cycled")


def results(path):
    groups = cohort(path)
    for cap, k in ((3, 1), (3, 2), (4, 1)):
        for score in SCORES:
            for subset in ("all", "declining"):
                graphs = [graph(rows, score, cap, k, subset == "declining",
                                terminal=(cap == 3 and i == 6))
                          for i, rows in enumerate(groups, 1)]
                joint = [best(graphs, sign)[0] for sign in (-1, 1)]
                ratios = [fraction_bound(graphs, sign) for sign in (-1, 1)]
                require(None not in ratios, "undefined fraction in published cases")
                yield score, subset, cap, k, *joint, *ratios[0], *ratios[1]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--projection", type=Path, default=PROJECTION)
    report = list(results(parser.parse_args().projection))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(HEADER)
    writer.writerows(report)
