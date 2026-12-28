from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb
import unittest
from compare import load
from scenario import distribution, table, outcome


class Scenarios(unittest.TestCase):
    def test_all_small_populations(self):
        # Letter represents which orientation would cross the threshold.
        for n in range(2, 8):
            for r in range(n+1):
                for l in range(n-r+1):
                    for size in range(2, n+1, 2):
                        for k in {0, size//2, size}:
                            categories = "R"*r + "L"*l + "N"*(n-r-l)
                            counts = Counter()
                            for ids in combinations(range(n), size):
                                for right in combinations(ids, k):
                                    hits = sum(categories[i] == ("R" if i in right else "L") for i in ids)
                                    counts[hits] += 1
                            denom = comb(n, size)*comb(size, k)
                            expected = tuple(Fraction(counts[i], denom) for i in range(size+1))
                            self.assertEqual(distribution(n, r, l, size, k), expected)

    def test_dates_have_equal_weight(self):
        self.assertEqual(outcome([(6, 6, 0), (60, 0, 0)], 6, 6),
                         [Fraction(1, 2), 0, 0, 0, 0, 0, Fraction(1, 2)])
        with self.assertRaises(ValueError):
            distribution(6, 5, 2, 6, 6)
        with self.assertRaises(ValueError):
            outcome([], 6, 3)

    def test_independent_replay(self):
        values = {(w, pool, side): p for w, pool, era, cutoff, k, side, dates, n, p, *_ in
                  table(load())[1:] if era == "all" and k == 6 and cutoff == 20}
        for key, expected in {("dark", "all"): (.2615241030, .0607737445, .1205099731),
                              ("light", "all"): (.1181820193, .1386210981, .1146389535),
                              ("dark", "common"): (.2646129703, .0614915446, .1213427681),
                              ("light", "common"): (.1372970788, .1595102912, .1312499120)}.items():
            self.assertEqual(tuple(float(values[key + (s,)]) for s in (6, 0, 3)), expected)


if __name__ == "__main__":
    unittest.main()
