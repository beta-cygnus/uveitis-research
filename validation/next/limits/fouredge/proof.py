"""Necessary conditions for the four-pixel Mdx thought experiment. No new data."""
import argparse
from copy import deepcopy
from fractions import Fraction as F
from pathlib import Path
import sys

import cap
import curve
import edge
import nested
import refine
import signed

REMAINING = ((1, 5, 6, 14, 15), (7, 9, 10, 11, 12))
COUNTS = (((315, 282), (111, 11)), ((14, 10), (0, 0)))


def require(ok, message):
    if not ok:
        raise ArithmeticError(message)


def simultaneous(data):
    """Enclose each intersection by a box of width eight. Match sorted ranks."""
    marks, bars, printed = deepcopy(data)
    keys = ["y"+str(i) for i in range(1, 11)]
    for week, wave in ((8, "a"), (12, "a"), (8, "b")):
        for bar in "AB":
            key = week, wave, bar
            x, y = (sorted(F(table[key][k]) for k in keys) for table in (marks, bars))
            if wave == "b":
                require(x == y, "Unexpected disagreement at b8")
                continue
            center = min if bar == "A" else max
            for k, u, v in zip(keys, x, y):
                marks[key][k] = str(center(u, v))
    return marks, bars, printed


def keep(data, controls):
    positive = None
    for reading in range(2):
        chart = edge.charts(data, bool(reading))
        for mode, masks in enumerate(edge.surviving(chart, controls)):
            test = nested.test(chart, controls, bool(mode))
            first = list(edge.unpack(masks))
            kept = {case: a for case in first if (a := test(case))}
            counts = len(first), len(kept)
            label = "nonnegative" if mode else "signed"
            print(f"Reading {reading+1}, {label}: {counts[0]} after slopes, {counts[1]} after ordering")
            require(counts == COUNTS[reading][mode], "Unexpected screening counts")
            if not mode:
                require(edge.SIGNED in kept, "Signed construction pruned")
            if not reading and mode:
                positive = kept
    return positive


def split(data, controls, possible, radius=F("0.05"), offset=F(20)):
    chart = curve.chart(data, False, radius=radius, offset=offset)
    kept = {}
    for arms, anchors in possible.items():
        live = [a for a in anchors if refine.check_case(chart, controls, arms, a)[0]]
        if live:
            kept[arms] = live
    print(f"After subdivision, reading 1 nonnegative, radius={float(radius):g}, "
          f"U={float(offset):g}: {len(kept)}")
    return kept


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[4])
    root = parser.parse_args().root.resolve()
    sys.path.insert(0, str(root / "validation/next/limits/mixedwitness"))
    import dots
    data, controls = dots.load(root)
    require(sorted(i for name, i in controls if name == "Mdx") == list(range(1, 17)),
            "Expected 16 Mdx control rows")
    require(data[2][8] == (F("-101.3"), F("6.7")), "Printed b means changed")
    require(sum(mask.bit_count() for mask in edge.rosters()) == 2018016, "Disjoint splits")
    require(sum(1 for _ in cap.pairs(tuple(2*i for i in range(10)))) == 945,
            "Pairing count")
    possible = keep(data, controls)
    kept = split(data, controls, possible)
    require(kept == {REMAINING: [(30, 2)]}, "Unexpected survivor or anchor")
    print("Only possible nonnegative split, R then V, synthetic control ranks:", REMAINING)
    # Tighter settings need only revisit the surviving split and anchor.
    require(not split(data, controls, kept, radius=F("0.049")), "Rounding stress")
    require(not split(data, controls, kept, offset=F("19.995")), "Shift stress")
    chart = edge.charts(simultaneous(data), False)
    counts = []
    for stop in (1, 2, 3):
        masks, _ = edge.surviving(chart, controls, (145, 123, 130)[:stop])
        counts.append(sum(x.bit_count() for x in masks))
    require(counts == [279, 32, 0], "Simultaneous reading stress")
    print("Both readings required, signed, after each slope:", counts)
    signed.check(data, controls, simultaneous(data))
    print("Necessary filters only. Check any claimed fit separately.")


if __name__ == "__main__":
    main()
