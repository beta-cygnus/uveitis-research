"""Independent rank-sum check on sharp bounds and archived decision counts."""
import csv
from fractions import Fraction as Q
import unittest
import vet


def rank_limits(records):
    # Here all seven maxima are distinct. For a fixed positive count, the
    # smallest and largest possible rank sums pick opposite ends of the list.
    ordered = sorted((max(x[1]), x[2]) for x in records.values())
    n = len(ordered)
    if len(set(x for x, _ in ordered)) != n:
        raise ValueError("Rank check is for the untied archive.")
    fixed = [r for r, (_, known) in enumerate(ordered, 1) if known]
    unknown = sorted(set(range(1, n+1)) - set(fixed))
    feasible = []
    for j in range(len(unknown)):
        p = len(fixed) + j
        for order in (unknown, unknown[::-1]):
            rank_sum = sum(fixed) + sum(order[:j])
            feasible.append(1 - Q(rank_sum - p*(p+1)//2, p*(n-p)))
    return 2 ** len(unknown) - 1, 1, min(feasible), max(feasible)


class ArchiveTests(unittest.TestCase):
    def test_bounds(self):
        data = vet.load()
        for drop in (None, *data):
            rows = {k: v for k, v in data.items() if k != drop}
            self.assertEqual(vet.bounds(rows), rank_limits(rows))

    def test_tie(self):
        self.assertEqual(vet.bounds({1: ([], [1], True), 2: ([], [1], False)}),
                         (1, 1, Q(1, 2), Q(1, 2)))

    def test_directions(self):
        data = vet.load()
        for index, names in enumerate(({"VII"}, set(data) - {"III"})):
            self.assertEqual({k for k,v in data.items() if all(t < 1 for t in v[index])}, names)
        self.assertEqual(vet.bounds(data), (31, 1, Q(1, 6), Q(1)))

    def test_table(self):
        with (vet.HERE / "check.csv").open(encoding="utf-8", newline="") as f:
            self.assertEqual(list(csv.reader(f)),
                             [vet.HEADER] + [list(map(str, r)) for r in vet.summary(vet.load())])


if __name__ == "__main__":
    unittest.main()
