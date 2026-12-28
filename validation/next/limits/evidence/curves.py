"""Group-mean photopic b-wave check. Yamamoto et al. (2026), CC BY 4.0.
See README.md for original PDFs, chart scope and assumptions. No network.
"""
import argparse
import hashlib
import re
import zlib
from fractions import Fraction as F
from math import sqrt
from pathlib import Path

DB = (-4, 0, 5, 10, 15, 20, 25)
# Polyline origins and relative heights in the PDF vector graphics, not eye data.
BEFORE = {
    "young": ("593.4319", "80.04 61.8 37.68 24.24 17.28 19.8 8.28"),
    "old": ("571.8062", "64.44 56.52 39.6 30 16.56 9.48 9.48"),
}
AFTER = {
    "young": ("112.611", "0 8.309 21.144 25.819 31.383 32.125 45.553"),
    "old": ("101.4831", "0 4.822 14.022 19.438 20.55 22.479 26.782"),
}
SUPP = "ACEL-25-e70862-s002.pdf"
MAIN = "PMC13811262.1.pdf"
DIGEST = {
    SUPP: "e8d2913fc7abe679de806825f8cdfa8d1e81e7ca93c28c7dd7b4657a9c89006f",
    MAIN: "f94beafc1976972b6850c692242e0a9979580dc61717277b693786c30d508710",
}


def verify_vectors(folder):
    """Match both y axes and the four polyline paths only in the exact named PDFs."""
    for name, digest in DIGEST.items():
        data = (folder / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError("unexpected PDF version: " + name)
        if name == SUPP:
            axis = "0.5005947 0 0 -0.5005948 -5.220659 763.7943 cm 173.16 469.44 m 173.16 325.44 l"
            prefix = "0.5005947 0 0 -0.5005948 88.43062"
            xs = "1.44 32.28 63.12 94.08 124.92 155.76 186.6"
            series = BEFORE
        else:
            axis = "1 0 0 1 102.5602 92.58 cm 0 0 m 0 89.029 l"
            prefix = "1 0 0 1 112.0566"
            xs = "0 19.067 38.134 57.275 76.342 95.409 114.476"
            series = AFTER
        expected = [axis]
        for y0, ys in series.values():
            points = [x + " " + y for x, y in zip(xs.split(), ys.split(), strict=True)]
            expected.append(f"{prefix} {y0} cm {points[0]} m " + " l ".join(points) + " l S")
        for match in re.finditer(rb"stream\r?\n", data):
            try:
                drawing = b" ".join(zlib.decompress(data[match.end():]).split())
            except zlib.error:
                continue
            if all(item.encode("ascii") in drawing for item in expected):
                break
        else:
            raise ValueError("source paths did not match: " + name)


def means(group):
    origin, values = BEFORE[group]
    scale = F("0.5005948")
    zero = F("763.7943") - scale * F("469.44")
    before = [(F(origin) - scale * F(y) - zero) * 200 / (144 * scale)
              for y in values.split()]
    origin, values = AFTER[group]
    after = [(F(origin) + F(y) - F("92.58")) * 200 / F("89.029")
             for y in values.split()]
    return list(zip(DB, before, after, strict=True))


def intervals(rows, pad):
    if pad < 0 or any(min(x, y) <= pad for _, x, y in rows):
        raise ValueError("a chart interval touches zero or the padding is negative")
    return [((y - pad) / (x + pad), (y + pad) / (x - pad)) for _, x, y in rows]


def feasible(ranges, e, unit=False):
    if not 0 <= e < 1:
        raise ValueError("invalid relative allowance")
    k = (1 + e) / (1 - e)
    lo, hi = max(x for x, _ in ranges) / k, min(y for _, y in ranges) * k
    return lo <= 1 <= hi if unit else lo <= hi


def results():
    lines = ["age,db,baseline_uv,day69_uv,ratio,ratio_low_pad1,ratio_high_pad1"]
    summary = []
    for group in BEFORE:
        rows = means(group)
        for (db, x, y), (lo, hi) in zip(rows, intervals(rows, 1), strict=True):
            fields = ",".join(f"{float(v):.5f}" for v in (x, y, y / x, lo, hi))
            lines.append(f"{group},{db},{fields}")
        for pad in (0, 1):
            ranges = intervals(rows, pad)
            low = max(lo for lo, _ in ranges)
            high = min(hi for _, hi in ranges)
            free = sqrt(float(max(1, low / high)))
            unit = max(F(1), low, 1 / high)
            def flags(e):
                return (feasible(ranges, e), feasible(ranges, e, True))
            def cutoff(k):
                return float((k - 1) / (k + 1))
            summary.append(
                f"{group} +/-{pad} uV: lower={sum(hi < 1 for _,hi in ranges)}/7 "
                f"ratio<=0.8 guaranteed/possible={sum(hi<=F(4,5) for _,hi in ranges)}/"
                f"{sum(lo<=F(4,5) for lo,_ in ranges)}, "
                f"min e free={cutoff(free):.3%} equality={cutoff(unit):.3%}, "
                f"(free,equality) 5%={flags(F(1,20))} 10%={flags(F(1,10))}"
            )
    return "\n".join(lines) + "\n", summary


def self_check():
    # Two incompatible scales 1 and 4 need e=1/3 for a free fit, e=3/5 for unity.
    r = intervals([(0, F(2), F(2)), (1, F(1), F(4))], 0)
    for threshold, unit in ((F(1, 3), False), (F(3, 5), True)):
        if not feasible(r, threshold, unit) or feasible(r, threshold - F(1, 10000), unit):
            raise ArithmeticError("toy boundary check failed")
    if not feasible(intervals([(0, F(5), F(7))], 1), F(0), True):
        raise ArithmeticError("chart endpoint check failed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf-dir", type=Path, help="optional original NIH PDF directory")
    parser.add_argument("--write", action="store_true", help="regenerate derived means.csv")
    args = parser.parse_args()
    self_check()
    if args.pdf_dir:
        verify_vectors(args.pdf_dir)
    expected, summaries = results()
    target = Path(__file__).with_name("means.csv")
    if args.write:
        target.write_text(expected, encoding="ascii", newline="\n")
    if target.read_text(encoding="ascii") != expected:
        raise SystemExit("FAIL means.csv")
    print("PASS 14 matched labels and synthetic boundary checks" +
          (" plus original vectors" if args.pdf_dir else ""))
    print(*summaries, sep="\n")
