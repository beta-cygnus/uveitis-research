"""Offline compatibility check of accepted a and b magnitudes from the same eye."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "observed"))
from observed import fit

HEADER = "animal,eye,visit,step,a_uv,b_uv,accepted"
LABELS = {
    "gain_only": "Gain alone suffices",
    "shift_within": "Shift required, within bound",
    "shift_exceeds": "Shift required, exceeds bound",
    "incompatible": "No common gain even with unrestricted shifts",
}
MAX_ROWS, MAX_STEPS, MAX_BYTES = 2048, 16, 200000
NUMBER = re.compile(r"(?:0|[1-9][0-9]{0,5})(?:\.[0-9]{1,6})?")
INDEX = re.compile(r"0|[1-9][0-9]{0,3}")
CODE = re.compile(r"[A-Z][A-Z0-9_-]{0,23}")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def decimal(value):
    require(type(value) in (str, int), "Use exact decimal strings or integers.")
    text = str(value)
    require(NUMBER.fullmatch(text), "Expected a nonnegative plain decimal, up to 6+6 digits.")
    return Fraction(text)


def parse(text):
    require(isinstance(text, str) and text.isascii() and len(text) <= MAX_BYTES,
            "Use a small ASCII file.")
    lines = text.replace("\r\n", "\n").removesuffix("\n").split("\n")
    require(lines[0] == HEADER, "Incorrect CSV header.")
    require(1 <= len(lines)-1 <= MAX_ROWS, "Expected 1 to 2048 data rows.")
    records, visits, steps, markers = {}, set(), set(), set()
    for n, line in enumerate(lines[1:], 2):
        fields = line.split(",")
        require(len(fields) == 7, f"Row {n}: expected seven fields.")
        animal, eye, v, s, a, b, accepted = fields
        require(CODE.fullmatch(animal) and eye in ("L", "R"), f"Row {n}: invalid code or side.")
        require(INDEX.fullmatch(v) and INDEX.fullmatch(s) and s != "0",
                f"Row {n}: invalid visit or strength code.")
        require(accepted == "yes", f"Row {n}: quality acceptance not confirmed.")
        x, y = decimal(a), decimal(b)
        require(min(x, y) > 0, f"Row {n}: amplitudes must be positive.")
        series = records.setdefault((animal, eye), {})
        require((v, s) not in series, f"Row {n}: duplicate eye, visit and strength.")
        series[v, s] = x, y
        visits.add(v)
        steps.add(s)
        markers.add(animal.startswith("DEMO_"))
    require(len(markers) == 1, "Mixed fictional and unmarked codes.")
    require("0" in visits and len(visits) > 1, "Need baseline 0 and a later visit.")
    require(len(steps) <= MAX_STEPS, "At most 16 strengths.")
    # Keys are unique and subsets of this product. Equal size proves completeness.
    require(len(records)*len(steps)*len(visits) == len(lines)-1,
            "Incomplete links. Check all eyes, visits and strengths.")
    return records, sorted(visits-{"0"}, key=int), sorted(steps, key=int), markers.pop()


def counts(keys):
    return dict(comparisons=len(keys), eyes=len(set(keys)), animals=len({a for a, _ in keys}))


def audit(text, offset_uv, error_pct):
    bound, pct = decimal(offset_uv), decimal(error_pct)
    require(pct <= 50, "Error allowance must be between 0 and 50 percent.")
    records, later, steps, fictional = parse(text)
    groups = {name: [] for name in LABELS}
    maxima = []
    for eye, rows in records.items():
        for v in later:
            # At nonzero tolerance the baseline is re-fit for each comparison.
            paired = [(*rows["0", s], *rows[v, s]) for s in steps]
            result = fit(paired, pct)
            label = "incompatible"
            if result is not None:
                m = result.minimum_uv
                maxima.append(m)
                label = ("gain_only" if m == 0 else
                         "shift_within" if m <= bound else "shift_exceeds")
            groups[label].append(eye)
    total = counts([key for keys in groups.values() for key in keys])
    return dict(fictional=fictional, offset_uv=str(bound), error_pct=str(pct),
                steps=len(steps), later_visits=len(later), total=total,
                by_result={label: counts(keys) for label, keys in groups.items()},
                max_finite_min_uv=str(max(maxima)) if maxima else None)


def describe(r):
    heading = "FICTIONAL EXAMPLE" if r["fictional"] else "LOCAL RECORDING CHECK"
    print(heading, " |  Each eye and later visit compared separately with visit 0.")
    print(f"Strengths: {r['steps']}   Later visits: {r['later_visits']}")
    print(f"Offset bound: {r['offset_uv']} uV   Relative allowance per value: {r['error_pct']}%")
    if r["error_pct"] == "0":
        print("Exact reported values assumed, without rounding tolerance.")
    print(f"{'Result':47} {'Pairs':>6} {'Eyes':>6} {'Animals':>8}")
    for label, values in [("Total", r["total"]), *r["by_result"].items()]:
        print(f"{LABELS.get(label, label):47} {values['comparisons']:6} "
              f"{values['eyes']:6} {values['animals']:8}")
    maximum = r["max_finite_min_uv"]
    value = "none feasible" if maximum is None else f"{maximum} uV (~{float(Fraction(maximum)):.4g})"
    print("Largest minimum offset among feasible profiles only:", value)
    print("Eye and animal counts can overlap. Compatibility cannot identify a cause.")


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "Check arguments. Use --help for the required syntax.\n")


def main():
    parser = Parser(description=__doc__, allow_abbrev=False)
    parser.add_argument("file", type=Path, help="Local coded CSV, one matched recording context")
    parser.add_argument("--offset-uv", required=True, help="Maximum signed shift magnitude in microvolts")
    parser.add_argument("--error-pct", required=True, help="0 for exact values, or up to 50 percent")
    parser.add_argument("--json", action="store_true", help="Print aggregate JSON instead")
    args = parser.parse_args()
    try:
        with args.file.open("rb") as f:
            text = f.read(MAX_BYTES+1).decode("ascii")
        result = audit(text, args.offset_uv, args.error_pct)
    except (OSError, UnicodeError):
        parser.exit(2, "Could not read the local ASCII CSV.\n")
    except ValueError as exc:
        parser.exit(2, f"Stopped. {exc}\n")
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        describe(result)


if __name__ == "__main__":
    main()
