"""Independent acceptance fixtures for the two offline examples. Python 3.10+, no dependencies."""
from fractions import Fraction as F
from itertools import product
import argparse
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
CUTS = (0, 10, 20, 25, 30)


def cardinality(total0, total1, cap, k):
    """Sharp min/max eyes rising at least k, via the interval of one eye's change."""
    delta = total1 - total0
    lo = max(0, total1-cap) - min(cap, total0)
    hi = min(cap, total1) - max(0, total0-cap)
    counts = [int(d >= k) + int(delta - d >= k) for d in range(lo, hi+1)]
    return min(counts), max(counts)


def grade(v0, v1, s0, s1, cap, k):
    if (not all(type(x) is int for x in (v0, v1, s0, s1, cap, k))
            or cap not in (3, 4) or k not in (1, 2) or min(v0, v1, s0, s1) < 0
            or max(v0, v1) > 8 or max(s0, s1) > 2 * cap):
        raise ValueError("Invalid sum, maximum or threshold")
    a, b = cardinality(v1, v0, 4, k)
    c, d = cardinality(s0, s1, cap, k)
    # Independently orient the two histories. Fixed labels carry through both visits.
    fewest = max(0, a + c - 2)
    most = min(b, d)
    # Flat true S needs one susceptible eye per additional recorded point.
    one = min(v0, 4) >= max(2, max(0, v1-4)+1)
    two = v0 >= 4 and v1 <= v0-2
    delta = s1 - s0
    return fewest, most, (delta == 1 and one) or (delta == 2 and two)


def all_grades():
    for cap in (3, 4):
        for v0, v1, s0, s1, k in product(range(9), range(9), range(2*cap+1),
                                          range(2*cap+1), (1, 2)):
            yield (v0, v1, s0, s1, cap, k)


def exhaustive():
    """Additional direct audit. Enumerate every actual two-eye assignment once per cap."""
    bits = {}
    for cap in (3, 4):
        for x0, y0, x1, y1 in product(range(5), repeat=4):
            a, b = x0-x1, y0-y1
            for p0, q0, p1, q1 in product(range(cap+1), repeat=4):
                c, d = p1-p0, q1-q0
                flat = (c+d > 0 and (c == 0 or (c == 1 and x0 >= 2 and a > 0))
                        and (d == 0 or (d == 1 and y0 >= 2 and b > 0)))
                for k in (1, 2):
                    n = (a >= k and c >= k) + (b >= k and d >= k)
                    key = x0+y0, x1+y1, p0+q0, p1+q1, cap, k
                    bits[key] = bits.get(key, 0) | (1 << n) | (8 if flat else 0)
    if len(bits) != 21060:
        raise AssertionError("Incomplete input grid")
    for key in all_grades():
        possible = [n for n in range(3) if bits[key] & (1 << n)]
        wanted = min(possible), max(possible), bool(bits[key] & 8)
        if grade(*key) != wanted:
            raise AssertionError((key, grade(*key), wanted))


def number(text):
    if not isinstance(text, str) or not re.fullmatch(r"[0-9]{1,7}(?:\.[0-9]{1,6})?", text):
        raise ValueError("Invalid amplitude")
    n = F(text)
    if not 0 < n <= 1000000:
        raise ValueError("Amplitude out of range")
    return n


def erg(r0, l0, r1, l1, pct):
    if type(pct) is not int or pct not in CUTS:
        raise ValueError("Invalid threshold")
    r, l, R, L = map(number, (r0, l0, r1, l1))
    def side(a, b, c, d):
        steps = [c/a, c/d, (c/d)/(a/b)]
        return [1-x >= F(pct, 100) if pct else x < 1 for x in steps]
    return side(r, l, R, L), side(l, r, L, R)


def grade_cases():
    # Cover every output tuple stratified by cap, threshold, and whether each sum moves.
    chosen = {}
    for key in all_grades():
        a, b, c, d, cap, k = key
        signature = cap, k, a > b, d > c, grade(*key)
        old = chosen.get(signature)
        score = (abs(a-b) + abs(c-d), abs(a+b-8)+abs(c+d-2*cap), key)
        if old is None or score < old[0]:
            chosen[signature] = (score, key)
    cases = {key for _, key in chosen.values()}
    examples = [(6, 1, 3, 4), (2, 6, 3, 4), (2, 5, 2, 3), (1, 0, 0, 1),
                (4, 2, 4, 6), (4, 3, 4, 6), (8, 8, 0, 0), (8, 0, 0, 6),
                (0, 0, 0, 0), (3, 1, 4, 6), (8, 7, 5, 6), (8, 0, 6, 6),
                (8, 0, 0, 8), (8, 8, 8, 8), (7, 7, 6, 7), (6, 4, 5, 8),
                (8, 6, 6, 8), (0, 8, 8, 0), (8, 0, 0, 1)]
    for cap, k in product((3, 4), (1, 2)):
        for row in examples:
            if max(row[2:]) <= 2 * cap:
                cases.add((*row, cap, k))
    return [[*row, *grade(*row)] for row in sorted(cases)]


def decimal(micro):
    if type(micro) is not int or micro < 1:
        raise ValueError("Integer positive millionths required")
    return f"{micro//1000000}.{micro%1000000:06d}"


def erg_cases():
    cases = []
    def add(values, p, mirror=True):
        r0, l0, r1, l1 = values
        for row in (values, (l0, r0, l1, r1)) if mirror else (values,):
            vector = [*row, p, *erg(*row, p)]
            if vector not in cases:
                cases.append(vector)
    for p in CUTS:
        # Isolate each comparison within one millionth above and below equality.
        t = 100-p
        for offset in (-1, 0, 1):
            x = decimal(200000*t + offset)
            y = decimal(400000*t + offset)
            add(("20", "100", x, "10"), p)
            add(("10", "100", x, "20"), p)
            add(("20", "10", y, "20"), p)
        # Two nearly equal large products. Their difference can disappear in binary64.
        m, step = 10**12, 100
        for v in [(m, m-step, t*(m-step)//100, m-2*step),
                  (m-step, m-2*step, t*m//100, m-step),
                  (m, m-step, t*m//100, m-step)]:
            add(tuple(map(decimal, v)), p)
        for row in [("100", "100", "100", "100"), ("100", "100", "70", "70"),
                    ("0.000001", "0.000001", "0.000001", "0.000001"),
                    ("0000001", "1.000000", "1", "0000001.0")]:
            add(row, p, False)
        for row in [("100", "90", "135", "96"), ("0.30", "0.30", "0.24", "0.30"),
                    ("0.000001", "1000000", "1000000", "0.000001"),
                    ("80", "120", "10", "75"), ("200", "100", "100", "50")]:
            add(row, p)
    return cases


def fixture():
    bad_grade = [[-1, 2, 0, 1, 3, 1], [9, 0, 3, 4, 4, 1], [1, 9, 2, 2, 4, 2],
                 [1, 0, 7, 6, 3, 1], [1, 0, 6, 7, 3, 2], [1, 0, 8, 9, 4, 1],
                 [1, 0, -1, 0, 4, 1], [2, 0, 0, 1.5, 3, 1], [0.5, 0, 0, 0, 4, 1],
                 [2, 0, 1, 2, 2, 1], [3, 4, 1, 3, 5, 2], [5, 0, 1, 4, 3, 0],
                 [1, 0, 0, 1, 4, 3], [1, 0, 0, 1, 4, 1.5]]
    bad_erg = []
    for i, bad in enumerate(("0", "-1", "+1", "0.000000", "0.0000001", "1.1111111",
                             "1000000.000001", "1000001", "00000001", ".3", "2e1",
                             "3,4", "1,000", "", "NaN", "Infinity")):
        row = ["1", "1", "1", "1", 20]
        row[i % 4] = bad
        bad_erg.append(row)
    bad_erg.extend([["1", "1", "1", "1", q] for q in (-1, 1, 15, 50, 100, 20.1)])
    for fn, cases in ((grade, bad_grade), (erg, bad_erg)):
        for args in cases:
            try:
                fn(*args)
            except ValueError:
                continue
            raise AssertionError("Invalid fixture accepted")
    return dict(grade=grade_cases(), erg=erg_cases(), invalidGrade=bad_grade, invalidErg=bad_erg)


def encode(data):
    lines = []
    for label, cases in data.items():
        block = ",\n".join(json.dumps(row, separators=(',', ':')) for row in cases)
        lines.append('"' + label + '":[\n' + block + '\n]')
    return '{\n' + ',\n'.join(lines) + '\n}\n'


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, help="Create a new JSON file instead of comparing")
    ap.add_argument("--full", action="store_true", help="Verify all 21,060 distinct grade inputs")
    args = ap.parse_args()
    if args.full:
        exhaustive()
        print("PASS 21,060 grade states checked against 550,625 distinct paired histories")
    data = fixture()
    expected = encode(data)
    if args.out:
        with args.out.open("x", encoding="utf8", newline="\n") as f:
            f.write(expected)
    elif (HERE / "fixtures.json").read_text(encoding="utf8") != expected:
        raise SystemExit("Fixture file mismatch")
    print("PASS", {k: len(v) for k, v in data.items()})


if __name__ == "__main__":
    main()
