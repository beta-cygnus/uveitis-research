"""Aggregate same-eye structural grades at the next scheduled visit. Offline only."""
import argparse
import importlib.util
import json
import sys
from pathlib import Path


DEFAULT = Path(__file__).resolve().parents[1] / "archive"
KEYS = ("clear_both no_next eligible next_missing next_ungradable next_partial "
        "next_clear retained below retained_upper retained_assessable "
        "retained_joint retained_unknown").split()


def load_archive(directory=DEFAULT):
    """Import the trusted companion parser from a fixed path, never the CSV directory."""
    spec = importlib.util.spec_from_file_location("same_eye_archive", Path(directory) / "archive.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def classify(a, x, y, z, v_drop, s_rise, erg_drop):
    if a.stratum(x, y) != "clear":
        return
    events = set(a.tags(x, y, v_drop, s_rise, erg_drop))
    if "both" not in events:
        return
    yield "clear_both"
    if z is None:
        yield "no_next"
        return
    yield "eligible"
    yield "next_" + z.view
    if z.view != "clear":
        yield "retained_upper"
        return
    if z.s - x.s < s_rise:
        yield "below"
        return
    yield "retained"
    yield "retained_upper"
    yield "retained_assessable" if "both_assessable" in events else "retained_unknown"
    if "joint" in events:
        yield "retained_joint"


def audit(data, schedule, v_drop=1, s_rise=1, erg_drop=20, *, archive=None):
    a = archive if archive is not None else load_archive()
    for value, maximum in ((v_drop, 4), (s_rise, 4), (erg_drop, 100)):
        if type(value) is not int or not 1 <= value <= maximum:
            raise a.Invalid(f"Threshold must be an integer from 1 to {maximum}.")
    schedule = a.parse_schedule(schedule)
    eyes = a.parse(data, schedule)
    windows = list(zip(schedule, schedule[1:], schedule[2:] + [None]))
    total = a.Counts(KEYS)
    intervals = [a.Counts(KEYS) for _ in windows]
    # Counts relies on all rows for each animal being contiguous, across both eyes.
    for animal, side in sorted(eyes):
        t = eyes[animal, side]
        for (start, end, following), counts in zip(windows, intervals):
            keys = tuple(classify(a, t[start], t[end], t.get(following), v_drop, s_rise, erg_drop))
            total.add(animal, keys)
            counts.add(animal, keys)
    return {
        "schema": "same-eye-persistence-v1", "schedule": schedule,
        "thresholds": dict(v_drop=v_drop, s_rise=s_rise, erg_drop=erg_drop),
        "animals": len({key[0] for key in eyes}), "eyes": len(eyes),
        "rows": len(eyes) * len(schedule), "all": total.data,
        "by_interval": [
            dict(start=start, end=end, next=following, counts=c.data)
            for (start, end, following), c in zip(windows, intervals)
        ],
    }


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
        print("Could not load the companion archive module.", file=sys.stderr)
        return 2
    try:
        with args.input.open("rb") as stream:
            data = stream.read(a.LIMIT + 1)
        result = audit(data, args.schedule, a.integer(args.v_drop, 1, 4),
                       a.integer(args.s_rise, 1, 4), a.integer(args.erg_drop, 1, 100),
                       archive=a)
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
