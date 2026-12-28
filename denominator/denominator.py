"""Optional exact bounds for a hypothetical completion of scheduled eye grades."""
import argparse
from collections import Counter
from fractions import Fraction
from functools import lru_cache
import importlib.util
import json
from pathlib import Path
import sys


DEFAULT = Path(__file__).resolve().parents[1] / "archive"


def load_archive(directory=DEFAULT):
    spec = importlib.util.spec_from_file_location("same_eye_archive", Path(directory) / "archive.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@lru_cache(maxsize=36)
def allowed(v, s):
    return tuple((x, y) for x in (range(5) if v is None else (v,))
                 for y in (range(5) if s is None else (s,)))


@lru_cache(maxsize=128)
def transitions(before, after, v_drop, s_rise):
    """Per destination state, classify each predecessor as neither, drop only, or both."""
    return tuple(tuple(0 if v-x < v_drop else 1 + (y-s >= s_rise) for v, s in before)
                 for x, y in after)


def maximize(paths, v_drop, s_rise, weight_n, weight_d):
    """Maximize weight_n*N + weight_d*D, preferring more drops on an exact tie."""
    total_n = total_d = 0
    for path, multiplicity in paths.items():
        # Each possible current (V,S) state retains just (objective, D, N).
        previous = [(0, 0, 0)] * len(path[0])
        for a, b in zip(path, path[1:]):
            options = (previous,
                       [(z + weight_d, d+1, n) for z, d, n in previous],
                       [(z + weight_d + weight_n, d+1, n+1) for z, d, n in previous])
            previous = [max(options[event][i] for i, event in enumerate(incoming))
                        for incoming in transitions(a, b, v_drop, s_rise)]
        _, d, n = max(previous)
        total_n += n * multiplicity
        total_d += d * multiplicity
    return total_n, total_d


def rate(n, d):
    return str(Fraction(n, d)) if d else None


def endpoint(paths, v_drop, s_rise, *, lower):
    """Exact finite Dinkelbach iteration. Fractions are over the pooled eye intervals."""
    p, q, sign = (1, 1, -1) if lower else (0, 1, 1)
    while True:
        n, d = maximize(paths, v_drop, s_rise, sign*q, -sign*p)
        if d == 0:
            return None
        if q*n == p*d:
            return {"both": n, "drops": d, "fraction": rate(n, d)}
        p, q = n, d


def bounds(paths, v_drop, s_rise):
    ds = [maximize(paths, v_drop, s_rise, 0, w)[1] for w in (-1, 1)]
    ns = [maximize(paths, v_drop, s_rise, w, 0)[0] for w in (-1, 1)]
    return {"drops_range": ds, "both_range": ns, "zero_drops_possible": ds[0] == 0,
            "lower": endpoint(paths, v_drop, s_rise, lower=True),
            "upper": endpoint(paths, v_drop, s_rise, lower=False)}


def audit(data, schedule, v_drop=1, s_rise=1, *, archive=None):
    a = archive if archive is not None else load_archive()
    if any(type(x) is not int or not 1 <= x <= 4 for x in (v_drop, s_rise)):
        raise a.Invalid("Grade thresholds must be integers from 1 to 4.")
    labels = a.parse_schedule(schedule)
    eyes = a.parse(data, labels)
    animals = len({key[0] for key in eyes})
    paths = Counter()
    missing_v = missing_s = known = falls = complete = d = n = 0
    for timeline in eyes.values():
        visits = [timeline[t] for t in labels]
        paths[tuple(allowed(x.v, x.s) for x in visits)] += 1
        missing_v += sum(x.v is None for x in visits)
        missing_s += sum(x.s is None for x in visits)
        for x, y in zip(visits, visits[1:]):
            if x.v is None or y.v is None:
                continue
            known += 1
            drop = x.v - y.v >= v_drop
            falls += drop
            if x.s is None or y.s is None:
                continue
            complete += 1
            d += drop
            n += drop and y.s - x.s >= s_rise
    size = len(eyes)
    del eyes
    return dict(schema="same-eye-denominator-v1", schedule=labels,
                thresholds=dict(v_drop=v_drop, s_rise=s_rise), animals=animals, eyes=size,
                rows=size*len(labels), scheduled_pairs=size*(len(labels)-1),
                recorded=dict(v_blank=missing_v, s_blank=missing_s, v_pairs=known,
                              v_drops=falls, complete_pairs=complete, complete_drops=d,
                              both=n, complete_fraction=rate(n, d)),
                hypothetical=bounds(paths, v_drop, s_rise))


def main():
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("input", type=Path, metavar="INPUT.csv")
    cli.add_argument("--schedule", required=True)
    cli.add_argument("--v-drop", default="1")
    cli.add_argument("--s-rise", default="1")
    cli.add_argument("--archive", type=Path, default=DEFAULT, help="trusted folder containing archive.py")
    args = cli.parse_args()
    try:
        a = load_archive(args.archive)
    except OSError:
        print("Could not load the companion archive module.", file=sys.stderr)
        return 2
    try:
        with args.input.open("rb") as f:
            data = f.read(a.LIMIT + 1)
        out = audit(data, args.schedule, a.integer(args.v_drop, 1, 4),
                    a.integer(args.s_rise, 1, 4), archive=a)
    except a.Invalid as exc:
        print(str(exc), file=sys.stderr)
        return 2
    except OSError:
        print("Could not read the input file.", file=sys.stderr)
        return 2
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
