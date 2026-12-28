"""Two scheduled visits, two orientations, two independent readings. Local aggregates only."""
from collections import defaultdict
import json
from pathlib import Path
import re
import sys

HEADER = "study,animal,eye,day,line,image,region,masked,hyaloid,view_a,call_a,view_b,call_b,prior"
CODE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,39}")
DAY = re.compile(r"0|[1-9][0-9]{0,5}")
PRIOR = ("missed", "noted", "limited", "pending", "unknown")
UNRESOLVED = ("missing", "unread", "inadequate", "unverified_region", "unmasked",
              "uncertain", "disagreement")
PAIRS = ("visible_to_absent", "absent_to_visible", "visible_both", "absent_both")
SLOTS = ("H0", "H1", "V0", "V1")
MAX_BYTES = 6000000


class Invalid(ValueError):
    """Fixed messages only. Never echo input fields or filenames."""


def require(ok, message):
    if not ok:
        raise Invalid(message)


def parse(raw, days):
    clock = days.split(",")
    require(len(clock) == 2 and all(DAY.fullmatch(d) for d in clock)
            and int(clock[0]) < int(clock[1]), "Choose two increasing study days.")
    require(len(raw) <= MAX_BYTES and raw.isascii(), "File too large or not ASCII.")
    lines = raw.replace(b"\r\n", b"\n").decode("ascii").removesuffix("\n").split("\n")
    require(lines[0] == HEADER, "Incorrect header.")
    require(1 < len(lines) <= 40001, "Need 1 to 10000 eyes and four rows per eye.")
    images, studies, pairs = set(), set(), defaultdict(dict)
    for number, line in enumerate(lines[1:], 2):
        msg = f"Row {number} "
        values = line.split(",")
        require(len(values) == 14, msg + "has the wrong field count.")
        study, animal, eye, day, axis, image, region, mask, hyaloid, a, x, b, y, prior = values
        require(CODE.fullmatch(study) and CODE.fullmatch(animal) and eye in ("L", "R"),
                msg + "has an invalid study or eye key.")
        studies.add(study)
        require(len(studies) == 1, msg + "mixes studies.")
        require(day in clock and axis in ("H", "V"), msg + "is outside the schedule.")
        slot = axis + str(clock.index(day))
        visits = pairs[animal, eye]
        require(slot not in visits, msg + "duplicates a scheduled view.")
        require(prior in PRIOR if slot == "V1" else not prior, msg + "has an invalid prior status.")
        if not image:
            require(not any(values[6:13]), msg + "assigns readings to a missing view.")
            verdict = "missing"
        else:
            require(CODE.fullmatch(image) and image not in images, msg + "needs a unique image key.")
            images.add(image)
            require(not region or CODE.fullmatch(region), msg + "has an invalid field code.")
            require(mask in ("yes", "no", "unknown") and hyaloid in ("yes", "no", "unknown"),
                    msg + "needs a mask and hyaloid status.")
            for view, call in ((a, x), (b, y)):
                require((view == "clear" and call in ("visible", "absent", "uncertain"))
                        or (view in ("inadequate", "unread") and not call),
                        msg + "has inconsistent readability and call.")
            if "unread" in (a, b):
                verdict = "unread"
            elif "inadequate" in (a, b):
                verdict = "inadequate"
            elif not region:
                verdict = "unverified_region"
            elif mask != "yes":
                verdict = "unmasked"
            elif "uncertain" in (x, y):
                verdict = "uncertain"
            elif x != y:
                verdict = "disagreement"
            else:
                verdict = x
        visits[slot] = (verdict, region, hyaloid, prior)
    require(all(len(r) == 4 for r in pairs.values()), "Incomplete schedule. Include absent views.")
    return pairs


def transition(first, last):
    """Classify every eye exactly once. A missing landmark blocks a temporal comparison."""
    for flag in UNRESOLVED:
        if flag in (first[0], last[0]):
            return flag
    if first[1] != last[1]:
        return "different_region"
    if first[0] == last[0]:
        return first[0] + "_both"
    return first[0] + "_to_" + last[0]


def audit(raw, days):
    rows = parse(raw, days)
    groups = {
        "coverage": ("roster", "comparable_H", "comparable_V", "both_comparable"),
        "missing_images": SLOTS,
        "horizontal": (*UNRESOLVED, "different_region", *PAIRS),
        "late_V_after_H_loss": (*UNRESOLVED, "visible", "absent"),
        "exceptions": ("all", "comparable_V_pair", "hyaloid_flagged", "hyaloid_unknown",
                       "no_hyaloid_flag"),
        "prior_among_exceptions": PRIOR,
    }
    counts = {k: {s: set() for s in names} for k, names in groups.items()}
    for key, visits in rows.items():
        for slot in SLOTS:
            if visits[slot][0] == "missing":
                counts["missing_images"][slot].add(key)
        h = transition(visits["H0"], visits["H1"])
        v = transition(visits["V0"], visits["V1"])
        coverage = counts["coverage"]
        coverage["roster"].add(key)
        if h in PAIRS:
            coverage["comparable_H"].add(key)
        if v in PAIRS:
            coverage["comparable_V"].add(key)
        if h in PAIRS and v in PAIRS:
            coverage["both_comparable"].add(key)
        counts["horizontal"][h].add(key)
        final, _, _, prior = visits["V1"]
        loss = h == "visible_to_absent"
        if loss:
            counts["late_V_after_H_loss"][final].add(key)
        if not loss or final != "visible":
            require(prior != "missed", "A confirmed miss needs a qualifying two-view exception.")
            continue
        counts["exceptions"]["all"].add(key)
        if v in PAIRS:
            counts["exceptions"]["comparable_V_pair"].add(key)
        flags = [visits[k][2] for k in ("H0", "H1", "V1")]
        label = ("hyaloid_flagged" if "yes" in flags else
                 "hyaloid_unknown" if "unknown" in flags else "no_hyaloid_flag")
        counts["exceptions"][label].add(key)
        counts["prior_among_exceptions"][prior].add(key)
    return {panel: {status: {"eyes": len(keys), "mice": len({m for m, _ in keys})}
                    for status, keys in categories.items()} for panel, categories in counts.items()}


def display(report, fictional):
    if fictional:
        print("FICTIONAL EXAMPLE ONLY")
    print("Archived OCT views     H horizontal, V vertical, 0 earlier, 1 later")
    print("Category                        Eyes    Distinct mice")
    for panel, rows in report.items():
        print("\n" + ("Late V after H visible to absent" if panel == "late_V_after_H_loss"
                       else panel.replace("_", " ")))
        for name, n in rows.items():
            print(f"  {name.replace('_', ' '):<29} {n['eyes']:>4} {n['mice']:>16}")
    print("\nOnly verified misses count as added findings. Unknown views cannot confirm absence.")


def main(args):
    usage = "python -B -S pilot.py FILE.csv --days 14,21 [--json]"
    if args == ["--help"]:
        print(usage)
        return 0
    try:
        require(len(args) in (3, 4) and args[1] == "--days" and
                args[3:] in ([], ["--json"]), usage)
        path = Path(args[0])
        require(path.is_file() and not path.is_symlink(), "Choose a local CSV file.")
        with path.open("rb") as f:
            raw = f.read(MAX_BYTES+1)
        report = audit(raw, args[2])
        fictional = b"\nFICTION_ONLY," in raw
        if len(args) == 4:
            metadata = {"days": [int(v) for v in args[2].split(",")],
                        "fictional_marker_present": fictional}
            print(json.dumps({"review_context": metadata, **report}, indent=2))
        else:
            print("Study days", args[2])
            display(report, fictional)
        return 0
    except Invalid as exc:
        print(str(exc), file=sys.stderr)
    except (OSError, ValueError):
        print("Could not read the local CSV.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
