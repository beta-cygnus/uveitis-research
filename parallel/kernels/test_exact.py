"""Check model/exact.py against the unchanged model/eyes.py recurrence.

Run python -B parallel/kernels/test_exact.py from the repository root.
The model imports the bundled source/paths.csv and source/readings.csv.
The stress cases below use integer, nonnegative structural offsets.
"""
from itertools import combinations_with_replacement, product
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

MODEL = Path(__file__).resolve().parents[2] / "model"
sys.path.insert(0, str(MODEL))
try:
    import eyes
    import exact
finally:
    sys.path.pop(0)


class TestExact(unittest.TestCase):
    def compare_one(self, sequence, q):
        reference = eyes.one(sequence, q)
        candidate = exact._one(sequence, q)
        # Check key order, the entire score and the chosen path for every key.
        self.assertEqual(list(candidate.items()), list(reference.items()))
        return candidate

    def test_last_safe_byte_and_first_carry(self):
        # Synthetic limit stress. Two eyes each add four points at every visit.
        q = eyes.Setting(4, 1, curve=(0, 0, 0, 0, 4))
        exact._one.cache_clear()
        with patch.object(exact, "one", wraps=eyes.one) as fallback:
            short = self.compare_one(((8, 0),) * 31, q)
            fallback.assert_not_called()
            self.assertEqual(short[0][0][:2], (62, 248))
            long = self.compare_one(((8, 0),) * 32, q)
            fallback.assert_called_once()
            self.assertEqual(long[0][0][:2], (64, 256))

    def test_impossible_layers_and_terminal_cap(self):
        q = eyes.Setting(4, 1, curve=(0, 0, 0, 0, 4))
        for i in range(3):
            seq = tuple((8, 1 if j == i else 0) for j in range(3))
            self.assertEqual(self.compare_one(seq, q), {})
        # With the reported terminal constraint a total of four must split 2+2.
        single = self.compare_one(((0, 4),), eyes.Setting(0))
        self.assertEqual(single[0][1][0][2:4], (2, 2))
        for limit in (3, 4):
            result = self.compare_one(((0, 8),), eyes.Setting(0, limit=limit, reported=False))
            self.assertEqual(bool(result), limit == 4)

    def test_first_witness_survives_equal_cost(self):
        # Four equally good histories converge to the same final state.
        q = eyes.Setting(0)
        first = eyes.options(q, 1, 1)
        end = (0,) * 6
        self.assertEqual(len(first), 4)
        self.assertEqual(len({eyes.edge(x, end) for x in first}), 1)
        result = self.compare_one(((1, 1), (0, 0)), q)
        self.assertEqual(result[0][1], ((0, 1, 0, 1, 0, 0), end))

    def test_reuse_layers_across_rules_and_restrictions(self):
        seq = ((3, 1), (1, 2), (2, 2), (1, 3))
        for case, rule in product(eyes.FORBID, eyes.RULES):
            with self.subTest(case=case, rule=rule):
                self.compare_one(seq, eyes.Setting(1, 1, case, rule=rule))

    def test_limits_and_fixed_curves(self):
        seq = ((1, 5), (3, 6), (4, 5))
        for cap, cut, limit, reported in product(range(3), range(1, 5), (3, 4), (False, True)):
            q = eyes.Setting(cap, cut, limit=limit, reported=reported)
            with self.subTest(setting=q):
                self.compare_one(seq, q)
        for tail in combinations_with_replacement(range(3), 4):
            curve = (0,) + tail
            cut = next((i for i, u in enumerate(curve) if u), 5)
            with self.subTest(curve=curve):
                self.compare_one(seq, eyes.Setting(max(curve), cut, curve=curve))

    def test_ordered_cohort_and_eligibility(self):
        for reading, reported in product(range(1, 9), (False, True)):
            q = eyes.Setting(0, 1, reported=reported)
            args = (q, reading, (4, 1))
            with self.subTest(reading=reading, reported=reported):
                got = exact._fast(*args)
                self.assertEqual(list(got.items()), list(eyes.spectrum(*args).items()))
                self.assertEqual(bool(got), not reported or reading not in (5, 6))


if __name__ == "__main__":
    unittest.main()
