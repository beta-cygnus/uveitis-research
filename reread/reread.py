"""Post hoc equal-budget archive comparison. Python 3.10+, standard library only."""
import argparse
import csv
from fractions import Fraction
from hashlib import sha256
import io
from itertools import product
from math import comb
from pathlib import Path


HERE = Path(__file__).resolve().parent
PAIRS = HERE.parent / "side" / "pairs.csv"
SHA = "c2bd520c128b2940f9f9355b9d3fb778d855a277a400fa0b38dc14022087b1b9"


def read(path):
    text = path.read_text(encoding="ascii")
    if sha256(text.encode("ascii")).hexdigest() != SHA:
        raise ValueError("Expected the exact side/pairs.csv table with LF or CRLF line endings")
    panels = {}
    for row in csv.DictReader(io.StringIO(text)):
        grades = [row[f"{t}_{e}"] for t in ("day21", "day27", "hist28") for e in "RL"]
        panels.setdefault(row["panel"], []).append(tuple(int(x) if x else None for x in grades))
    return panels


def states(row, cut):
    """Collapse all completions to the features needed for the comparison."""
    def maxima(x, y):
        return set(max(i, j) for i in (range(5) if x is None else [x])
                   for j in (range(5) if y is None else [y]))
    abhs = product(*(maxima(x, y) for x, y in zip(row[::2], row[1::2])))
    # Day-21 status does not matter for mice already selected on day 27.
    return sorted({(a >= cut and b < cut, min(b, cut), h >= cut) for a, b, h in abhs})


def select(ab, cut):
    """Return selection indices from fundus grades only. No ordering by row or outcome."""
    candidates = {i for i, (_, b) in enumerate(ab) if b < cut}
    history = {i for i in candidates if ab[i][0]}
    k = len(history)
    if not k:
        return candidates, history, set(), set(), None
    boundary = sorted((ab[i][1] for i in candidates), reverse=True)[k-1]
    fixed = {i for i in candidates if ab[i][1] > boundary}
    tied = {i for i in candidates if ab[i][1] == boundary}
    return candidates, history, fixed, tied, boundary


def evaluate(records, cut):
    candidates, history, fixed, tied, boundary = select([(a, b) for a, b, h in records], cut)
    positives = {i for i, (_, _, h) in enumerate(records) if h}
    k = len(history)
    hits = len(positives & history)
    certain = len(positives & fixed)
    t, m, r = len(tied), len(positives & tied), k - len(fixed)
    ways = {certain+j: comb(m, j) * comb(t-m, r-j)
            for j in range(max(0, r-(t-m)), min(r, m)+1)}
    if sum(ways.values()) != comb(t, r):
        raise ArithmeticError("Tie subset count")
    mean = Fraction(sum(n*w for n, w in ways.items()), sum(ways.values()))
    return dict(mice=len(records), high=len(positives), candidates=len(candidates),
                candidate_high=len(candidates & positives), k=k, history_hits=hits,
                history_other=k-hits, history_missed=len(candidates & positives)-hits,
                cutoff=boundary, fixed=len(fixed), fixed_hits=certain, tied=t, tied_hits=m,
                take_tied=r, d27_min=min(ways), d27_mean=mean, d27_max=max(ways),
                gain_min=hits-max(ways), gain_mean=hits-mean, gain_max=hits-min(ways),
                yield_frequency=" ".join(f"{n}:{w}" for n, w in sorted(ways.items())))


def limits(choices, cut):
    """Extrema of jointly recalculated policies, never subtraction of unrelated limits."""
    keys = ("high", "candidates", "candidate_high", "k", "history_hits",
            "history_missed", "gain_min", "gain_mean", "gain_max")
    values = {k: set() for k in keys}
    for rows in choices:
        result = evaluate(rows, cut)
        for key in keys:
            values[key].add(result[key])
    return {f"{key}_{op}": fun(vals) for key, vals in values.items()
            for op, fun in (("lo", min), ("hi", max))}


def derive(panels):
    observed, sensitivity = [], []
    for panel, rows in panels.items():
        for cut in (3, 4):
            header = dict(panel=panel, threshold=cut)
            complete = [states(x, cut)[0] for x in rows if None not in x]
            observed.append(dict(**header, source_mice=len(rows), excluded=len(rows)-len(complete),
                                 **evaluate(complete, cut)))
            completions = product(*(states(x, cut) for x in rows))
            deletions = (complete[:i] + complete[i+1:] for i in range(len(complete)))
            for mode, options in (("complete_blanks", completions), ("omit_one", deletions)):
                sensitivity.append(dict(**header, check=mode, **limits(options, cut)))
    return {"results.csv": render(observed), "stress.csv": render(sensitivity)}


def render(rows):
    stream = io.StringIO()
    w = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return stream.getvalue()


def main():
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("--pairs", type=Path, default=PAIRS)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    for name, text in derive(read(args.pairs)).items():
        path = HERE / name
        if args.write:
            path.write_text(text, encoding="ascii", newline="")
        elif path.read_text(encoding="ascii") != text:
            raise ValueError("Mismatch in " + name)
    print("Checked six separate panels, two thresholds, ties, completions and omissions.")


if __name__ == "__main__":
    main()
