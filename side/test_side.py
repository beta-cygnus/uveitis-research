"""Independent small enumerations and regression checks. No network or raw archive needed."""
import csv
from collections import Counter
from fractions import Fraction as F
from itertools import permutations, product
import unittest

import margins
import side


def enumerate_histogram(groups, ignore_side):
    result = Counter()
    opts = {True: lambda x: int(x != 0), False: int}
    f = opts[ignore_side]
    x = [f(a) for pairs in groups for a, _ in pairs]
    ys = [set(permutations(f(y) for _, y in pairs)) for pairs in groups]
    for assignment in product(*ys):
        y = [value for g in assignment for value in g]
        result[sum(a*b for a, b in zip(x, y))] += 1
    return result


class TestSide(unittest.TestCase):
    def test_full_enumeration(self):
        for x in product((-1, 0, 1), repeat=3):
            for y in product((-1, 0, 1), repeat=3):
                groups = [list(zip(x, y)), [(0, 1), (1, -1), (-1, 0)]]
                self.assertEqual(margins.distribution(groups), enumerate_histogram(groups, False))
                self.assertEqual(margins.overlap(groups), enumerate_histogram(groups, True))

    def test_undefined(self):
        self.assertEqual(side.bounds([(0, 0, None, None)]),
                         dict(net_min=0, net_max=0, share_min="", share_max="", possibly_undefined=1))
        self.assertEqual(side.bounds([(0, None, 0, None)])["share_min"], 1)
        self.assertEqual(side.bounds([(0, None, 0, None)])["possibly_undefined"], 1)

    def test_published_missing_rows_by_direct_fill(self):
        rows = [grades[2:] for grades in self.data()["2A"]]
        missing = [r for r in rows if None in r]
        # Replace unknowns independently within each incomplete row, then expand
        # over the Cartesian product of all such rows, without the bounds routine.
        def options(row):
            order = set()
            for values in product(range(5), repeat=row.count(None)):
                it = iter(values)
                a, b, x, y = (next(it) if v is None else v for v in row)
                order.add(0 if a == b or x == y else (1 if (a > b) == (x > y) else -1))
            return order
        self.assertEqual(len(missing), 4)
        results = [(sum(assignment), F(assignment.count(1), len(assignment)-assignment.count(0)))
                   for assignment in product(*(options(r) for r in rows))]
        net, share = zip(*results)
        self.assertEqual(side.bounds(rows), dict(net_min=min(net), net_max=max(net),
                         share_min=min(share), share_max=max(share), possibly_undefined=0))
        self.assertEqual((min(net), max(net), min(share), max(share)), (4, 8, F(3, 4), 1))

    @staticmethod
    def data():
        return side.parse((side.HERE / "pairs.csv").read_text(encoding="ascii"))

    def test_side_swap(self):
        for panel, rows in self.data().items():
            a = [(i, r[2:]) for i, r in enumerate(rows, 1)]
            b = [(i, (x, y, v, u)) for i, (x, y, u, v) in a]
            for gap in (1, 2):
                natural = side.summary(panel, "", a, gap)
                swapped = side.summary(panel, "", b, gap)
                self.assertEqual(natural["C_rows"], swapped["D_rows"])
                self.assertEqual(natural["D_rows"], swapped["C_rows"])
                self.assertEqual(natural["net"], -swapped["net"])
                self.assertEqual(natural["total"], sum(natural[k] for k in
                    ("missing", "both_tie", "clinical_only_tie", "histology_only_tie", "C", "D")))

    def test_2a_margins(self):
        grades = self.data()["2A"]
        rows = [(i, r[2:]) for i, r in enumerate(grades, 1)]
        by = {(r["subset"], r["margins"]): r for r in
              margins.references("2A", "D27", rows, [i < 28 for i in range(54)])}
        self.assertEqual(by["informative", "panel"]["fraction"], F(1, 15))
        self.assertEqual(by["informative", "within_group"]["net_frequency"], "2:2 6:1")
        self.assertEqual(by["complete", "within_group"]["overlap_fraction"], F(45, 46046))
        self.assertEqual(by["complete", "within_group"]["fraction"], F(53970, 1105104000))

    def test_stored_outputs(self):
        files = side.calculate((side.HERE / "pairs.csv").read_text(encoding="ascii"))
        for f, text in files.items():
            self.assertEqual(text, (side.HERE / f).read_text(encoding="ascii"))
        primary = [r for r in csv.DictReader(files["results.csv"].splitlines()) if r["comparison"] == "D27"]
        self.assertEqual([(int(r["C"]), int(r["D"])) for r in primary],
                         [(6, 0), (2, 0), (3, 1), (5, 0), (5, 0), (4, 0)])


if __name__ == "__main__":
    unittest.main()
