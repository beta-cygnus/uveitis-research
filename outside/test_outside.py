"""Independent aggregate identities and small exhaustive orientation checks."""
import itertools
from statistics import median
import unittest

import outside


class Tests(unittest.TestCase):
    def test_strict(self):
        self.assertEqual(outside.counts([(0.5, 0.4), (1.0, 1.0)])[1:9],
                         (1, 1, 1, 1, 1, 0, 0, 1))
        self.assertEqual(outside.counts([(0.5, 2), (1, 1)])[-1], 0)
        self.assertEqual(outside.counts([(0.5, 0.5)])[-1], 0)
        self.assertEqual(outside.counts([(0.5, 2)])[-1], 1)

    def test_orientation(self):
        options = ((1, 1), (0.5, 2), (2, 0.5), (2, 2), (1, 0.5), (0.5, 0.5))
        for rows in itertools.product(options, repeat=3):
            costs = []
            for changes in itertools.product((1, -1), repeat=len(rows)):
                dark = sum(x ** p < 1 for (x, y), p in zip(rows, changes))
                light = sum(y ** p < 1 for (x, y), p in zip(rows, changes))
                if dark >= 2 and dark > light:
                    costs.append(changes.count(-1))
            self.assertEqual(outside.flip_margin(rows), min(costs, default=None))

    def test_primary(self):
        pairs = [(r[-2], r[-1]) for r in outside.load() if r[0] != outside.PRIOR]
        self.assertEqual(len(pairs), 60)
        self.assertEqual(sum(d < 1 <= l for d, l in pairs), 6)
        self.assertEqual(sum(l < 1 <= d for d, l in pairs), 10)
        self.assertEqual(sum(d < l for d, l in pairs), 25)
        self.assertEqual(round(median(d / l for d, l in pairs), 6), 1.028208)
        self.assertEqual(outside.flip_margin(pairs), 3)


if __name__ == "__main__":
    unittest.main()
