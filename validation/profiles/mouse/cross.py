"""Independent fixed-scale check for interleaved dark-response profiles.

Run without arguments for a synthetic test, or supply a profiles.csv to print
aggregate counts. No pooling of eyes across splits, scales or tolerances.
"""
import argparse
import csv
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path
from typing import NamedTuple


PCTS = (0, 5, 10, 20)
SCALES = (F(1), F(3, 4))
LABELS = ("order", "neither", "reverse", "forward", "both")
HEADER = "panel,rank,side,dark_-3.7,dark_-2.7,dark_-1.7,dark_-0.7,dark_0.3".split(",")


class Result(NamedTuple):
    x_fail: bool
    y_fail: bool
    forward: bool
    reverse: bool

    @property
    def label(self):
        if self.x_fail or self.y_fail:
            return "order"
        return LABELS[1 + 2 * self.forward + self.reverse]

    @property
    def any_fit(self):
        return self.forward or self.reverse

    @property
    def up_fit(self):
        return self.forward


def check(vector, offset, pct, scale=1):
    """Booleans at fixed gain. Distinguish within-visit failure before rejection.

    Earlier i and later j in an input ordering impose (100-pct)*v_i <=
    (100+pct)*v_j. All such inequalities suffice as the running maximum of
    lower limits provides an ordered assignment. Equality is allowed.
    """
    v = tuple(F(str(n)) for n in vector)
    scale = F(str(scale))
    if len(v) != 5 or min(v) <= 0 or offset not in (0, 1):
        raise ValueError("Expected five positive amplitudes and an offset of 0 or 1")
    if pct not in PCTS or scale not in SCALES:
        raise ValueError("Unsupported tolerance or scale")
    a, b, c, d = v[offset:offset + 4]
    b, d = scale * b, scale * d

    def ok(*seq):
        return all((100 - pct) * u <= (100 + pct) * v for u, v in combinations(seq, 2))

    return Result(not ok(a, c), not ok(b, d), ok(a, b, c, d), ok(b, a, d, c))


def read_profiles(path):
    mice = {}
    with Path(path).open(newline="", encoding="utf-8-sig") as f:
        rows = csv.reader(f)
        if next(rows, None) != HEADER:
            raise ValueError("Unexpected CSV header")
        for panel, rank, side, *data in rows:
            values = tuple(map(F, data))
            if not panel or str(int(rank)) != rank or int(rank) < 1:
                raise ValueError("Invalid mouse key")
            sides = mice.setdefault((panel, rank), {})
            if side not in ("R", "L") or side in sides:
                raise ValueError("Missing, duplicated or invalid eye side")
            if len(values) != 5 or min(values) <= 0 or values[-1] != 1:
                raise ValueError("Expected five positive normalized peaks")
            sides[side] = values
    if not mice or any(len(sides) != 2 for sides in mice.values()):
        raise ValueError("Need complete bilateral profiles")
    return mice


def summarize(mice, offset, pct, scale):
    """Separate mouse partitions for both q signs and the forward-only range."""
    cols = {k: 0 for k in LABELS}
    pairs = {"pair_" + a + "_" + b: 0 for a, b in combinations_with_replacement(LABELS, 2)}
    counts = Counter()
    for sides in mice.values():
        both = [check(sides[s], offset, pct, scale) for s in ("R", "L")]
        a, b = sorted((r.label for r in both), key=LABELS.index)
        cols[a] += 1
        cols[b] += 1
        pairs["pair_" + a + "_" + b] += 1
        if a == "order":
            counts["mice_ineligible"] += 1
            continue
        for mode in ("any", "up"):
            k = sum(not getattr(r, mode + "_fit") for r in both)
            counts[f"mice_{mode}_reject_{k}"] += 1
    n = len(mice)
    result = dict(offset=offset, pct=pct, scale=str(scale), eyes=2*n, **cols,
                  mice=n, mice_ineligible=counts["mice_ineligible"])
    for mode in ("any", "up"):
        keys = [f"mice_{mode}_reject_{k}" for k in range(3)]
        result.update((k, counts[k]) for k in keys)
        assert sum(counts[k] for k in keys) + counts["mice_ineligible"] == n
    assert sum(cols.values()) == 2*n and sum(pairs.values()) == n
    return dict(result, **pairs)


def detection(mice, offset, pct):
    """Both eyes count separately when eligible. Mouse counts need two eligible eyes."""
    counts = Counter()
    for sides in mice.values():
        tests = []
        for v in sides.values():
            raw = check(v, offset, pct)
            if not raw.forward:
                continue
            s = F(3, 4)
            perturbed = list(v)
            for i in (offset + 1, offset + 3):
                perturbed[i] *= s
            fit = check(perturbed, offset, pct)
            assert fit == check(v, offset, pct, s)
            assert not fit.x_fail and not fit.y_fail
            corrected = list(perturbed)
            for i in (offset + 1, offset + 3):
                corrected[i] /= s
            assert check(corrected, offset, pct).forward
            dimmer = 5 * perturbed[offset + 3] <= 4 * v[offset + 2]
            tests.append((not fit.any_fit, not fit.up_fit, dimmer))
            counts["eyes"] += 1
            counts[fit.label] += 1
        if len(tests) < 2:
            counts["incomplete"] += 1
        for j, name in enumerate(("any", "up", "drop")):
            n = sum(t[j] for t in tests)
            counts[name] += n
            if len(tests) == 2:
                counts[name + str(n)] += 1
    keys = ("eyes", "neither", "reverse", "forward", "both", "any", "up", "drop",
            "incomplete", "any0", "any1", "any2", "up0", "up1", "up2", "drop0", "drop1", "drop2")
    return {k: counts[k] for k in keys}


def self_test():
    # Independent constructive interval assignment, including the tied q=1.
    def fit(x, y, q, pct):
        nodes = {}
        for mult, peaks in ((F(1), x), (q, y)):
            for strength, peak in zip((1, 100), peaks):
                nodes.setdefault(strength * mult, []).append(peak)
        value = 0
        for strength in sorted(nodes):
            group = nodes[strength]
            value = max(value, (100 - pct) * max(group))
            if value > (100 + pct) * min(group):
                return False
        return True

    seen = set()
    for v, pct, s in product(product((8, 9, 11), repeat=4), PCTS, SCALES):
        left = check((*v, 1), 0, pct, s)
        right = check((1, *v), 1, pct, s)
        x, y = v[::2], tuple(s * t for t in v[1::2])
        assert left == right
        assert left.forward == fit(x, y, F(10), pct)
        assert left.reverse == fit(x, y, F(1, 10), pct)
        assert (left.forward and left.reverse) == fit(x, y, F(1), pct)
        assert left.x_fail == (not fit(x, (), 1, pct))
        assert left.y_fail == (not fit((), y, 1, pct))
        seen.add(left.label)
    assert seen == set(LABELS)
    assert check((8, 9, 10, 11, 12), 0, 0, "3/4").label == "reverse"
    assert check((11, 11, 9, 9, 9), 0, 10).label == "both"
    assert check((11, 11, 9, 9, 9), 0, 5).label == "order"
    # One artificial mouse for each possible unordered class pairing.
    examples = [(4, 1, 2, 3, 5), (1, 3, 2, 4, 5), (2, 1, 4, 3, 5),
                (1, 2, 3, 4, 5), (1, 1, 2, 2, 5)]
    assert tuple(check(v, 0, 0).label for v in examples) == LABELS
    pairs = {i: dict(R=a, L=b) for i, (a, b) in
             enumerate(combinations_with_replacement(examples, 2))}
    row = summarize(pairs, 0, 0, 1)
    assert row["mice_ineligible"] == 5 and all(row[k] == 6 for k in LABELS)
    assert all(n == 1 for k, n in row.items() if k.startswith("pair_"))
    assert [row[f"mice_any_reject_{k}"] for k in range(3)] == [6, 3, 1]
    assert [row[f"mice_up_reject_{k}"] for k in range(3)] == [3, 4, 3]


if __name__ == "__main__":
    import sys
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profiles", nargs="?", type=Path)
    parser.add_argument("--detection", action="store_true")
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit("Run without -O to retain checks")
    self_test()
    if args.profiles is None:
        print("PASS independent ordering, ties, scaling, interval assignments and both offsets")
    else:
        data = read_profiles(args.profiles)
        groups = {"current": {}, "reused": {}}
        for key, values in data.items():
            groups["reused" if key[0] == "Mdx52" else "current"][key] = values
        rows = []
        for group, subset in groups.items():
            if not subset:
                continue
            for offset, pct in product((0, 1), PCTS):
                if args.detection:
                    rows.append(dict(group=group, offset=offset, pct=pct, **detection(subset, offset, pct)))
                else:
                    for s in SCALES:
                        rows.append(dict(group=group, **summarize(subset, offset, pct, s)))
        writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
