"""Compare the integer dynamic program against direct enumeration. Fictional data only."""
import argparse
from collections import Counter
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import unittest

import denominator as mod


HERE = Path(__file__).resolve().parent
ARCHIVE = mod.DEFAULT


def brute(eyes, v_drop=1, s_rise=1):
    """Replace each blank once per visit. Enumerate the whole archive together."""
    blanks = sum(value is None for eye in eyes for pair in eye for value in pair)
    counts = set()
    for fill in product(range(5), repeat=blanks):
        stream = iter(fill)
        n = d = 0
        for eye in eyes:
            steps = [tuple(next(stream) if x is None else x for x in pair) for pair in eye]
            for (v, s), (w, t) in zip(steps, steps[1:]):
                if w <= v-v_drop:
                    d += 1
                    n += t >= s+s_rise
        counts.add((n, d))
    numerators, denominators = zip(*counts)
    ratios = [(Fraction(n, d), d, n) for n, d in counts if d]

    def extreme(fn):
        if not ratios:
            return None
        goal = fn(r for r, _, _ in ratios)
        d, n = max((d, n) for r, d, n in ratios if r == goal)
        return {"both": n, "drops": d, "fraction": str(goal)}
    return dict(drops_range=[min(denominators), max(denominators)],
                both_range=[min(numerators), max(numerators)],
                zero_drops_possible=0 in denominators, lower=extreme(min), upper=extreme(max))


def compare(eyes, v_drop=1, s_rise=1):
    paths = Counter(tuple(mod.allowed(*pair) for pair in eye) for eye in eyes)
    return mod.bounds(paths, v_drop, s_rise)


class TestBounds(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a = mod.load_archive(ARCHIVE)

    def test_every_missing_pattern_two_visits(self):
        for raw in product([None, 0, 1, 2, 3, 4], repeat=4):
            eyes = [[raw[:2], raw[2:]]]
            self.assertEqual(compare(eyes), brute(eyes))

    def test_consecutive_ambiguity_at_every_threshold(self):
        eyes = [[(4, 1), (None, None), (None, 2), (1, None), (2, 4)]]
        for v, s in product(range(1, 5), repeat=2):
            self.assertEqual(compare(eyes, v, s), brute(eyes, v, s))

    def test_wholly_missing_sequence_and_largest_witness(self):
        eyes = [[(None, None)] * 3]
        result = compare(eyes)
        self.assertEqual(result, brute(eyes))
        self.assertTrue(result["zero_drops_possible"])
        self.assertEqual(result["lower"], dict(both=0, drops=2, fraction="0"))
        self.assertEqual(result["upper"], dict(both=2, drops=2, fraction="1"))

    def test_shared_state_and_no_bridging(self):
        known = [[(2, 0), (1, None), (0, 1)]]
        self.assertEqual(compare(known), brute(known))
        self.assertEqual(compare(known)["both_range"], [1, 1])
        gap = [[(2, 0), (None, None), (0, 2)]]
        self.assertEqual(compare(gap), brute(gap))
        self.assertEqual(compare(gap)["lower"]["fraction"], "0")
        self.assertEqual(compare(gap, 2)["zero_drops_possible"], True)

    def test_all_zero_denominators(self):
        eyes = [[(0, None), (None, 0), (4, 3)]]
        self.assertEqual(compare(eyes), brute(eyes))
        self.assertIsNone(compare(eyes)["upper"])
        self.assertIsNone(compare(eyes)["lower"])

    def test_multiple_eyes_reranking_and_repeats(self):
        x = [(4, 0), (None, 2), (1, 4)]
        y = [(3, 0), (None, 0), (1, 0)]
        z = [(1, 2), (0, None), (None, 0)]
        for eyes in ([x, y], [x, x, y], [y, z, x]):
            for v, s in [(1, 1), (2, 1), (3, 2), (1, 4)]:
                self.assertEqual(compare(eyes, v, s), brute(eyes, v, s))

    def test_example_and_animal_counts(self):
        data = (HERE / "synthetic.csv").read_bytes()
        result = mod.audit(data, "0,7,14", archive=self.a)
        self.assertNotIn("FICTION", json.dumps(result))
        self.assertEqual(result["recorded"]["complete_fraction"], "0")
        self.assertEqual(result["hypothetical"]["lower"], dict(both=1, drops=2, fraction="1/2"))
        self.assertEqual(result["hypothetical"]["upper"], dict(both=2, drops=3, fraction="2/3"))
        one = mod.audit(data.replace(b"FICTION_B", b"FICTION_A"), "0,7,14", archive=self.a)
        self.assertEqual(dict(result, animals=1), one)

    def test_parser_and_restrictions(self):
        data = (self.a.HEADER + "\nA,L,2,2,0,partial,unknown,30,poor\n"
                "A,L,4,1,,ungradable,whiteout,,missing\nA,L,11,0,1,clear,none,,missing").encode()
        result = mod.audit(data, "2,4,11", archive=self.a)
        self.assertEqual(result["recorded"]["v_drops"], 2)
        self.assertIsNone(result["recorded"]["complete_fraction"])
        self.assertEqual(result["hypothetical"]["both_range"], [1, 1])
        for invalid in (data.replace(b"2,0,partial", b"2,5,partial"),
                        data.replace(b"30,poor", b",good"), b"\n".join(data.splitlines()[:-1])):
            with self.assertRaises(self.a.Invalid):
                mod.audit(invalid, "2,4,11", archive=self.a)
        for threshold in (False, 0, 5, 2.0):
            with self.assertRaises(self.a.Invalid):
                mod.audit(data, "2,4,11", threshold, archive=self.a)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(allow_abbrev=False, add_help=False)
    parser.add_argument("--archive", type=Path, default=ARCHIVE)
    args, rest = parser.parse_known_args()
    ARCHIVE = args.archive
    unittest.main(argv=[__file__, *rest])
