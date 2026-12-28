"""Bound effort for the published 39+19 two-stage example. No records or identifiers."""
from argparse import ArgumentParser
import csv
from pathlib import Path
import re
import sys

SCALE = 10**6
SIZES = dict(omit=14, first=39, other=17, M6w10=1, M6w12=1)
UNIFORM = Path(__file__).with_name("uniform.csv")


def amount(s):
    if not re.fullmatch(r"[0-9]{1,12}(?:\.[0-9]{1,6})?", s):
        raise ValueError("Costs must be nonnegative decimals with at most six places")
    n, _, rest = s.partition(".")
    return int(n)*SCALE + int(rest.ljust(6, "0"))


def show(x):
    whole, rem = divmod(abs(x), SCALE)
    return ("-" if x < 0 else "") + f"{whole}.{rem:06}".rstrip("0").rstrip(".")


def rates(stream, infer=False):
    rows = csv.reader(stream, strict=True)
    if next(rows, []) != ["phase", "count", "shared", "left", "right"]:
        raise ValueError("Expected phase,count,shared,left,right")
    result = {key: [] for key in SIZES}
    for phase, count, shared, left, right in rows:
        if phase not in result or not re.fullmatch(r"[1-9][0-9]?", count):
            raise ValueError("Invalid phase or count")
        if len(result[phase]) + int(count) > SIZES[phase]:
            raise ValueError("Too many visits in one phase")
        a, b = amount(left), amount(right)
        cost = amount(shared) + (min(a, b) if infer else a+b)
        result[phase].extend([cost]*int(count))
    if {key: len(values) for key, values in result.items()} != SIZES:
        raise ValueError("Phase counts must be 14,39,17,1,1 in the designated groups")
    return result


def later_bounds(other, ten, twelve, n):
    """The only dependency is that visiting M6w12 also needs M6w10."""
    values = sorted(other)
    scenarios = []
    for i, pair in enumerate((0, ten, ten+twelve)):
        k = n-i
        if 0 <= k <= len(values):
            scenarios.extend((pair+sum(values[:k]), pair+sum(values[len(values)-k:])))
    return min(scenarios), max(scenarios)


def compare(r, screen=0, plan=0, batch=0, premium=0):
    first = sum(r["first"])
    all_cost = sum(map(sum, r.values()))
    fixed = all_cost - sum(r["omit"]) + screen
    for n in range(20):
        lo, hi = later_bounds(r["other"], *r["M6w10"], *r["M6w12"], n)
        common = first + screen + plan + n*premium + (batch if n else 0)
        yield (n, all_cost, fixed, all_cost-fixed, common+lo, common+hi,
               all_cost-common-hi, all_cost-common-lo, fixed-common-hi, fixed-common-lo)


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("rates", nargs="?", type=Path, default=UNIFORM,
                     help="anonymous grouped cost CSV, defaults to uniform visit cost 1")
    cli.add_argument("--infer", action="store_true",
                     help="both grades for one eye plus exact sums, no verification of fellow record")
    cli.add_argument("--screen", type=amount, default=0, help="extra cost for either screen")
    cli.add_argument("--plan", type=amount, default=0, help="extra cost only for adaptive review")
    cli.add_argument("--batch", type=amount, default=0, help="setup if second order needed")
    cli.add_argument("--premium", type=amount, default=0, help="surcharge per second order visit")
    args = cli.parse_args()
    try:
        with args.rates.open(encoding="utf-8-sig", newline="") as stream:
            data = rates(stream, args.infer)
    except (ValueError, OSError, csv.Error) as exc:
        cli.error(str(exc))
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(("mode", "additional", "all", "fixed", "fixed_saves",
                  "adaptive_min", "adaptive_max", "saves_vs_all_min", "saves_vs_all_max",
                  "saves_vs_fixed_min", "saves_vs_fixed_max"))
    for n, *costs in compare(data, args.screen, args.plan, args.batch, args.premium):
        out.writerow(["infer" if args.infer else "both", n, *map(show, costs)])


if __name__ == "__main__":
    main()
