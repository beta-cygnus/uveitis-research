"""Same-eye structural sensitivity over all measured vitreous falls. Offline only."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

DEFAULT = Path(__file__).resolve().parents[1] / "archive"
KEYS = ("scheduled v_unavailable v_measured v_drop gradable ungradable "
        "ungradable_detachment erg_assessable erg_drop erg_unknown "
        "observed_rise observed_joint observed_unknown").split()
TARGETS = {"rise": "v_drop", "joint": "erg_drop", "unknown": "erg_unknown"}


def load_archive(directory=DEFAULT):
    spec = importlib.util.spec_from_file_location("archive_companion", Path(directory) / "archive.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def tags(x, y, v_drop, s_rise, erg_drop):
    yield "scheduled"
    if x.v is None or y.v is None:
        yield "v_unavailable"
        return
    yield "v_measured"
    if x.v - y.v < v_drop:
        return
    yield "v_drop"
    complete = x.s is not None and y.s is not None
    yield "gradable" if complete else "ungradable"
    if any(z.view == "ungradable" and z.reason == "detachment" for z in (x, y)):
        yield "ungradable_detachment"
    usable = x.quality == y.quality == "good" and x.erg > 0
    decline = usable and 100 * (x.erg - y.erg) >= erg_drop * x.erg
    yield "erg_assessable" if usable else "erg_unknown"
    if decline:
        yield "erg_drop"
    if complete and y.s - x.s >= s_rise:
        yield "observed_rise"
        if decline:
            yield "observed_joint"
        elif not usable:
            yield "observed_unknown"


def limits(choices, included, threshold):
    """Least and greatest attainable counts by the shared last grade."""
    states = {s: (0, 0) for s in choices[0]}
    for candidates, eligible in zip(choices[1:], included):
        next_states = {}
        for s in candidates:
            lower, upper = len(choices), -1
            for previous, (low, high) in states.items():
                # A missing image has V absent, so neither adjacent edge is eligible.
                event = int(eligible and s - previous >= threshold)
                lower = min(lower, low + event)
                upper = max(upper, high + event)
            next_states[s] = lower, upper
        states = next_states
    return min(z[0] for z in states.values()), max(z[1] for z in states.values())


def run(data, schedule, v_drop=1, s_rise=1, erg_drop=20, *, archive=None):
    a = archive if archive is not None else load_archive()
    for value, maximum in ((v_drop, 4), (s_rise, 4), (erg_drop, 100)):
        if type(value) is not int or not 1 <= value <= maximum:
            raise a.Invalid(f"Threshold must be an integer from 1 to {maximum}.")
    schedule = a.parse_schedule(schedule)
    eyes = a.parse(data, schedule)
    counts = a.Counts(KEYS)
    bounds = {k: dict(min_windows=0, max_windows=0, min_eyes=0, max_eyes=0,
                      min_animals=0, max_animals=0) for k in TARGETS}
    contributors = {(k, side): set() for k in TARGETS for side in ("min", "max")}
    for animal, side in sorted(eyes):
        timeline = eyes[animal, side]
        seq = [timeline[t] for t in schedule]
        flags = [set(tags(x, y, v_drop, s_rise, erg_drop)) for x, y in zip(seq, seq[1:])]
        for window in flags:
            counts.add(animal, window)
        choices = [range(5) if x.view == "ungradable" else (x.s,) for x in seq]
        for key, flag in TARGETS.items():
            use = [flag in window for window in flags]
            if not any(use):
                continue
            lo, hi = limits(choices, use, s_rise)
            for level, n in (("min", lo), ("max", hi)):
                bounds[key][level + "_windows"] += n
                if n:
                    bounds[key][level + "_eyes"] += 1
                    contributors[key, level].add(animal)
    for (key, level), animals in contributors.items():
        bounds[key][level + "_animals"] = len(animals)
    return dict(schema="same-eye-missing-v1", schedule=schedule,
                thresholds=dict(v_drop=v_drop, s_rise=s_rise, erg_drop=erg_drop),
                animals=len({key[0] for key in eyes}), eyes=len(eyes), rows=len(eyes) * len(schedule),
                all=counts.data, bounds=bounds)


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("input", type=Path, metavar="INPUT.csv")
    p.add_argument("--schedule", required=True)
    p.add_argument("--v-drop", default="1")
    p.add_argument("--s-rise", default="1")
    p.add_argument("--erg-drop", default="20")
    p.add_argument("--archive", type=Path, default=DEFAULT, help="trusted folder containing archive.py")
    args = p.parse_args()
    try:
        a = load_archive(args.archive)
    except OSError:
        print("Could not load the companion archive.", file=sys.stderr)
        return 2
    try:
        with args.input.open("rb") as f:
            data = f.read(a.LIMIT + 1)
        result = run(data, args.schedule, a.integer(args.v_drop, 1, 4),
                     a.integer(args.s_rise, 1, 4), a.integer(args.erg_drop, 1, 100), archive=a)
    except a.Invalid as exc:
        print(str(exc), file=sys.stderr)
        return 2
    except OSError:
        print("Could not read the input file.", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
