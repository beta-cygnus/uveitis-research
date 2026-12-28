"""Offline, aggregate-only audit of scheduled, same-eye observations."""
import argparse
import json
import re
import sys
from pathlib import Path
from typing import NamedTuple

HEADER = "animal,eye,visit,vitreous,structure,visibility,reason,erg,erg_quality"
LIMIT = 5_000_000
VISITS = ("clear partial ungradable missing v_blank s_blank erg_good erg_poor "
          "erg_missing erg_zero reason_none reason_whiteout reason_detachment "
          "reason_technical reason_unknown reason_absent").split()
COUNTS = ("scheduled imaging_missing ungradable v_blank paired v_drop s_rise both "
          "erg_missing erg_poor erg_zero assessable erg_drop both_assessable joint "
          "both_unknown joint_upper").split()
STRATA = ("clear", "partial", "improved", "worsened", "unavailable")
WINDOW_KEYS = COUNTS + ["no_v_drop", "s_rise_no_v_drop"]
REASONS = ("whiteout", "detachment", "technical", "unknown")


class Invalid(ValueError):
    """Safe to display. No submitted values or file paths included."""


class Visit(NamedTuple):
    v: int | None
    s: int | None
    view: str
    reason: str
    erg: int | None
    quality: str


def integer(value, low, high):
    if not isinstance(value, str) or not re.fullmatch(r"0|[1-9][0-9]{0,5}", value):
        raise Invalid("Use an unsigned integer of at most six digits, without leading zeros.")
    n = int(value)
    if not low <= n <= high:
        raise Invalid(f"Expected an integer from {low} to {high}.")
    return n


def parse_schedule(spec):
    fields = spec.split(",")
    if not 2 <= len(fields) <= 128:
        raise Invalid("Provide 2 to 128 scheduled visits.")
    schedule = [integer(x, 0, 999999) for x in fields]
    if any(x >= y for x, y in zip(schedule, schedule[1:])):
        raise Invalid("Scheduled visits must be strictly increasing.")
    return schedule


def grade(token):
    if token == "":
        return None
    if not re.fullmatch("[0-4]", token):
        raise Invalid("Expected a 0–4 grade or blank. Review lost views separately.")
    return int(token)


def row(fields, allowed):
    if len(fields) != 9:
        raise Invalid("Expected nine fields.")
    animal, eye, day, v, s, view, reason, amp, quality = fields
    if not re.fullmatch("[A-Za-z0-9][A-Za-z0-9_-]{0,31}", animal):
        raise Invalid("Invalid pseudonym.")
    if eye not in ("L", "R"):
        raise Invalid("Eye must be L or R.")
    t = integer(day, 0, 999999)
    if t not in allowed:
        raise Invalid("Visit outside the supplied schedule.")
    v, s = grade(v), grade(s)
    if view == "clear":
        valid = s is not None and reason == "none"
    elif view == "partial":
        valid = s is not None and reason in REASONS
    elif view == "ungradable":
        valid = s is None and reason in REASONS
    elif view == "missing":
        valid = v is None and s is None and reason == "absent"
    else:
        raise Invalid("Unknown visibility category.")
    if not valid:
        raise Invalid("Visibility, reason or grade fields are inconsistent.")
    if quality == "missing" and amp == "":
        erg = None
    elif quality in ("good", "poor") and re.fullmatch(r"[0-9]{1,8}(?:\.[0-9]{1,6})?", amp):
        whole, _, frac = amp.partition(".")
        erg = int(whole + frac.ljust(6, "0"))
    else:
        raise Invalid("Check ERG amplitude and quality.")
    return (animal, eye), t, Visit(v, s, view, reason, erg, quality)


def parse(data, schedule):
    if len(data) > LIMIT or not data.isascii():
        raise Invalid("Use plain ASCII, at most 5,000,000 bytes.")
    data = data.replace(b"\r\n", b"\n").removesuffix(b"\n")
    if b"\r" in data or not 1 <= data.count(b"\n") <= 50_000:
        raise Invalid("Expected an LF or CRLF header and 1–50,000 data rows.")
    lines = data.decode("ascii").split("\n")
    if lines[0] != HEADER:
        raise Invalid("Use the exact nine-column header.")
    eyes = {}
    allowed = set(schedule)
    for index, line in enumerate(lines[1:], 2):
        try:
            if len(line) > 128:
                raise Invalid("Row exceeds the allowed field sizes.")
            key, visit, observation = row(line.split(","), allowed)
            timeline = eyes.setdefault(key, {})
            if visit in timeline:
                raise Invalid("Repeated eye and visit.")
            timeline[visit] = observation
        except Invalid as exc:
            raise Invalid(f"Row {index}. {exc}") from None
    if any(len(timeline) != len(schedule) for timeline in eyes.values()):
        raise Invalid("A scheduled row is absent. Supply explicit missing records for each eye.")
    return eyes


class Counts:
    """Process one animal at a time, counting each animal once per category."""

    def __init__(self, keys=COUNTS):
        self.data = {k: [0, 0] for k in keys}
        self.last = {}

    def add(self, animal, keys):
        for k in keys:
            self.data[k][0] += 1
            if self.last.get(k) != animal:
                self.data[k][1] += 1
                self.last[k] = animal


def visit_tags(x):
    yield x.view
    yield "reason_" + x.reason
    yield "erg_" + x.quality
    if x.v is None:
        yield "v_blank"
    if x.s is None:
        yield "s_blank"
    if x.erg == 0:
        yield "erg_zero"


def stratum(x, y):
    if x.view not in ("clear", "partial") or y.view not in ("clear", "partial"):
        return "unavailable"
    if x.view == y.view:
        return x.view
    return "improved" if y.view == "clear" else "worsened"


def tags(x, y, v_drop, s_rise, erg_drop):
    yield "scheduled"
    if "missing" in (x.view, y.view):
        yield "imaging_missing"
        return
    if "ungradable" in (x.view, y.view):
        yield "ungradable"
        return
    if x.v is None or y.v is None:
        yield "v_blank"
        return
    yield "paired"
    v = x.v - y.v >= v_drop
    s = y.s - x.s >= s_rise
    if v:
        yield "v_drop"
    if s:
        yield "s_rise"
    both = v and s
    if both:
        yield "both"
    if "missing" in (x.quality, y.quality):
        yield "erg_missing"
    elif "poor" in (x.quality, y.quality):
        yield "erg_poor"
    elif x.erg == 0:
        yield "erg_zero"
    else:
        yield "assessable"
        if both:
            yield "both_assessable"
        if (x.erg - y.erg) * 100 >= x.erg * erg_drop:
            yield "erg_drop"
            if both:
                yield "joint"
                yield "joint_upper"
        return
    if both:
        yield "both_unknown"
        yield "joint_upper"


def audit(data, schedule, v_drop=1, s_rise=1, erg_drop=20):
    """Input is bytes and an explicit comma-separated schedule. No identifiers returned."""
    for value, maximum in ((v_drop, 4), (s_rise, 4), (erg_drop, 100)):
        if type(value) is not int or not 1 <= value <= maximum:
            raise Invalid(f"Threshold must be an integer from 1 to {maximum}.")
    schedule = parse_schedule(schedule)
    eyes = parse(data, schedule)
    visits, total = Counts(VISITS), Counts()
    intervals = [Counts() for _ in schedule[1:]]
    strata = {name: Counts() for name in STRATA}
    cells = [{name: Counts(WINDOW_KEYS) for name in STRATA} for _ in intervals]
    for animal, side in sorted(eyes):
        timeline = eyes[animal, side]
        for t in schedule:
            visits.add(animal, visit_tags(timeline[t]))
        for i, (start, end) in enumerate(zip(schedule, schedule[1:])):
            x, y = timeline[start], timeline[end]
            events = tuple(tags(x, y, v_drop, s_rise, erg_drop))
            view = stratum(x, y)
            for target in (total, intervals[i], strata[view]):
                target.add(animal, events)
            # Count each comparator animal directly. Fellow eyes can be on opposite sides.
            if "paired" in events and "v_drop" not in events:
                events += ("no_v_drop",)
                if "s_rise" in events:
                    events += ("s_rise_no_v_drop",)
            cells[i][view].add(animal, events)
    return {
        "schema": "same-eye-v1", "schedule": schedule,
        "thresholds": dict(v_drop=v_drop, s_rise=s_rise, erg_drop=erg_drop),
        "animals": len({key[0] for key in eyes}), "eyes": len(eyes),
        "rows": len(eyes) * len(schedule),
        "visits": visits.data, "all": total.data,
        "by_interval": [
            dict(start=start, end=end, counts=c.data)
            for start, end, c in zip(schedule, schedule[1:], intervals)
        ],
        "by_visibility": {name: c.data for name, c in strata.items()},
        "by_window_view": [
            dict(start=start, end=end, by_visibility={name: c.data for name, c in group.items()})
            for start, end, group in zip(schedule, schedule[1:], cells)
        ],
    }


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("input", type=Path, metavar="INPUT.csv")
    p.add_argument("--schedule", required=True, help="prespecified visits such as 0,7,14")
    p.add_argument("--v-drop", default="1")
    p.add_argument("--s-rise", default="1")
    p.add_argument("--erg-drop", default="20", help="integer percentage, example default 20")
    args = p.parse_args()
    try:
        with args.input.open("rb") as f:
            data = f.read(LIMIT + 1)
        result = audit(data, args.schedule, integer(args.v_drop, 1, 4),
                       integer(args.s_rise, 1, 4), integer(args.erg_drop, 1, 100))
    except Invalid as exc:
        print(str(exc), file=sys.stderr)
        return 2
    except OSError:
        print("Could not read the input file.", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
