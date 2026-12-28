"""Check the moment calculation by counting subsets and reading two earlier replays."""
import argparse
from fractions import Fraction as F
from itertools import product
from math import comb
from pathlib import Path
import sys
import unittest

import matched as m

ROOT = m.ROOT


def disjoint(n, r, l):
    wins = [0, 0, 0]
    for a in range(7):
        for b in range(7-a):
            c = 6 - a - b
            w = comb(r, a) * comb(l, b) * comb(n-r-l, c)
            wins[0] += w * (a >= 3)
            wins[2] += w * (b >= 3)
            for u in range(4):
                for v in range(4-u):
                    if u + b-v >= 3:
                        wins[1] += w * comb(a, u) * comb(b, v) * comb(c, 3-u-v)
    return tuple(F(h, comb(n, 6) * k) for h, k in zip(wins, (1, 20, 1)))


class TestTransfer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        table, cls.floor, cls.info = m.run(ROOT)
        cls.results = {(r[0], r[1]): r[4:] for r in table[1:]}

    def test_counting(self):
        for n, r, l in ((4035, 1156, 608), (4035, 851, 933), (60, 8, 3), (60, 12, 5),
                        (6, 3, 3), (100, 0, 100), (6, 1, 1)):
            self.assertEqual(m.chances(n, r, l), disjoint(n, r, l))

    def test_earlier_replays(self):
        dated = [row for row in m.read(ROOT / "control/scenarios.csv")
                 if row["set"] == "common" and row["era"] == "all"
                 and row["shortfall_percent"] == "20" and row["size"] == "6"]
        available = {(r["condition"], r["right_index"]): r["at_least_half"] for r in dated}
        self.assertEqual(self.results["JAX", "block_first"][:6],
                         [available[mode, k] for mode in ("dark", "light") for k in ("6", "3", "0")])
        prior = {r["condition"]: r for r in m.read(ROOT / "outside-transfer/scenarios.csv")
                 if r["shortfall_pct"] == "20" and r["size"] == "6"}
        self.assertEqual(self.results["Paris", "uniform_mice"][:6],
                         [prior[mode][k] for mode in ("dark", "light")
                          for k in ("right", "balanced", "left")])

    def test_bounds(self):
        toy = [("d", "", d, l) for d, l in
               [(F(1), F(1)), (F(1, 2), F(1)), (F(1, 2), F(2)), (F(2), F(2)),
                (F(2), F(1)), (None, F(1)), (F(1), None), (None, None)]]
        alt = []
        for repl in product((F(1), F(1, 2), F(2)), repeat=4):
            it = iter(repl)
            rows = [(a, b, d or next(it), l or next(it)) for a, b, d, l in toy]
            alt.append(m.metrics(rows)[-3:])
        self.assertEqual(m.missing(toy), tuple(f(v) for v in zip(*alt) for f in (min, max)))
        self.assertEqual(round(float(self.info["JAX"][4]), 6), 1.968492)
        self.assertEqual(m.tilt([F(-2), F(7), F(3), F(0)]), F(5))

    def test_support(self):
        self.assertEqual(round(float(self.floor), 8), 0.65196037)
        for site, cases in m.load(ROOT).items():
            sample = [r for r in cases if all(r[2:])]
            cap = lambda q: max(self.floor, min(q, 1 / self.floor))
            limited = [(a, b, cap(d), cap(l)) for a, b, d, l in sample]
            self.assertEqual(m.metrics(limited), m.metrics(sample))
            full, trim = (F(self.results[site, label][-1]) for label in ("uniform_mice", "trim_tail"))
            self.assertEqual(full * trim < 0, site == "Paris")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("--root", type=Path, default=ROOT)
    args, rest = ap.parse_known_args()
    ROOT = args.root
    unittest.main(argv=[sys.argv[0], *rest])
